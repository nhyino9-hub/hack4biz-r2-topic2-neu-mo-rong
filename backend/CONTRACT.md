# B1 Reconciliation Contract v0.1

- Contract version: `0.1`
- Rule version: `b1-1`
- As-of: end of day `2026-12-02`, timezone `Asia/Ho_Chi_Minh`
- Dataset manifest: `backend/data-manifest.json`
- SQLite SHA-256: `36a41c4c3d23ffafefd082572aa22fbb71a5f673d30ecc9003dd94aea6fce34d`
- Order cases: `2400`; merchants: `40`
- Status: frozen for B1 formula checkpoint. Semantic authority is the BTC dataset documentation; this document never overrides it.

## 1. Scope

B1 computes, per sales order: seller basis, customer payable, contractual fees, contractual net, estimated net when an assumption is required, and expected payout date. Later gates add actual money, root cause, exposure, approval, persistence, KPI and read API. B1 is advisory: it never refunds, voids, posts journals, writes off or claims money.

Expected money is derived from order + effective contract + payout rules. Actual money is derived from payment/refund/COD/settlement/bank/book/cash evidence. They are computed independently. The only sanctioned use of actual in the expected path is card-rail identification from the charged fee, and that selection is flagged.

## 2. Dataset boundary

- Raw dataset lives outside Git under `B1_DATASET_DIR` (default `backend/data`), which is gitignored.
- Layout: `data/revenue_assurance.sqlite`, `reference/*.csv`, `practice_set/practice_t2_payouts.csv`.
- SQLite is opened read-only (`mode=ro`). The engine never mutates source tables.
- Repository contains code, tests, manifest, schema notes and synthetic fixtures only. No customer names, payer names, phone numbers, account numbers or raw rows are committed.

## 3. Money and signs

- All money is integer VND. No float in domain logic.
- Source SQLite columns are TEXT. Parsing is strict: trim, then `^-?\d+$`. Empty string is `None`, never `0`. Decimal or thousand-separated source money is rejected and quarantined.
- `bps_fee(base, bps) = (base * bps + 5000) // 10000` for non-negative base and bps. Inputs are asserted non-negative.
- Fee percentages and bps come from `merchant_provider_contracts` effective at the order date. Market fee schedules and real-world rates are never used.
- `discount_platform_vnd` is money the platform funds: the customer pays less, the merchant still receives it when the payout records it.

Formulas:

```text
seller_basis        = gmv_vnd - discount_merchant_vnd
customer_payable    = seller_basis - discount_platform_vnd + shipping_customer_vnd
processing_fee      = bps_fee(customer_payable, percent_bps)
                    + bps_fee(customer_payable, payment_fee_bps)
                    + fixed_fee_vnd
commission          = bps_fee(seller_basis, commission_bps)
withholding         = bps_fee(seller_basis, withholding_bps)
contractual_net     = seller_basis + discount_platform_vnd + shipping_customer_vnd
                    - processing_fee - commission - withholding - shipping_merchant_vnd
```

An absent contract bps or fixed fee is treated as `0` only after the effective contract row is found and documents no charge. A missing contract row is a quarantine/unknown, not zero.

## 4. Contract selection

- Match `merchant_id + provider_code + method_code` with `effective_from <= order_date <= effective_to`; empty `effective_to` is open-ended.
- MoMo fee is 110 bps through 2026-10-14 and 150 bps from 2026-10-15. The boundary is decided by the effective contract row, not by hard-coded dates in engine logic.
- ONEPAY `CARD` has two rails: `CARD_DOM` and `CARD_INT`. Compute the candidate processing fee for each rail on `customer_payable` and compare with the actual charged fee (successful payment `fee_vnd`, else settlement `payment_fee` line).
  - Exactly one rail matches: use it, `rail_assumption = false`.
  - No rail matches: use `CARD_DOM` for exposure estimate, set `rail_assumption = true`, leave `contractual_net_vnd` blank, and keep `estimated_net_vnd`.
- COD uses the carrier contract from the payment/shipment provider with `method_code = COD`.

## 5. Payout date

- Business days are Monday-Friday except `2026-09-02`.
- Transaction timestamp: payment `completed_at` when present, else `initiated_at`. COD uses `order_time`. When capture is proven only by a settlement sale line, the order timestamp is used.
- Base date: if the timestamp date is a business day and local hour `< cutoff_hour`, base date is that date; otherwise the next business day. A timestamp exactly at the cutoff hour moves to the next business day.
- `expected_payout_date = add_business_days(base_date, sla_business_days)`.
- COD uses `sla_business_days = 7` from the carrier contract; the amount to chase is net after the carrier fee, or the full COD amount when the contract has no fee.
- Overdue when as-of `2026-12-02` is later than `expected_payout_date + 1 business day` grace.

## 6. Capture and blank semantics

A payout date requires successful capture. Capture evidence:

- a payment with `status = success`; or
- COD `collected_by_carrier` / shipment `remitted`; or
- a settlement sale line whose stripped `channel_order_ref` and merchant match the order, when the order has no payment record.

Partial, failed, pending and held payments are not successful capture for expected-date purposes. A held payment may still carry a capture but the money is held; expected date handling follows the practice oracle.

`contractual_net_vnd` is blank (null) when there is no successful capture, or when an ONEPAY card rail cannot be identified. `expected_payout_date` is blank when there is no successful capture. `estimated_net_vnd` is populated only when `rail_assumption = true`.

## 7. Trusted joins

1. `settlements.bank_reference = bank_statement.end_to_end_id`, merchant-scoped.
2. `settlement_lines.provider_txn_id = payments.provider_txn_id`.
3. `settlement_lines.channel_order_ref.strip() = sales_orders.channel_order_ref.strip()`, merchant-scoped. Do not globally trust the reference across merchants.
4. When `payments.order_id` and `payments.provider_order_ref` disagree, the provider reference wins. The payment is attributed to the order whose stripped channel reference it matches; a mapping signal is retained for the affected pair. Source rows are never rewritten.
5. Adjustment lines without an order reference are period costs: excluded from order actual and sales KPI.

## 8. Actual money (later gates, frozen intent)

- `actual_net_to_merchant_vnd` sums settlement lines assigned to the order, excluding order-less adjustment lines, with stored signs, only when the parent settlement is paid and bank-joined, or when the channel rule says payout evidence is sufficient.
- Direct transfer, cash and COD remittance without settlement use bank/cash/remittance evidence.
- Duplicate captures keep both captures, producing negative exposure.
- Non-revenue bank lines (interest, account fee, owner capital) are excluded from order actual and sales KPI, and summarized separately.
- Refunds, COD, GL/AR and tickets are evidence. Ticket status never overrides money evidence.

## 9. Root cause, priority, approval (frozen intent)

One primary root cause per order from `reference/root_causes.csv`, with contributing signals retained. Deterministic priority:

1. Customer-money excess: `DUPLICATE_CAPTURE`, `CANCEL_NOT_REFUNDED`.
2. Mapping/truth failures: `ORDER_MAPPING_ERROR`, `FALSE_PAYMENT_SUCCESS`, `TRANSFER_UNMATCHED`.
3. Realized/at-risk cash loss: `CHARGEBACK`, `CASH_DRAWER_SHORT`, `COD_NOT_REMITTED`, `PROVIDER_HOLD`, `SETTLEMENT_LATE`, `SHIPPING_OMITTED`, `PAYOUT_NETTING`, `FEE_OVERCHARGE`, `PARTIAL_PAYMENT`.
4. Accounting-only: `FEE_NOT_ACCRUED`, `STALE_FEE_SCHEDULE`, `COMMISSION_NOT_ACCRUED`, `WITHHOLDING_NOT_ACCRUED`, `PLATFORM_SUBSIDY_MISSING`, `REFUND_NOT_SYNCED`.
5. `IN_TRANSIT`, then `NONE`.

Within a tier: larger absolute exposure, then earlier expected payout date, then root-cause code alphabetical. API priority is `P1` / `P2` / `P3` / `NONE`.

`is_exception` comes from `root_causes.csv`, not from exposure magnitude. Accounting-only codes may have `is_exception = 1` with exposure `0`.

Approval: `0` for `NONE`/`IN_TRANSIT`; `2` when absolute action/exposure amount is greater than `1,000,000` VND or `changes_books = true`; otherwise `1` for exceptions.

## 10. KPI definitions

- `orders`: sales orders per merchant/channel.
- `match_rate`: `NONE / orders` (strict). `IN_TRANSIT` is exposed separately and never counted as matched for this ratio.
- `gross_vnd`: sum of `customer_payable_vnd` (cash-collected view).
- `deductions_vnd`: processing + commission + withholding + shipping merchant + penalty where applicable.
- `effective_fee_rate`: `deductions_vnd / seller_basis`, null when basis is zero.
- `avg_settlement_days`: average business days from base date to actual settlement/bank date, settled orders only, otherwise null.
- `open_discrepancies`: count of `is_exception`.
- `open_exposure_vnd`: signed sum; positive and negative exposure are also exposed separately.
- Ageing buckets: `0-7`, `8-14`, `15-30`, `>30` days overdue after grace. Positive overdue exposure only; negative excess is not netted away. `IN_TRANSIT` is excluded from open ageing or shown separately.

## 11. PII

Never log or return customer names, payer names, phone numbers, full account numbers or raw dataset rows. `make_key`/evidence may retain opaque record IDs. API responses and reports are aggregated or masked.

## 12. Read model mapping to `frontend/src/apiClient.ts`

| Frontend type | Contract fields |
|---|---|
| `Merchant` | `merchant_id`, `trade_name`, `business_type`, `channels[]` |
| `MerchantDashboard` | `merchant_id`, `channels[]`, `ageing[]`, `non_revenue_credits[]` |
| `DashboardChannelSummary` | `channel_code`, `orders`, `match_rate`, `gross_vnd`, `deductions_vnd`, `effective_fee_rate`, `avg_settlement_days`, `open_discrepancies`, `open_exposure_vnd` |
| `DashboardAgeingBucket` | `bucket` (`0-7`/`8-14`/`15-30`/`>30`), `exposure_vnd` |
| `DashboardNonRevenueCredit` | `kind` (`interest`/`account_fee`/`owner_capital`), `label`, `amount_vnd` |
| `OrderSummary` | `order_id`, `channel_code`, `order_time`, `customer_payable_vnd`, `root_cause_code`, `priority`, `open_exposure_vnd`, `approval_level`, `approval_status` |
| `OrderDetail` | `order_id`, `merchant_id`, `channel_code`, `order_time`, `gmv_vnd`, `seller_basis_vnd`, `customer_payable_vnd`, `fees{}`, `contractual_net_vnd`, `expected_payout_date`, `root_cause_code`, `open_exposure_vnd`, `approval_level`, `changes_books`, `owner_team`, `evidence[]` |
| `OrderFees` | `processing_fee_vnd`, `commission_vnd`, `withholding_vnd`, `shipping_merchant_vnd` |
| `OrderEvidence` | `source` (`OMS`/`Payment`/`Refund`/`COD`/`Settlement`/`BankStatement`/`GL`/`Ticket`), `record_id`, `summary` |
| `OrderPriority` | `P1`/`P2`/`P3`/`NONE` |
| `ApprovalLevel` | `0`/`1`/`2` |
| `ApprovalStatus` | `NONE`/`PROPOSED`/`PENDING_APPROVAL`/`APPROVED`/`REJECTED` |

API/read models are added in later gates. Contract version wins over the frontend mock if they drift.

## 13. Decision log and assumptions

- Dataset stays outside Git; `B1_DATASET_DIR` default `backend/data`; manifest only in the repo.
- Card rail with no fee match: `contractual_net_vnd = null`, `estimated_net_vnd` from `CARD_DOM`, `rail_assumption = true`. Practice oracle blanks net for these rows.
- Partial/failed/pending/held payments do not produce an expected payout date, matching the practice oracle.
- A settlement sale line proves capture only when no payment row exists for the order.
- Contract selection uses the order date. In this dataset `completed_at` date always equals the order date, so this is not observable in the practice set.
- Ageing uses positive overdue exposure only; excess (negative) exposure is reported separately.
- API priority values are the stable `P1`/`P2`/`P3`/`NONE` strings from the frontend mock; any numeric score stays internal.

## 14. Write API Contract v0.2 (B2/B3 — ghi đề xuất, consent, giải thích/bản nháp AI)

- Contract version: `0.2` (nối tiếp `0.1`; toàn bộ mục 1–13 giữ nguyên, không sửa đổi).
- Ngày chốt hợp đồng: `2026-12-17` (tối). Hiện thực code + schema + test: `2026-12-18`.
- Phạm vi: API ghi cho demo, consent, cầu nối Backend → AI Service (`/v1/explain`, `/v1/draft`), xác thực demo, idempotency, audit, CORS và ánh xạ tầng.
- Ngoài phạm vi tối `2026-12-17`: **không sửa bất kỳ code, schema, frontend hay AI file nào**. Neon, deploy, CSV, channel scoring và P1 cash-flow cũng nằm ngoài phạm vi tối nay.
- Bất biến: hệ thống **advisory-only** — không tự động hoàn tiền, ghi sổ, tạo claim hay đòi tiền; không PII trong request/response/log/AI payload; tiền là số nguyên VND.

### 14.1 Định danh demo, header và roster `demo_actors`

Các endpoint ghi và `GET /api/orders/{order_id}` mở rộng (14.2) xác thực bằng 3 header:

| Header | Bắt buộc | Định dạng | Ý nghĩa |
|---|---|---|---|
| `X-Demo-Actor-Id` | Có | ASCII slug `^[a-z0-9][a-z0-9_-]*$` | Khóa định danh actor trong roster demo |
| `X-Demo-Role` | Có | `SUBMITTER` \| `APPROVER_L1` \| `APPROVER_L2` | Role của actor, phải khớp roster và role endpoint yêu cầu |
| `Idempotency-Key` | Có với `submit`, `approve`, `reject`, `wait-confirmations` | Chuỗi không rỗng, tối đa 255 ký tự | Khóa chống ghi trùng (14.6) |

- Server giữ roster demo `demo_actors`: `actor_id` → `{actor_id, display_name, role, merchant_id}`. Actor và resource phải cùng `merchant_id`.
- Thiếu `X-Demo-Actor-Id` (hoặc actor không có trong roster) → `401 ACTOR_REQUIRED`.
- `X-Demo-Role` thiếu/không khớp roster hoặc không đúng role endpoint yêu cầu → `403 ROLE_FORBIDDEN`.
- Truy cập resource của merchant khác → `404 NOT_FOUND` (không tiết lộ resource có tồn tại hay không).
- Người nộp (`submitted_by.actor_id`) **bị cấm duyệt ở cả 2 cấp**: mọi lần approve/reject do chính submitter thực hiện → `403 SELF_APPROVAL_FORBIDDEN`.
- Cấp 2 bắt buộc **hai `actor_id` khác nhau**: người duyệt cấp 2 phải khác submitter và khác người đã duyệt cấp 1 → `403 DUPLICATE_APPROVER` nếu trùng.
- Role trong hợp đồng là **generic** (`SUBMITTER`, `APPROVER_L1`, `APPROVER_L2`) gắn với định danh actor có tên (`display_name`); xem làm rõ ánh xạ vai trò thật ở 14.16 (đang chờ mentor và Yen xác nhận, **không** hardcode là luật đã chốt).

**`GET /api/demo-actors`** (demo-only, ưu tiên P1): trả danh sách roster demo, không yêu cầu role nghiệp vụ; khi demo mode tắt → `404 NOT_FOUND`.

```json
[
  {
    "actor_id": "acc_staff_01",
    "display_name": "Kế toán viên demo",
    "role": "SUBMITTER",
    "merchant_id": "MCH-018"
  },
  {
    "actor_id": "acc_lead_01",
    "display_name": "Kế toán trưởng demo",
    "role": "APPROVER_L1",
    "merchant_id": "MCH-018"
  },
  {
    "actor_id": "owner_01",
    "display_name": "Chủ cửa hàng demo",
    "role": "APPROVER_L2",
    "merchant_id": "MCH-018"
  }
]
```

### 14.2 Mở rộng `GET /api/orders/{order_id}`

Response giữ nguyên toàn bộ trường `OrderDetail` hiện tại (mục 12) và bổ sung:

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `proposal` | `ProposalView \| null` | Đề xuất mở hiện tại của đơn (do engine tạo), hoặc `null` nếu không có |
| `next_actions` | `("submit" \| "approve" \| "reject" \| "wait_confirmation" \| "explain" \| "draft")[]` | Hành động hợp lệ **do server tính** cho actor đang gọi; client không tự suy diễn |

`ProposalView`:

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `action_id` | string | Mã đề xuất engine tạo |
| `order_id` | string | Mã đơn |
| `amount_vnd` | int | Số tiền VND của đề xuất (server/engine gán) |
| `approval_level` | `0 \| 1 \| 2` | Cấp duyệt server/engine suy ra theo mục 9 |
| `changes_books` | boolean | Đề xuất có chạm sổ sách không |
| `status` | `"PROPOSED" \| "PENDING_APPROVAL" \| "APPROVED" \| "REJECTED"` | Trạng thái đề xuất |
| `stale` | boolean | `true` khi đề xuất bị rerun supersede hoặc hết hiệu lực |
| `version` | int | Phiên bản đề xuất, bắt đầu `1`, tăng mỗi lần trạng thái đổi |
| `execution` | `"advisory_only"` | Luôn là `advisory_only`; duyệt không kích hoạt thực thi tự động |
| `submitted_by` | `{"actor_id", "display_name"}` \| `null` | `null` trước khi submit (khi `status = "PROPOSED"`); có giá trị sau khi submit thành công |
| `approvals` | `{level, actor_id, display_name, decision, created_at}[]` | Các quyết định đã ghi (append-only); `decision` dùng enum dùng chung `APPROVED` hoặc `REJECTED` (khớp `proposal_decisions.decision`, **không phải** `APPROVE`/`REJECT`); `created_at` ISO-8601 |
| `next_actions` | string[] | Cùng giá trị với `next_actions` cấp đơn khi có proposal; server là nguồn duy nhất |

- `next_actions` được server tính theo `(actor, role, order, proposal)`: ví dụ `PROPOSED` + `SUBMITTER` → `["submit", "explain", "draft"]`; `PENDING_APPROVAL` cấp 1 + `APPROVER_L1` → `["approve", "reject", "explain", "draft"]`; đơn `IN_TRANSIT` → chỉ `["wait_confirmation", "explain"]`; `APPROVED`/`REJECTED` → chỉ `["explain", "draft"]`.
- Header demo (14.1) áp dụng cho endpoint này để xác định actor, role và chặn cross-shop.

**Fixture đầy đủ — cấp 2, đã có duyệt cấp 1, chờ người duyệt cấp 2** (`X-Demo-Actor-Id: owner_01`, `X-Demo-Role: APPROVER_L2`):

```json
{
  "order_id": "ORD-00047",
  "merchant_id": "MCH-018",
  "channel_code": "ONEPAY",
  "order_time": "2026-11-20T14:32:00+07:00",
  "gmv_vnd": 3200000,
  "seller_basis_vnd": 3000000,
  "customer_payable_vnd": 3150000,
  "fees": {
    "processing_fee_vnd": 47250,
    "commission_vnd": 30000,
    "withholding_vnd": 15000,
    "shipping_merchant_vnd": 0
  },
  "contractual_net_vnd": 2907750,
  "expected_payout_date": "2026-11-27",
  "root_cause_code": "DUPLICATE_CAPTURE",
  "open_exposure_vnd": 2450000,
  "approval_level": 2,
  "changes_books": true,
  "owner_team": "Cash Accounting",
  "evidence": [
    {
      "source": "Payment",
      "record_id": "PAY-00041",
      "summary": "Hai lần thu thành công cho cùng một đơn"
    },
    {
      "source": "OMS",
      "record_id": "SO-00047",
      "summary": "Đối chiếu đơn gốc và chứng từ thu tiền"
    }
  ],
  "proposal": {
    "action_id": "ACT-00047-01",
    "order_id": "ORD-00047",
    "amount_vnd": 2450000,
    "approval_level": 2,
    "changes_books": true,
    "status": "PENDING_APPROVAL",
    "stale": false,
    "version": 2,
    "execution": "advisory_only",
    "submitted_by": {
      "actor_id": "acc_staff_01",
      "display_name": "Kế toán viên demo"
    },
    "approvals": [
      {
        "level": 1,
        "actor_id": "acc_lead_01",
        "display_name": "Kế toán trưởng demo",
        "decision": "APPROVED",
        "created_at": "2026-12-17T09:30:00+07:00"
      }
    ],
    "next_actions": ["approve", "reject", "explain", "draft"]
  },
  "next_actions": ["approve", "reject", "explain", "draft"]
}
```

### 14.3 Bảng endpoint ghi

Tất cả trả JSON trực tiếp (không bọc envelope); thành công dùng HTTP `200`. Lỗi dùng envelope thống nhất ở 14.7.

| Method & path | Role được phép | Request body | Response `200` | Lỗi chính |
|---|---|---|---|---|
| `POST /api/proposals/{action_id}/submit` | `SUBMITTER` (cùng merchant) | `{"expected_version": int, "note": string?}` | `ProposalView` | 401, 403 `ROLE_FORBIDDEN`, 404, 409 `STATE_CONFLICT`/`PROPOSAL_STALE`/`ORDER_IN_TRANSIT_LOCKED`/`IDEMPOTENCY_CONFLICT`, 422 |
| `POST /api/proposals/{action_id}/approve` | `APPROVER_L1` (cấp 1 hoặc cấp 2 lần đầu); `APPROVER_L2` (cấp 2 lần hai) | `{"expected_version": int, "note": string?}` | `ProposalView` | 401, 403 `ROLE_FORBIDDEN`/`SELF_APPROVAL_FORBIDDEN`/`DUPLICATE_APPROVER`, 404, 409, 422 |
| `POST /api/proposals/{action_id}/reject` | `APPROVER_L1` hoặc `APPROVER_L2` (khác submitter) | `{"expected_version": int, "reason": string (bắt buộc)}` | `ProposalView` | 401, 403, 404, 409, 422 |
| `POST /api/orders/{order_id}/wait-confirmations` | `SUBMITTER` \| `APPROVER_L1` \| `APPROVER_L2` (cùng merchant) | `{"note": string?}` | `WaitConfirmationResponse` | 401, 403, 404, 409 `STATE_CONFLICT` khi đơn không `IN_TRANSIT`, 409 `IDEMPOTENCY_CONFLICT`, 422 |
| `PUT /api/merchants/{merchant_id}/consent` | `APPROVER_L2` (chủ cửa hàng/đại diện theo roster demo) | `{"vpbank_sharing"?: bool, "ai_explanation"?: bool}` — bắt buộc có ít nhất 1 trường | `ConsentRecord` (luôn đủ 2 purpose) | 401, 403 `ROLE_FORBIDDEN`, 404, 422 |
| `POST /api/orders/{order_id}/explain` | Mọi actor hợp lệ cùng merchant | `{}` | `OrderExplanationResponse` (camelCase) | 401, 403 `ROLE_FORBIDDEN`/`CONSENT_REQUIRED`/`CONSENT_REVOKED`, 404, 503 `AI_UNAVAILABLE` |
| `POST /api/orders/{order_id}/draft` | Mọi actor hợp lệ cùng merchant | `{"draft_type"?: "claim" \| "refund" \| "journal"}` | `DraftResponse` (camelCase) | 401, 403 `ROLE_FORBIDDEN`/`CONSENT_REQUIRED`/`CONSENT_REVOKED`, 404, 409 `ORDER_IN_TRANSIT_LOCKED`, 503 `AI_UNAVAILABLE`, 422 |
| `POST /api/demo/reset` | Demo mode only; mọi actor hợp lệ trong roster | `{}` | `{"reset": true, "demo_mode": true, "reset_at": string}` | 401, 404 `NOT_FOUND` (ngoài demo mode) |

Ghi chú chi tiết từng endpoint:

- `submit`: chỉ hợp lệ khi `proposal.status == "PROPOSED"` và `version == expected_version`. Nếu `stale == true` → `409 PROPOSAL_STALE`. Nếu đơn `root_cause_code == "IN_TRANSIT"` → `409 ORDER_IN_TRANSIT_LOCKED`. Level 0 chuyển thẳng `APPROVED`; level 1/2 chuyển `PENDING_APPROVAL`. `note` là ghi chú không bắt buộc, phải qua `mask_text()`. Mọi trường hợp (kể cả level 0) đều ghi `submitted_by`, `submitted_at` và tăng `version`.
- `approve`: kiểm tra role đúng cấp kế tiếp, không phải submitter (`SELF_APPROVAL_FORBIDDEN`), cấp 2 lần hai phải khác actor cấp 1 (`DUPLICATE_APPROVER`). `expected_version` sai/stale → `409 PROPOSAL_STALE`. `note` không bắt buộc, phải qua `mask_text()`.
- `reject`: `reason` bắt buộc (không rỗng sau khi trim), phải qua `mask_text()`; lưu `rejection_reason` và đưa đề xuất về `REJECTED` (terminal).
- `wait-confirmations`: chỉ hợp lệ khi đơn đang `IN_TRANSIT`; đơn không `IN_TRANSIT` → `409 STATE_CONFLICT`. Không đổi trạng thái đề xuất; ghi nhận chờ xác nhận cho đơn. `note` không bắt buộc, phải qua `mask_text()`.
- `PUT consent`: cập nhật từng phần (trường bỏ trống giữ nguyên), trả về **cả hai purpose**; bỏ trống cả hai trường hoặc sai kiểu → `422 VALIDATION_ERROR`. Ghi audit cấp/thu hồi theo từng purpose.
- `explain`: `{}`; trả camelCase `{orderId, whatHappened, why, nextStep, advisoryOnly, disclaimer, generatedAt}`. Cần consent `ai_explanation = true`, kiểm tra trước **và sau** lời gọi AI (14.9). Đơn `IN_TRANSIT` **vẫn được** explain.
- `draft`: `draft_type` bỏ trống → mặc định `claim`; trả camelCase `{orderId, draftType, text, advisoryOnly, disclaimer, generatedAt}`. Cần consent `ai_explanation = true`; đơn `IN_TRANSIT` → `409 ORDER_IN_TRANSIT_LOCKED` (không gọi AI).
- `demo reset`: chỉ bật ở demo mode; ngoài demo mode → `404 NOT_FOUND`; xóa/khởi tạo lại dữ liệu ghi demo, ghi audit `DEMO_RESET`. Ưu tiên P1.
- Mọi trường văn bản tự do từ client (`note`, `reason`) đều phải qua `mask_text()` trước khi lưu DB, ghi audit và trả trong response.

Response mẫu cho `wait-confirmations`:

```json
{
  "order_id": "ORD-02186",
  "note": "Đang chờ đối tác xác nhận",
  "recorded_by": {
    "actor_id": "acc_staff_01",
    "display_name": "Kế toán viên demo"
  },
  "recorded_at": "2026-12-17T10:05:00+07:00"
}
```

### 14.4 Ràng buộc phía client (Frontend)

- Client **không bao giờ tự tạo proposal**; `action_proposals` do engine tạo là nguồn duy nhất.
- Client **không bao giờ gửi** các trường: `amount`/`amount_vnd`, `approval_level`, approver names, order context (`root_cause_code`, `changes_books`, `owner_team`, ...), `consent_granted`, hay bất kỳ PII nào.
- Request ghi chỉ gồm: `expected_version`, `note?`, `reason` (reject), `draft_type?`, `vpbank_sharing?`, `ai_explanation?`; định danh đi qua header demo, chống trùng qua `Idempotency-Key`.
- Server tự suy ra `approval_level`, `next_actions`, người duyệt hợp lệ và bước kế tiếp; client chỉ render/disable theo giá trị server trả.
- Client không tự quyết định trạng thái tiếp theo; sau `409 PROPOSAL_STALE` hoặc `409 STATE_CONFLICT` phải gọi lại `GET /api/orders/{order_id}`.

### 14.5 State machine đề xuất

| Từ trạng thái | Sự kiện / điều kiện | Sang trạng thái | Ghi chú |
|---|---|---|---|
| `PROPOSED` | `submit`, `approval_level = 0` | `APPROVED` | Ghi `submitted_by`, `submitted_at`, `version + 1`; vẫn `execution = advisory_only`, không tự thực thi |
| `PROPOSED` | `submit`, `approval_level = 1` hoặc `2` | `PENDING_APPROVAL` | Ghi `submitted_by`, `submitted_at`, `version + 1` |
| `PENDING_APPROVAL` (cấp 1) | `approve` bởi `APPROVER_L1` hợp lệ | `APPROVED` | Ghi decision cấp 1; actor ≠ submitter; `version + 1` |
| `PENDING_APPROVAL` (cấp 2, chưa có cấp 1) | `approve` đầu tiên bởi `APPROVER_L1` hợp lệ | `PENDING_APPROVAL` | Ghi decision cấp 1; vẫn chờ người thứ hai khác `actor_id` |
| `PENDING_APPROVAL` (cấp 2, đã có cấp 1) | `approve` bởi `APPROVER_L2`, khác submitter và khác approver cấp 1 | `APPROVED` | Ghi decision cấp 2; `version + 1` |
| `PENDING_APPROVAL` | `reject` bởi approver hợp lệ, `reason` bắt buộc | `REJECTED` | Ghi decision `REJECTED`; terminal trên `action_id` này; `version + 1` |
| `APPROVED` | Mọi lệnh ghi (submit/approve/reject) | — | `409 STATE_CONFLICT`; terminal |
| `REJECTED` | Mọi lệnh ghi (submit/approve/reject) | — | `409 STATE_CONFLICT`; terminal, chỉ nộp lại qua proposal mới do engine tạo (`action_id` mới) |
| Bất kỳ proposal mở | Rerun engine supersedes | `stale = true` | `stale_at`, `superseded_by_action_id`; mọi ghi dùng bản cũ → `409 PROPOSAL_STALE` |
| Bất kỳ | `expected_version` ≠ `proposal.version` | — | `409 PROPOSAL_STALE` |
| Đơn `IN_TRANSIT` | `submit` hoặc `draft` | — | `409 ORDER_IN_TRANSIT_LOCKED`; chỉ cho `wait-confirmation` và `explain` |
| Đơn không `IN_TRANSIT` | `wait-confirmations` | — | `409 STATE_CONFLICT` |

- `APPROVED` chỉ có nghĩa **đề xuất tư vấn đã được duyệt**; **không** tự động hoàn tiền, ghi sổ hay tạo claim. Mọi thực thi vẫn là con người/engine ở bước sau, `execution = advisory_only`.
- `APPROVED` và `REJECTED` là terminal trên `action_id`; không mở lại. Muốn xử lý lại phải chờ engine tạo proposal mới.
- Rerun engine supersedes các proposal đang mở; proposal đã `APPROVED`/`REJECTED` giữ nguyên trạng thái (bảo toàn theo mục 13/handoff). Mọi ghi vào proposal stale → `409 PROPOSAL_STALE`.
- Ràng buộc người duyệt: cấp 2 (hai người duyệt có tên khác nhau) bắt buộc khi số tiền hành động > `1,000,000` VND hoặc `changes_books = true` (theo mục 9); submitter **bị cấm duyệt ở cả 2 cấp**; cấp 2 cần hai `actor_id` khác nhau; cửa hàng một chủ vẫn cần một người được ủy quyền thứ hai và một người không thể tự duyệt cả hai cấp.

### 14.6 Idempotency

- `Idempotency-Key` **bắt buộc** với `submit`, `approve`, `reject`, `wait-confirmations`; thiếu header → `422 VALIDATION_ERROR`.
- Khóa duy nhất theo `(actor_id, endpoint, key)`. Fingerprint request gồm method + route + resource id (`action_id`/`order_id`) + canonical body.
- Cùng key + cùng request → **replay nguyên response đã lưu** (cùng status code, cùng body), không chạy lại mutation/audit.
- Cùng key + request khác → `409 IDEMPOTENCY_CONFLICT`.
- Thứ tự kiểm tra bắt buộc: **idempotency replay trước**, rồi mới tới `expected_version` (và state checks). Vì vậy retry cùng key sau khi state đã đổi vẫn trả response cũ thay vì `PROPOSAL_STALE`.
- `expected_version` lệch với `version` hiện tại → `409 PROPOSAL_STALE`.
- `PUT consent`, `explain`, `draft`, `demo reset` không bắt buộc `Idempotency-Key` (PUT consent idempotent theo giá trị; explain/draft là sinh nội dung).

### 14.7 Định dạng lỗi thống nhất cho Write API

Từ v0.2, **Write API** trả lỗi dạng:

```json
{
  "detail": {
    "code": "PROPOSAL_STALE",
    "message": "Đề xuất đã đổi phiên bản (expected 2, current 3). Vui lòng tải lại."
  }
}
```

- `message` là chuỗi tiếng Việt cho người dùng/dev, không chứa PII; `code` là mã ổn định cho client xử lý.
- **Đây là thay đổi có chủ ý** so với lỗi đọc hiện tại đang trả `{"detail": "..."}` dạng chuỗi. **Các read API hiện tại (mục 12) giữ nguyên format lỗi chuỗi tối nay**, không đổi.

| HTTP | `code` | Khi nào |
|---|---|---|
| 401 | `ACTOR_REQUIRED` | Thiếu/không hợp lệ `X-Demo-Actor-Id` hoặc actor không có trong roster |
| 403 | `ROLE_FORBIDDEN` | `X-Demo-Role` thiếu/không khớp roster hoặc không đủ quyền cho endpoint/cấp duyệt |
| 403 | `SELF_APPROVAL_FORBIDDEN` | Submitter (hoặc actor trùng submitter) cố approve/reject |
| 403 | `DUPLICATE_APPROVER` | Cùng `actor_id` duyệt cả cấp 1 và cấp 2 / người duyệt cấp 2 trùng người cấp 1 |
| 403 | `CONSENT_REQUIRED` | Gọi `explain`/`draft` khi `ai_explanation = false` (hoặc không đọc được consent → fail-closed) |
| 403 | `CONSENT_REVOKED` | Consent bị thu hồi trước hoặc giữa lúc gọi AI (hủy kết quả, không trả nội dung và không lưu vào `ai_analyses`) |
| 404 | `NOT_FOUND` | Resource không tồn tại, actor khác merchant (cross-shop), hoặc demo endpoint khi demo mode tắt |
| 409 | `STATE_CONFLICT` | Chuyển trạng thái không hợp lệ (duyệt/sửa proposal terminal), `wait-confirmations` trên đơn không `IN_TRANSIT` |
| 409 | `PROPOSAL_STALE` | Proposal `stale = true` hoặc `expected_version` ≠ `version` hiện tại |
| 409 | `ORDER_IN_TRANSIT_LOCKED` | `submit` hoặc `draft` trên đơn `root_cause_code = "IN_TRANSIT"` |
| 409 | `IDEMPOTENCY_CONFLICT` | Cùng `Idempotency-Key` nhưng request khác (fingerprint khác) |
| 422 | `VALIDATION_ERROR` | Body/schema sai, thiếu `Idempotency-Key`, `reason` rỗng, `consent` không có trường nào, `draft_type` ngoài enum |
| 503 | `AI_UNAVAILABLE` | AI timeout (> ngưỡng backend), lỗi mạng, 5xx hoặc response AI không hợp lệ |

### 14.8 Consent

**`GET /api/merchants/{merchant_id}/consent`** giữ nguyên path nhưng **đổi response chuẩn hóa**:

```json
{
  "merchant_id": "MCH-018",
  "vpbank_sharing": true,
  "ai_explanation": false,
  "updated_at": "2026-12-17T10:20:00+07:00",
  "updated_by": "owner_01"
}
```

- Trường: `merchant_id` (string), `vpbank_sharing` (bool), `ai_explanation` (bool), `updated_at` (string ISO-8601 | null), `updated_by` (`actor_id` ASCII slug | null).
- Bản ghi chưa có → trả **cả hai purpose `false`**, `updated_at: null`, `updated_by: null` (không 404).
- **BREAKING CHANGE**: thay thế hoàn toàn shape hiện tại `{representative_name, purpose, status, at}` (với `status` kiểu `GRANTED/PENDING/REVOKED`). Việc đổi shape này **bắt buộc đồng bộ 3 nơi** trong ngày `2026-12-18` theo `docs/CODE_CONVENTION.md` mục 5:
  1. `backend/app/api/schemas.py`
  2. `frontend/src/domain/types.ts`
  3. `backend/CONTRACT.md` (mục này)
  kèm cập nhật test smoke/contract tương ứng. Cả ba thành viên (Thịnh, Sơn, Huy) ghi nhận thay đổi breaking này.
- **`PUT /api/merchants/{merchant_id}/consent`**: body partial `{vpbank_sharing?: bool, ai_explanation?: bool}`, bắt buộc ít nhất một trường; trường bỏ trống giữ nguyên giá trị hiện tại; response **luôn trả cả hai purpose** theo shape `ConsentRecord` ở trên. Sai kiểu hoặc rỗng → `422 VALIDATION_ERROR`.
- Consent được **đọc từ DB ở mỗi lần** gọi `explain`, `draft` và mỗi lần xét chia sẻ VPBank; **không cache**, không dùng `localStorage` để ghi đè server. Đọc consent lỗi → coi như **off (cả hai `false`)** — fail-closed; `explain`/`draft` trả `403 CONSENT_REQUIRED`.
- Thu hồi consent (`true → false`) có hiệu lực ngay; nếu xảy ra giữa lúc gọi AI thì hủy kết quả, **không lưu vào `ai_analyses`** và trả `403 CONSENT_REVOKED`.

### 14.9 Hợp đồng nội bộ Backend → AI Service (cho Huy)

- Backend là **nơi duy nhất** gọi AI Service; frontend **không bao giờ** gọi thẳng AI.
- Payload backend gửi AI **đã mask, không PII**, khớp `ai/app/api/schemas.py`:

`POST {AI_URL}/v1/explain` — body `OrderAdvisoryRequest`:

```json
{
  "order_id": "ORD-00047",
  "merchant_id": "MCH-018",
  "channel_code": "ONEPAY",
  "root_cause_code": "DUPLICATE_CAPTURE",
  "open_exposure_vnd": 2450000,
  "changes_books": true,
  "approval_level": 2,
  "consent_granted": true
}
```

`POST {AI_URL}/v1/draft` — body `DraftRequest` = payload trên cộng `"draft_type": "claim" | "refund" | "journal"`.

Response AI (snake_case):

```json
{
  "what_happened": "Đơn bị ghi nhận thu tiền hai lần...",
  "why": "Hai bản ghi thanh toán thành công cùng mã đơn...",
  "next_step": "Đề xuất hoàn một khoản và đối chiếu lại sổ...",
  "advisory_only": true,
  "disclaimer": "Nội dung chỉ mang tính tư vấn, cần người có thẩm quyền xác nhận trước khi hành động."
}
```

```json
{
  "draft_type": "claim",
  "content": "Nội dung bản nháp khiếu nại...",
  "advisory_only": true,
  "disclaimer": "Bản nháp chỉ mang tính tư vấn, cần người có thẩm quyền xem xét trước khi gửi."
}
```

- Backend map sang camelCase cho Sơn:
  - `explain` → `{"orderId", "whatHappened", "why", "nextStep", "advisoryOnly", "disclaimer", "generatedAt"}`
  - `draft` → `{"orderId", "draftType", "text", "advisoryOnly", "disclaimer", "generatedAt"}` — `text` lấy từ `content` của AI; `draftType` lấy từ `draft_type`; `disclaimer` lấy từ `disclaimer` của AI; `generatedAt` do backend sinh (ISO-8601 UTC).
- Consent được kiểm tra **trước khi gọi AI** (false → `403 CONSENT_REQUIRED`) và **sau khi AI trả về** (nếu bị thu hồi giữa lúc gọi → hủy kết quả, không trả cho client, `403 CONSENT_REVOKED`).
- Kết quả explain/draft thành công **được lưu** vào bảng `ai_analyses` (bảng đã tồn tại trong `backend/app/persistence/schema.sql`); nếu consent bị thu hồi giữa lúc gọi thì kết quả bị hủy và **không** được lưu (thay thế hướng dẫn cũ trong handoff; hợp đồng này thắng khi lệch).
- Timeout backend → AI **tối thiểu 60 giây** (Render cold start); frontend chờ tối đa **75 giây** trước khi hiện thông báo chờ/timeout. Lỗi timeout/mạng/5xx/response sai → `503 AI_UNAVAILABLE`.
- `AiAdvisorPort` hiện có `explain_order`; **bổ sung method draft vào ngày `2026-12-18`** (ví dụ `draft_order(...)`) để gọi `/v1/draft`.
- **Không bao giờ gửi PII sang AI**: payload chỉ gồm whitelist 8 trường trên (+ `draft_type`), không có tên/SĐT/số tài khoản/ghi chú tự do.
- Guardrail AI giữ nguyên: consent gate, khóa `IN_TRANSIT` (draft), `advisory_only = true`, disclaimer.

### 14.10 Thay đổi DB dự kiến (chỉ đặc tả hợp đồng tối `2026-12-17`; code/schema ngày `2026-12-18`)

| Bảng / thay đổi | Chi tiết dự kiến |
|---|---|
| `action_proposals` (bổ sung cột) | Thêm `submitted_by_actor_id`, `submitted_at`, `decided_at`, `rejection_reason`, `version` (mặc định `1`), `stale_at`, `superseded_by_action_id`. Proposal do engine tạo khởi tạo `version = 1`, các cột submit/decide để `NULL`. |
| `proposal_decisions` (mới) | Append-only; mỗi quyết định một dòng; `UNIQUE(action_id, level)`; gồm `action_id`, `level` (1/2), `actor_id`, `decision` (enum dùng chung `APPROVED`/`REJECTED`, khớp `ProposalView.approvals[].decision`), `note`, `created_at`. Không update/delete. |
| `ai_analyses` (đã tồn tại — `backend/app/persistence/schema.sql`) | Dùng để lưu kết quả explain/draft thành công trong `payload_json` với `order_id`, `merchant_id`, `created_at`, `model`; kết quả bị hủy do thu hồi consent giữa lúc gọi thì **không** ghi. |
| `idempotency_keys` (mới) | `UNIQUE(actor_id, endpoint, key)`; lưu `request_hash`, `response_status`, `response_body_json`, `created_at` để replay. |
| `demo_actors` (mới) | Roster demo: `actor_id` (PK), `display_name`, `role` (`SUBMITTER`/`APPROVER_L1`/`APPROVER_L2`), `merchant_id`. Seed theo dữ liệu demo. |
| `merchant_consents` (chuẩn hóa) | `UNIQUE(merchant_id, purpose)` với purpose `vpbank_sharing`/`ai_explanation`, thêm `updated_by`, `updated_at`; bỏ shape cũ `representative_name/status/at`. Thiếu bản ghi = `false`. |
| Lưu wait-confirmation | **Hiện chưa có bảng `orders`**; đích lưu sẽ chốt lúc code ngày `2026-12-18` giữa: bổ sung cột trên `reconciliation_results` hoặc tạo bảng mới `wait_confirmations`. Hợp đồng này chỉ chốt endpoint/response/semantics, chưa chốt cột vật lý. |
| `audit_logs` (mở rộng payload) | Bổ sung khả năng lưu các trường audit mới ở 14.11 (`role`, `merchant_id`, `action_id`, `before_status`, `after_status`, `reason`, `idempotency_key`) bên cạnh các cột hiện có; chi tiết cột chốt lúc code `18/12` nhưng phải đủ trường và không chứa PII. |

### 14.11 Audit

Enum sự kiện audit:

| Event | Khi nào |
|---|---|
| `PROPOSAL_SUBMITTED` | Submit proposal thành công (kể cả level 0) |
| `PROPOSAL_APPROVAL_RECORDED` | Mỗi lần approve ghi một decision cấp 1 hoặc cấp 2 |
| `PROPOSAL_APPROVED` | Proposal chuyển sang `APPROVED` (submit level 0 hoặc duyệt cuối) |
| `PROPOSAL_REJECTED` | Reject proposal thành công |
| `WAIT_CONFIRMATION_RECORDED` | Ghi nhận chờ xác nhận cho đơn `IN_TRANSIT` |
| `CONSENT_GRANTED` | Một purpose đổi `false → true` |
| `CONSENT_REVOKED` | Một purpose đổi `true → false` |
| `AI_EXPLAIN_REQUESTED` | Gọi explain thành công: lưu kết quả vào `ai_analyses` và trả kết quả cho client |
| `AI_DRAFT_REQUESTED` | Gọi draft thành công: lưu kết quả vào `ai_analyses` và trả kết quả cho client |
| `AI_REQUEST_BLOCKED` | Request AI bị chặn/thất bại: thiếu/thu hồi consent (kể cả thu hồi giữa lúc gọi → hủy kết quả, không lưu `ai_analyses`), khóa `IN_TRANSIT`, AI timeout/lỗi |
| `DEMO_RESET` | Demo reset thành công |

- Mỗi entry audit mang đủ ngữ cảnh: `actor` (`actor_id`), `role`, `merchant_id`, `order_id`, `action_id`, event `action`, `before_status`, `after_status`, `reason` (đã `mask_text()`), `idempotency_key` (nếu có), `at` (ISO-8601).
- **Quy tắc cùng transaction:** ghi mutation trạng thái + idempotency record (nếu có) + audit log trong **cùng một DB transaction**; nếu một bước lỗi thì rollback toàn bộ và trả lỗi tương ứng. Không có trạng thái đổi mà thiếu audit. Riêng explain/draft: khi AI trả về thành công, lưu `ai_analyses` + audit tương ứng trong cùng một transaction sau khi AI trả về; nếu consent đã bị thu hồi thì không lưu cả hai và trả `403 CONSENT_REVOKED`.
- Shape đọc hiện tại `AuditLogEntry` (`{at, actor, action, order_id, source_record_ids}`) của `GET /api/merchants/{merchant_id}/audit-logs` được ghi nhận là **giữ nguyên tối nay**; nếu sau này mở rộng shape đọc phải theo quy tắc đồng bộ 3 nơi (`CODE_CONVENTION` mục 5).

### 14.12 CORS

- `allow_origins` lấy từ biến môi trường `CORS_ORIGINS` (danh sách domain cách nhau dấu phẩy). Môi trường demo/live phải khai báo domain cụ thể: **không dùng wildcard `*`**, **không bật credentials** (`allow_credentials = False`).
- `allow_methods`: `["GET", "POST", "PUT"]`.
- `allow_headers`: `["Content-Type", "X-Demo-Actor-Id", "X-Demo-Role", "Idempotency-Key"]` (không dùng `*`).
- Hiện trạng code (`backend/app/main.py` + `backend/app/config.py`): `main.py` đặt `allow_methods=["GET"]`, `allow_headers=["*"]`, không đặt `allow_credentials` (mặc định `False`); `cors_origins_from_env()` trong `config.py` trả `["*"]` khi `CORS_ORIGINS` trống hoặc không có. **Thay đổi sang cấu hình trên vào ngày `2026-12-18`.**

### 14.13 Ánh xạ tầng theo AGENTS.md (Layered Architecture + DI)

| Tầng | Backend (`backend/app/`) | Frontend (`frontend/src/`) | AI (`ai/app/`) |
|---|---|---|---|
| Presentation | `api/routes.py`, `api/schemas.py`, `api/dependencies.py` mỏng; chỉ nhận `Depends(...)` và trả response; `main.py` dịch application error → envelope lỗi 14.7 cho Write API (read API giữ format cũ tối nay) | `screens/`, `components/` gọi qua hook DI; không `fetch`/`localStorage` trực tiếp | `api/routes.py`, `api/schemas.py`; chỉ expose `/v1/explain`, `/v1/draft` |
| Application | Service ghi mới (proposal/consent/AI orchestration) trong `application/` + ports mới trong `application/ports.py` (`ProposalRepository`, `DemoActorRepository`, `ConsentRepository`, `IdempotencyStore`, ...); `AiAdvisorPort` thêm method draft ngày `18/12`; application errors mang `code`/`message` | Sơn mở rộng port `RevenueRepository` và `AiAdvisorService` (`application/ports.ts`) | `application/advisor_service.py` giữ guardrail consent/IN_TRANSIT/advisory |
| Domain | Luật thuần phê duyệt + state machine + ràng buộc actor (ví dụ module `domain/approval.py`) — không I/O, không framework; unit test thuần | Luật thuần trong `domain/` (types, approval, consent); không React/fetch | `domain/models.py`, `domain/prompts.py` thuần |
| Infrastructure | Adapter persistence mới cho proposal/consent/demo actor/idempotency/audit; `HttpAiAdvisorAdapter` gọi `AI_URL`, timeout ≥ 60s, map payload/response, không import `api` | `HttpRevenueRepository` (mở rộng) + `HttpAiAdvisorService` (mới) implement port tương ứng | `MockLlmAdapter`/adapter LLM thật giữ sau cấu hình `ai/app/container.py` |
| Composition Root | `backend/app/container.py` là **nơi duy nhất** wiring adapter thật vào service | Chỉ **một dòng wiring** trong `src/di/container.ts` để chọn HTTP/mock cho AI (và repo) | `ai/app/container.py` |

- Mọi test kiến trúc AST (`backend/tests/test_architecture_layers.py`, `ai/tests/test_ai_architecture.py`, `frontend/src/di/architecture.test.ts`) phải tiếp tục pass.
- Frontend không bao giờ gọi trực tiếp AI service hay DB; AI chỉ nhận request từ backend qua `/v1/explain`, `/v1/draft`.

### 14.14 Danh sách điểm cần chốt (open confirmations) và ghi nhận breaking consent

**Cho Sơn (Frontend):**
- Chốt mapping DTO mới vào `frontend/src/domain/types.ts`; mở rộng `RevenueRepository`, `AiAdvisorService`; dùng đúng `next_actions` server trả, không tự suy diễn.
- Không tự tạo proposal, không gửi `amount`/`approval_level`/approver names/order context/`consent_granted`/PII; chỉ gửi các trường ở 14.3.
- Xử lý `409 PROPOSAL_STALE`/`STATE_CONFLICT`/`ORDER_IN_TRANSIT_LOCKED` bằng refetch `GET /api/orders/{order_id}`; gửi `X-Demo-Actor-Id`/`X-Demo-Role`; lấy actor từ `GET /api/demo-actors` (P1, demo-only).
- Sinh `Idempotency-Key` cho `submit`/`approve`/`reject`/`wait-confirmations`; retry dùng lại cùng key; xử lý replay và `409 IDEMPOTENCY_CONFLICT`.
- Chốt UI consent theo response chuẩn hóa mới + PUT partial; fail-closed khi API lỗi; luôn hiển thị đủ hai purpose.
- Explain/draft dùng response camelCase; chờ tối đa 75s; hiển thị `advisoryOnly`/disclaimer.

**Cho Huy (AI Service):**
- Xác nhận payload backend → AI khớp `OrderAdvisoryRequest`/`DraftRequest`; response snake_case đúng `what_happened, why, next_step, advisory_only, disclaimer` và `draft_type, content, advisory_only, disclaimer`.
- Xác nhận `AiAdvisorPort` cần thêm method draft ngày `18/12`; backend map `content → text`, snake → camel và tự sinh `generatedAt`.
- Xác nhận không nhận PII; giữ guardrail consent gate, khóa `IN_TRANSIT`, `advisory_only`, disclaimer; backend timeout ≥ 60s → lỗi `503 AI_UNAVAILABLE`.
- Xác nhận backend kiểm tra consent trước và sau lời gọi AI; thu hồi giữa lúc gọi → hủy kết quả, không lưu vào `ai_analyses` và trả `403 CONSENT_REVOKED`; kết quả explain/draft thành công được lưu vào `ai_analyses`.

**Cho engine:**
- Xác nhận engine tạo `action_proposals` là nguồn duy nhất; tự tính `approval_level` (0/1/2) và bước kế tiếp; client không tạo proposal.
- Xác nhận rerun supersedes proposal đang mở (`stale_at`, `superseded_by_action_id`), giữ `APPROVED`/`REJECTED`, bảo toàn hành vi `IN_TRANSIT`; ghi stale → `409 PROPOSAL_STALE`.
- Chốt nơi lưu wait-confirmation lúc code `18/12` giữa cột trên `reconciliation_results` và bảng mới `wait_confirmations`, đảm bảo tương thích rerun.
- Xác nhận enum audit events và ràng buộc ghi audit cùng transaction.
- Xác nhận seed `demo_actors`, quy tắc hai `actor_id` khác nhau cho cấp 2, submitter không duyệt, cửa hàng một chủ cần người được ủy quyền thứ hai.

**Ghi nhận breaking change `GET /api/merchants/{merchant_id}/consent`:**
- Cả ba thành viên xác nhận đổi từ `{representative_name, purpose, status, at}` sang `{merchant_id, vpbank_sharing, ai_explanation, updated_at, updated_by}` là **breaking có chủ ý**.
- Đồng bộ 3 nơi trong ngày `18/12`: `backend/app/api/schemas.py`, `frontend/src/domain/types.ts`, `backend/CONTRACT.md`, kèm test smoke/contract, theo `docs/CODE_CONVENTION.md` mục 5.

### 14.15 Ghi chú kiểm chứng

- Tối `2026-12-17`: **chỉ viết hợp đồng này** trong `backend/CONTRACT.md`; không đổi code, schema, frontend, AI, không commit.
- Ngày `2026-12-18`: hiện thực code + schema + test đối chiếu hợp đồng này.
- Lệnh kiểm chứng bắt buộc backend theo `AGENTS.md`:
  ```bash
  cd backend && python -m unittest discover -s tests -v
  ```
- Frontend và AI dùng lệnh tương ứng trong `AGENTS.md` mục 5 trước khi báo hoàn thành.

### 14.16 Làm rõ định danh người duyệt (Thịnh, tối `2026-12-17`)

- BRD chỉ chốt ba điều: **hai người duyệt có định danh khác nhau**, **người nộp bị cấm duyệt ở cả hai cấp** (không chỉ "không phải người duyệt thứ hai"), và **không ai được duyệt cả hai cấp**.
- Vai trò nghiệp vụ cụ thể của cửa hàng **chưa được chốt**; đây là câu hỏi cần hỏi mentor.
- Hợp đồng này dùng role generic: **người duyệt cấp 1** (`APPROVER_L1`) và **người duyệt cấp 2** (`APPROVER_L2`) gắn với định danh actor có tên (`display_name` từ `demo_actors`).
- Đề xuất ánh xạ thực tế (⚠️ **đang chờ mentor và Yen xác nhận — không phải luật đã chốt, không hardcode**): kế toán hoặc trưởng vận hành duyệt cấp 1 (không phải "kế toán trưởng"); chủ cửa hàng duyệt cấp 2; người nộp là nhân viên kế toán hoặc nhân viên vận hành.
- Cửa hàng một chủ vẫn cần một **người được ủy quyền thứ hai**; một người không thể tự duyệt cả hai cấp.

## 15. Channel Scores + VPBank Alternative (contract v0.3 — slice S1)

- Phạm vi slice S1: chỉ hợp đồng + DTO types (`backend/CONTRACT.md`, `backend/app/api/schemas.py`, `frontend/src/domain/types.ts`); chưa có route, runtime hay UI code.
- Advisory-only; tiền là số nguyên VND; không PII. Trường không có bằng chứng trả `null`, không trả `0` giả.

### 15.1 Endpoint và xác thực demo

`GET /api/merchants/{merchant_id}/channel-scores`

- Header demo theo 14.1: `X-Demo-Actor-Id`, `X-Demo-Role` (bắt buộc; `Idempotency-Key` không bắt buộc vì đây là read API).
- Actor và `merchant_id` phải cùng cửa hàng; khác cửa hàng → `404 NOT_FOUND` (không tiết lộ resource có tồn tại hay không).
- Thiếu/không hợp lệ actor → `401 ACTOR_REQUIRED`; role thiếu/không khớp roster → `403 ROLE_FORBIDDEN`.
- Lỗi theo envelope 14.7; thành công HTTP `200`, trả JSON trực tiếp không bọc envelope.

### 15.2 Trọng số và tiêu chí chấm kênh

Bảy tiêu chí, tổng trọng số 100 (P-13):

| key | weight |
|---|---:|
| `fee_vs_contract` | 15 |
| `effective_fee` | 15 |
| `payout_speed` | 20 |
| `match_rate` | 20 |
| `money_at_risk` | 15 |
| `debt_age` | 5 |
| `third_party_dependence` | 10 |

- Điểm từng tiêu chí quy về thang `0–100` (điểm cao hơn = tốt hơn cho cửa hàng).
- Mỗi criterion item:

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `key` | một trong 7 key ở trên | Mã tiêu chí |
| `weight` | int | Trọng số |
| `status` | `"available" \| "derived" \| "missing"` | `available` = có bằng chứng đo được; `derived` = suy ra từ bằng chứng có sẵn theo luật; `missing` = không đủ bằng chứng |
| `value` | number \| null | Giá trị thô theo `unit`; `null` khi `missing` |
| `unit` | string | Đơn vị cố định của tiêu chí (ví dụ `ratio`, `days`, `VND`, `count`) |
| `score` | number \| null | Điểm 0–100; `null` khi `missing` |
| `source` | string \| null | Nguồn bằng chứng; `null` khi `missing` |
| `as_of` | string ISO-8601 date \| null | Ngày dữ liệu; `null` khi `missing` |

- Không impute, không điền mặc định, không dùng dữ liệu giả gán cho VPBank để chấm.

### 15.3 Coverage, điểm tổng và xếp hạng

- `coverage_weight = sum(weight)` của các tiêu chí có `status` là `available` hoặc `derived` (0–100).
- `partial_score = sum(score_i * weight_i) / 100` trên các tiêu chí đã có điểm, **giữ nguyên mẫu số 100, không renormalize theo coverage**; `null` nếu `coverage_weight == 0`.
- `total_score`: chỉ có giá trị khi `coverage_weight == 100` (cả 7 tiêu chí available/derived). Thiếu bất kỳ tiêu chí nào → `total_score = null`; **không** renormalize partial vào total, **không** impute. Khi đủ coverage, `total_score == partial_score`.
- `rank`: `null` khi `total_score == null`; ngược lại xếp hạng 1-based trong các kênh có `total_score`, giảm dần theo `total_score`, hòa điểm xếp theo `channel_code` tăng dần.
- Làm tròn `partial_score`/`total_score` tới 2 chữ số thập phân khi trả JSON.

`ChannelScoresResponse`:

| Trường | Kiểu |
|---|---|
| `merchant_id` | string |
| `as_of` | string ISO-8601 date (ngày đánh giá) |
| `weights` | object 7 key → int (`ChannelScoreWeights`) |
| `channels` | `ChannelScore[]` |
| `recommendation` | `ChannelRecommendation` |
| `vpbank_alternative` | `VpbankAlternative \| null` |

`ChannelScore`:

| Trường | Kiểu |
|---|---|
| `channel_code` | string |
| `criteria` | `ChannelScoreCriterion[]` (luôn đủ 7 item theo thứ tự bảng trọng số; item thiếu vẫn có mặt với `status = "missing"`) |
| `coverage_weight` | int 0–100 |
| `partial_score` | number \| null |
| `total_score` | number \| null |
| `rank` | int \| null |

### 15.4 Khuyến nghị

`ChannelRecommendation`:

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `status` | `"keep_current" \| "recommend_switch" \| "consider_switch_partial_evidence"` | Kết luận khuyến nghị |
| `headline_vnd_delta` | int \| null | Chênh lệch VND có dấu của phương án so với hiện tại (âm = tiết kiệm); `null` khi không đủ bằng chứng so phí |
| `missing` | string[] | Các criterion key còn thiếu trong phép so (không trùng, sắp xếp) |
| `reason_codes` | string[] | Mã lý do ổn định (uppercase) cho client hiển thị |

Quy tắc quyết định (so kênh hiện tại với phương án thay thế tốt nhất; `gap = alternative.total_score - current.total_score`):

- Chỉ khi **cả hai phía** có `coverage_weight == 100`:
  - `gap >= 10` → `recommend_switch`.
  - `gap < 10` → `keep_current`.
- Nếu một trong hai phía có `coverage_weight < 100` → `consider_switch_partial_evidence`; không kết luận `keep_current`/`recommend_switch` khi thiếu bằng chứng; `total_score`/`rank` của phía thiếu là `null`; chỉ công bố `partial_score` + `coverage_weight` + `missing`.
- Không có phương án thay thế: `keep_current` nếu kênh hiện tại coverage 100, ngược lại `consider_switch_partial_evidence`.

Mã `reason_codes` chuẩn: `KEEP_CURRENT_WITHIN_GAP`, `SWITCH_GAP_AT_LEAST_10`, `PARTIAL_EVIDENCE`, `MISSING_CRITERIA`, `NO_ALTERNATIVE` (client xử lý mã lạ như thông tin bổ sung).

### 15.5 VPBank Alternative

- Chỉ trả `vpbank_alternative` khác `null` khi khuyến nghị kênh nêu dịch vụ không phải của VPBank, hoặc giữ cấu hình không phải VPBank, và có sản phẩm VPBank gần nhất cho dòng tiền; không áp dụng cho hành động cấp đơn (khiếu nại/hoàn tiền).
- Ánh xạ dòng tiền → sản phẩm gần nhất:
  - thẻ/ví/QR cổng trên web → `EcomPay`;
  - VietQR/chuyển khoản → `MerchantQR`;
  - thẻ tại quầy → `SmartPOS` hoặc `SoftPOS`;
  - COD và sàn → không có sản phẩm thay thế cùng dòng tiền (`vpbank_alternative = null`; khiếu nại cấp đơn chỉ hỗ trợ bằng chứng).
- Biểu phí VPBank công bố, hiệu lực `2026-08-01`, **chưa VAT** (P-11 / S-20):

| Sản phẩm | `fee_rate` | `fee_fixed_vnd` | Ghi chú |
|---|---:|---:|---|
| `MerchantQR` | 0.003 | 0 | 0,3% (VietQR Pay) |
| `EcomPay` | 0.007 | 1500 | 0,7% + 1.500 VND/giao dịch, thẻ nội địa |
| `SmartPOS` | 0 | 200000 | Thuê 200.000 VND/tháng |
| `SoftPOS` | 0 | 50000 | Thuê 50.000 VND/tháng |

- `fee_rate` là phân số thập phân (`0.003` = 0,3%; `0.007` = 0,7%).
- Không dùng phí ưu đãi 0% đã hết hạn; không dùng phí trong dữ liệu giả làm phí VPBank.

`VpbankAlternative`:

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `product` | `"MerchantQR" \| "EcomPay" \| "SmartPOS" \| "SoftPOS"` | Sản phẩm VPBank gần nhất |
| `kind` | `"replacement" \| "channel_shift"` | `replacement` = thay cùng dòng tiền; `channel_shift` = giữ cấu hình hiện tại và chuyển/dịch dòng tiền sang sản phẩm VPBank gần nhất |
| `fee_rate` | number | Theo bảng phí |
| `fee_fixed_vnd` | int | Theo bảng phí |
| `fee_source` | `"vpbank_published_2026-08-01"` | Luôn giá trị cố định |
| `payout_timing` | `"needs_vpbank_confirmation"` | VPBank chưa công bố thời gian tiền về; không bịa/ước lượng |
| `estimated_fee_vnd` | int \| null | Phí ước tính theo biểu phí công bố và dữ liệu quy mô cửa hàng; `null` nếu thiếu dữ liệu quy mô |
| `vnd_delta_headline` | int \| null | Chênh lệch VND có dấu so với lựa chọn hiện tại/top; âm = tiết kiệm; chỉ nêu "tiết kiệm phí" khi đủ biểu phí và điều kiện so |
| `coverage` | `{coverage_weight, missing[]}` | Coverage của các tiêu chí của phương án |
| `criteria` | `ChannelScoreCriterion[]` | Cùng shape criterion item ở 15.2; tiêu chí thiếu đánh dấu `missing`, không impute |

`VpbankAlternativeCoverage`:

| Trường | Kiểu |
|---|---|
| `coverage_weight` | int 0–100 |
| `missing` | string[] criterion key |

### 15.6 Explain / Draft response bổ sung `source` và `model`

- `POST /api/orders/{order_id}/explain` và `POST /api/orders/{order_id}/draft` **giữ nguyên** hợp đồng 14.3 và 14.9: path, request body, consent gate, khóa `IN_TRANSIT` cho draft, error codes, `advisory_only`, disclaimer, lưu `ai_analyses`.
- Response camelCase bổ sung 2 trường ở cả hai endpoint:

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `source` | `"mock" \| "http"` | Adapter đã tạo response: `mock` = mock advisor/LLM; `http` = gọi AI Service qua HTTP |
| `model` | string (không rỗng) | Định danh model đã sinh nội dung (ví dụ `mock-llm` cho mock; tên model thật cho http); không chứa PII |

- Shape explain đầy đủ: `{orderId, whatHappened, why, nextStep, advisoryOnly, disclaimer, generatedAt, source, model}`.
- Shape draft đầy đủ: `{orderId, draftType, text, advisoryOnly, disclaimer, generatedAt, source, model}`.
- Đồng bộ 3 nơi theo `docs/CODE_CONVENTION.md` mục 5:
  1. `backend/CONTRACT.md` (mục 15.6 này)
  2. `backend/app/api/schemas.py` (`OrderExplanationResponse`, `DraftResponse`, `AiResponseSource`)
  3. `frontend/src/domain/types.ts` (`OrderExplanationResponse`, `DraftResponse`, `AiResponseSource`)

### 15.7 Kiểm chứng slice S1

- Slice S1 chỉ thêm hợp đồng + DTO types; chưa sửa route/runtime/UI.
- Backend: `cd backend && python -m unittest discover -s tests -v`
- Frontend: `cd frontend && npm test && npm run lint && npm run build`
- Contract test riêng cho mục 15 sẽ bổ sung khi hiện thực route (slice sau).

## 16. P1 Cashflow Slim (F-12 / F-13 / F-14 — contract v0.4, slice S1)

- Phạm vi slice S1: chỉ hợp đồng + DTO types (`backend/CONTRACT.md`, `backend/app/api/schemas.py`, `frontend/src/domain/types.ts`); chưa có route, service, domain runtime hay UI.
- Advisory-only; tiền là số nguyên VND; không PII. Trường không có bằng chứng trả `null`, không trả `0` giả.
- Mọi endpoint trong mục này dùng header demo 14.1: `X-Demo-Actor-Id` và `X-Demo-Role` (bắt buộc; `Idempotency-Key` không bắt buộc). Actor và `merchant_id` phải cùng cửa hàng; khác cửa hàng → `404 NOT_FOUND`. Thiếu/không hợp lệ actor → `401 ACTOR_REQUIRED`; role thiếu/không khớp roster → `403 ROLE_FORBIDDEN`. Lỗi theo envelope 14.7; thành công HTTP `200`, JSON trực tiếp không bọc envelope.

### 16.1 Endpoint P1

| Method & path | Request | Response `200` | Lỗi chính |
|---|---|---|---|
| `GET /api/merchants/{merchant_id}/cashflow/timeline?milestone=T1\|T2\|T3` | Query `milestone` mặc định `T2`; giá trị ngoài enum → `422 VALIDATION_ERROR` | `CashflowTimelineResponse` | 401, 403, 404, 422 |
| `GET /api/merchants/{merchant_id}/cashflow-health` | — | `CashflowHealthResponse` | 401, 403, 404 |
| `POST /api/merchants/{merchant_id}/cashflow-health/ai-summary` | `{}` | `CashflowAiSummary` | 401, 403 `CONSENT_REQUIRED`/`CONSENT_REVOKED`, 404, 503 `AI_UNAVAILABLE` |
| `GET /api/merchants/{merchant_id}/vpbank-summary/preview` | — | `VpbankSummaryResponse` (`summary_id = null`) | 401, 403 `CONSENT_REQUIRED`, 404 |
| `POST /api/merchants/{merchant_id}/vpbank-summary` | `{}` | `VpbankSummaryResponse` (`summary_id` được set) | 401, 403 `CONSENT_REQUIRED`, 404 |

### 16.2 F-12 Cashflow Timeline

- Milestone chuẩn:
  - `T1`: `as_of = 2026-11-30`, `mode = "simulation"`, `simulation = true`.
  - `T2`: `as_of = 2026-12-02`, `mode = "standard"`, `simulation = false` — snapshot chuẩn.
  - `T3`: `as_of = 2026-12-04`, `mode = "simulation"`, `simulation = true`.
- `base_as_of = 2026-12-02` cho mọi milestone (luôn dựa trên snapshot T2).
- **Safe Gate:** milestone simulation không bao giờ ghi/ghi đè snapshot standard. Chỉ tái đánh giá cohort `IN_TRANSIT` từ kết quả T2 đã lưu; `grace_end_date = expected_payout_date + 1 day`; với `as_of` của milestone: `as_of > grace_end_date` → `OVERDUE`, ngược lại `IN_TRANSIT`. Tiền, exposure và root cause không đổi.
- T1/T3 là **simulation cohort view**, **không phải** historical rerun đầy đủ; đơn đã settled/exception không được suy diễn ngược (reverse-derived).
- `counts` chỉ tính trên cohort `IN_TRANSIT` của T2 (`cohort_total`, `in_transit`, `overdue`).
- `base_snapshot` là đếm cố định của T2 (`total_orders`, `matched`, `exception_other`, `in_transit`), không phụ thuộc milestone đang xem.
- `changed_orders[]` là các đơn đổi trạng thái so với T2: `{order_id, channel_code, from_status, to_status, expected_payout_date, grace_end_date, open_exposure_vnd}`; `from_status`/`to_status` ∈ `IN_TRANSIT|OVERDUE`.
- `in_transit_vnd`: tổng tiền của các đơn còn `IN_TRANSIT` trong cohort; `overdue_vnd`: tổng tiền của các đơn đã `OVERDUE` trong cohort.
- `supplementary_statement`: `{status, simulated, note}`. T3: `status = "simulated_no_new_evidence"`, `simulated = true`, `note` nêu rõ đây là kiểm tra mô phỏng, không có bằng chứng tiền mới và không bao giờ được trình bày như sao kê thật. T1/T2: `status = "not_applicable"`, `simulated = false`.
- Response `CashflowTimelineResponse`: `merchant_id`, `milestone`, `as_of`, `base_as_of`, `mode`, `simulation`, `label`, `counts`, `base_snapshot`, `in_transit_vnd`, `overdue_vnd`, `changed_orders[]`, `supplementary_statement`.

### 16.3 F-13 Cashflow Health (CS1–CS5, Rating P-10)

- `as_of` = `base_as_of` = `2026-12-02`; `total_orders` = tổng đơn của merchant.
- `expected_net = contractual_net_vnd ?? estimated_net_vnd` (fallback `estimated_net_vnd` khi `contractual_net_vnd` null).
- CS1: `verified_received_vnd` = tổng `actual_net_vnd` của các đơn có `root_cause_code = "NONE"` (matched orders); `matched_orders` = số đơn đó.
- CS2: đơn due = `expected_payout_date <= base_as_of`, `expected_net` khác null, `root_cause_code != "IN_TRANSIT"`. `numerator_vnd = Σ clamp(actual_net_vnd, 0, expected_net)`, `denominator_vnd = Σ expected_net`, `ratio = numerator_vnd / denominator_vnd` (`null` khi `denominator_vnd == 0`).
- CS3a (thu thừa): `open_exposure_vnd < 0` và `root_cause_code != "IN_TRANSIT"`; `count`, `amount_vnd = Σ abs(open_exposure_vnd)`, `ratio = count / total_orders` (`null` khi `total_orders == 0`).
- CS3b (sai lệch khác): `is_exception` và không phải thu thừa (`open_exposure_vnd >= 0`) và `root_cause_code != "IN_TRANSIT"`; `count`, `exposure_vnd = Σ open_exposure_vnd dương`, `ratio = count / total_orders` (`null` khi `total_orders == 0`).
- CS4 (hiển thị): `channels[] = {channel_code, gross_vnd, share}` với `gross_vnd = Σ customer_payable_vnd`, `share = gross_vnd / tổng gross` (`0` nếu tổng gross = 0); `top_channel_code`/`top_channel_share` theo gross lớn nhất (hòa → `channel_code` tăng dần), `null` khi không có kênh; `cod_share` = share của các kênh có `channel_code` chứa `COD` (không phân biệt hoa thường), `null` khi không có kênh COD.
- CS5 (hiển thị): đơn `IN_TRANSIT`; `in_transit` = số đơn, `expected_net_vnd = Σ (expected_net ?? customer_payable_vnd)`, `payable_vnd = Σ customer_payable_vnd`.
- CS1/CS4/CS5 chỉ hiển thị, không tham gia xếp hạng.

Rating P-10:

| Component | stable | watch | action | insufficient |
|---|---|---|---|---|
| CS2 | ratio `>= 0.98` | `>= 0.95` | `< 0.95` | ratio `null` |
| CS3a | ratio `== 0` | — | ratio `> 0` | ratio `null` |
| CS3b | ratio `<= 0.02` | `<= 0.05` | `> 0.05` | ratio `null` |

- Xếp hạng chung theo thứ tự mức độ nghiêm trọng: `action > watch > insufficient > stable`.
- `rating = {level, label_vi, reasons[]}`; `label_vi`: `stable` = `Ổn định`, `watch` = `Cần theo dõi`, `action` = `Cần xử lý`, `insufficient` = `Chưa đủ dữ liệu`; mỗi reason `{code, text}` với `code` ổn định (uppercase) và `text` tiếng Việt không PII.
- `thresholds = {cs2_stable_min: 0.98, cs2_watch_min: 0.95, cs3a_stable_max: 0.0, cs3b_stable_max: 0.02, cs3b_watch_max: 0.05}`.
- `parameter_source = "team_proposed_pending_vpbank_confirmation"`, `not_credit_score = true`, disclaimer bắt buộc: ngưỡng là tham số đề xuất chờ VPBank xác nhận, không phải điểm tín dụng.
- `ai_summary`: `{status, bullets, source, model, generated_at, advisory_only, disclaimer, notice}`. `status`: `consent_required | not_requested | generated | unavailable`; `bullets` là mảng đúng 3 chuỗi khi `generated`, ngược lại `null`; `source`: `mock | http | null`; `model`, `generated_at`, `disclaimer`, `notice`: string | null; `advisory_only` boolean. `GET cashflow-health` mặc định `ai_summary.status = "not_requested"` khi chưa gọi POST.
- Response `CashflowHealthResponse`: `merchant_id`, `as_of`, `total_orders`, `cs1..cs5`, `rating`, `thresholds`, `parameter_source`, `not_credit_score`, `disclaimer`, `ai_summary`.

### 16.4 AI summary POST

`POST /api/merchants/{merchant_id}/cashflow-health/ai-summary`, body `{}`.

- Consent `ai_explanation` đọc từ DB mỗi lần, không cache, fail-closed: kiểm tra **trước** và **sau** lời gọi advisor.
  - Tắt/không đọc được: `403 CONSENT_REQUIRED`.
  - Bị thu hồi giữa lúc gọi: hủy kết quả, không trả nội dung, `403 CONSENT_REVOKED`.
- Audit: `AI_CASHFLOW_SUMMARY_REQUESTED` khi thành công; `AI_REQUEST_BLOCKED` khi thiếu/thu hồi consent hoặc AI lỗi/guard fail.
- Advisor port `summarize_cashflow` chỉ nhận payload whitelist metrics (CS1–CS5, rating, thresholds, as_of, total_orders); **không PII**, không dữ liệu đơn/khách hàng.
- Mock advisor: template 3 bullets, gắn `source = "mock"`, `model = "mock-template-v1"`.
- HTTP advisor: `POST {AI_URL}/v1/cashflow-summary`, timeout **>= 60 giây**; lỗi mạng/timeout/5xx/response sai → `503 AI_UNAVAILABLE`; **không fallback mock im lặng**.
- Guard số liệu: mọi con số xuất hiện trong `bullets` phải khớp metrics/thresholds được phép; lệch → `503 AI_UNAVAILABLE`.
- Response `CashflowAiSummary` (cùng shape `ai_summary`): 3 bullets, `advisory_only = true`, disclaimer.

### 16.5 F-14 VPBank summary

- `GET /api/merchants/{merchant_id}/vpbank-summary/preview` và `POST /api/merchants/{merchant_id}/vpbank-summary` đều yêu cầu consent `vpbank_sharing = true`, đọc DB mỗi lần, fail-closed; tắt/không đọc được/thu hồi → `403 CONSENT_REQUIRED`.
- Audit: `VPBANK_SUMMARY_PREVIEWED` (preview), `VPBANK_SUMMARY_CREATED_SIMULATED` (create), `VPBANK_SUMMARY_BLOCKED` (consent thiếu/thu hồi/lỗi).
- Preview trả `summary_id = null`; create trả `summary_id` chuỗi do server sinh. Cả hai chỉ mô phỏng: `delivery.mode = "simulated"`, `delivery.sent = false`, `delivery.recipient = "VPBank"`. Không gửi thật, không RM portal, không tự động chia sẻ.
- `ai_summary`: chỉ `generated` khi consent `ai_explanation = true`; nếu `ai_explanation` tắt → `status = "consent_required"`, `bullets = null`. Nếu AI lỗi → `status = "unavailable"`, số liệu health vẫn trả bình thường.
- Response `VpbankSummaryResponse`: `summary_id` (string | null), `merchant_id`, `period {as_of, label}`, `generated_at`, `health` (cùng shape `CashflowHealthCore`: CS1–CS5 + rating + thresholds + parameter_source + not_credit_score + disclaimer, `as_of`, `total_orders`), `ai_summary`, `delivery {mode, sent, recipient}`, `contains_pii = false`, `disclaimer`.
- Không trả `order_id`, dữ liệu khách hàng, chi tiết giao dịch, điểm tín dụng, số tiền vay; không có kết luận tự động.

### 16.6 DTO types đồng bộ 3 nơi

Các type/DTO mới đã đồng bộ `backend/app/api/schemas.py` và `frontend/src/domain/types.ts`:

- Timeline: `CashflowMilestone`, `CashflowMode`, `CashflowCohortStatus`, `CashflowSupplementaryStatus`, `CashflowTimelineCounts`, `CashflowBaseSnapshot`, `CashflowChangedOrder`, `CashflowSupplementaryStatement`, `CashflowTimelineResponse`.
- Health: `CashflowHealthLevel`, `CashflowParameterSource`, `CashflowAiSummaryStatus`, `CashflowCs1`, `CashflowCs2`, `CashflowCs3a`, `CashflowCs3b`, `CashflowChannelShare`, `CashflowCs4`, `CashflowCs5`, `CashflowRatingReason`, `CashflowRating`, `CashflowThresholds`, `CashflowAiSummary`, `CashflowHealthCore`, `CashflowHealthResponse`, `CashflowAiSummaryRequest`.
- VPBank: `VpbankSummaryPeriod`, `VpbankSummaryDelivery`, `VpbankSummaryResponse`.

### 16.7 Kiểm chứng slice S1

- Slice S1 chỉ thêm hợp đồng + DTO types; chưa sửa route/runtime/UI.
- Backend: `cd backend && python -m unittest discover -s tests -v`
- Frontend: `cd frontend && npm test && npm run lint && npm run build`
- Contract test riêng cho mục 16 sẽ bổ sung khi hiện thực route (slice sau).

## 17. Flexible Roles & Approval Policy (contract v0.5 — slice S1 backend)

- Phạm vi: cấu hình vai trò linh hoạt phía backend — shop tự định nghĩa vai trò theo tập quyền cố định, không fix cứng theo tên role; chính sách phê duyệt theo từng cửa hàng; seed role mẫu và actor RM VPBank demo.
- Advisory-only; tiền là số nguyên VND; không PII.
- **Lưu ý header demo:** `X-Demo-Actor-Id` / `X-Demo-Role` chỉ dùng cho môi trường demo. Production phải dùng phiên đăng nhập Google như nhánh develop (không tin header demo từ client). Khi hợp nhất develop, cơ chế xác thực demo này phải được thay bằng session Google ở production.

### 17.1 Permission cố định (domain)

Quyền là tập hữu hạn cố định trong code (domain), không cho shop tự thêm mã quyền mới. Nhãn tiếng Việt dùng cho API trả về:

| `code` | `label` |
|---|---|
| `reconciliation.view` | Xem đối soát và chi tiết đơn |
| `proposal.submit` | Gửi đề xuất xử lý |
| `proposal.approve_l1` | Duyệt đề xuất cấp 1 |
| `proposal.approve_l2` | Duyệt đề xuất cấp 2 |
| `consent.manage` | Quản lý đồng ý chia sẻ và AI |
| `roles.configure` | Cấu hình vai trò và chính sách duyệt |
| `vpbank_summary.view` | Xem tóm tắt VPBank |

Mã quyền không hợp lệ trong request → `422 VALIDATION_ERROR`.

### 17.2 Lưu trữ và seed

Bảng mới (SQLite, migrate bằng `ensure_write_schema`):

- `merchant_roles(role_id TEXT PK, merchant_id TEXT, name TEXT, is_template INTEGER)`
- `role_permissions(role_id TEXT, permission TEXT, PRIMARY KEY(role_id, permission))`
- `merchant_approval_policy(merchant_id TEXT PK, policy TEXT)`
- `demo_actors` bổ sung cột `role_id TEXT` (nullable, migrate bằng `ALTER TABLE ... ADD COLUMN`).

Seed idempotent cho mọi merchant:

- 4 role mẫu, `role_id = {merchant_prefix}_role_{suffix}` với `merchant_prefix = merchant_id.lower().replace("-", "")`:
  - `{prefix}_role_owner` — `Chủ shop` — tất cả 7 quyền.
  - `{prefix}_role_accountant` — `Kế toán` — `reconciliation.view`, `proposal.submit`.
  - `{prefix}_role_ops_lead` — `Trưởng vận hành` — `reconciliation.view`, `proposal.approve_l1`.
  - `{prefix}_role_rm_vpbank` — `RM VPBank` — `vpbank_summary.view`.
- Actor demo hiện có được gán mặc định: `SUBMITTER` → `Kế toán`, `APPROVER_L1` → `Trưởng vận hành`, `APPROVER_L2` → `Chủ shop`.
- Thêm actor RM demo mỗi merchant: `actor_id = {prefix}_rm_vpbank`, `display_name = "RM VPBank demo"`, cột legacy `role = "RM_VPBANK"`, gán role `{prefix}_role_rm_vpbank`.
- Seed lại không nhân đôi role/actor; **chỉ seed role mẫu khi merchant chưa có role nào** (không ghi đè role shop đã sửa); chỉ gán `role_id` cho actor còn `NULL`.
- `merchant_approval_policy` mặc định `DUAL_CONTROL` khi chưa có bản ghi.

### 17.3 Xác thực và kiểm quyền

- `X-Demo-Role` phải khớp **một trong hai**:
  - `role_id` đang gán cho actor (`demo_actors.role_id`); hoặc
  - alias legacy (`SUBMITTER`, `APPROVER_L1`, `APPROVER_L2`, `RM_VPBANK`) khớp cột `demo_actors.role` cũ.
- Actor không hợp lệ/không có → `401 ACTOR_REQUIRED`; header role không khớp → `403 ROLE_FORBIDDEN`.
- Actor xác thực trả kèm `permissions` (list), `role_id`, `role_name`. `GET /api/demo-actors` trả thêm 3 trường này cho mỗi actor.
- Kiểm quyền thực hiện server-side theo permission, không theo tên role cố định:
  - `GET /api/orders/{order_id}`: cần `reconciliation.view` (RM VPBank → `403 ROLE_FORBIDDEN`).
  - `POST /api/proposals/{action_id}/submit`: cần `proposal.submit`.
  - `POST /api/proposals/{action_id}/approve` / `reject`: cần `proposal.approve_l1` cho bước 1, `proposal.approve_l2` cho bước 2 (với ngoại lệ SOLE xem 17.4).
  - `PUT /api/merchants/{merchant_id}/consent`: cần `consent.manage`.
  - `POST /api/orders/{order_id}/wait-confirmations`: cần `reconciliation.view`.
  - `POST /api/demo/reset`: mọi actor demo hợp lệ cùng roster, trừ RM VPBank (`403 ROLE_FORBIDDEN`).
- Cross-shop vẫn `404 NOT_FOUND` như hiện tại (không tiết lộ resource tồn tại).
- `next_actions` do domain tính từ `permissions` + `policy` của merchant (thay cho `actor_role`), giữ tương thích hành vi cũ ở `DUAL_CONTROL`; đơn `IN_TRANSIT` vẫn chỉ `["wait_confirmation", "explain"]`.

### 17.4 Chính sách phê duyệt theo cửa hàng

- `DUAL_CONTROL` (mặc định): giữ nguyên luật cũ — submitter bị cấm duyệt/từ chối ở cả 2 cấp (`403 SELF_APPROVAL_FORBIDDEN`), cấp 2 cần hai `actor_id` khác nhau (`403 DUPLICATE_APPROVER`), đúng quyền theo cấp (`proposal.approve_l1` ở bước 1, `proposal.approve_l2` ở bước 2), cấp 1 duyệt xong là `APPROVED` với `approval_level = 1`.
- `SOLE_OWNER_2STEP` (cửa hàng một chủ):
  - Actor có `proposal.approve_l2` được tự submit, duyệt bước 1 và xác nhận bước 2; **cùng actor hai bước được phép chỉ ở chế độ này**; **submitter == approver được phép chỉ ở chế độ này**.
  - Mọi đề xuất `approval_level >= 1` (kể cả `approval_level = 1`) đều cần đủ 2 bước mới `APPROVED`: bước 1 ghi quyết định level 1, trạng thái vẫn `PENDING_APPROVAL`; bước 2 ghi quyết định level 2 → `APPROVED`.
  - Bước 1 chấp nhận quyền `proposal.approve_l1` hoặc `proposal.approve_l2`; bước 2 bắt buộc `proposal.approve_l2`.
  - Bước 2 bắt buộc `note` lý do không rỗng sau khi trim; thiếu → `422 VALIDATION_ERROR`. Lý do đã `mask_text()` và ghi vào audit (`reason`).
  - `reject` ở SOLE chỉ cần một bước và đưa đề xuất về `REJECTED` ngay (không chặn submitter trùng/người duyệt trùng).
  - Audit ghi đủ từng bước như hiện tại: `PROPOSAL_APPROVAL_RECORDED` mỗi bước, `PROPOSAL_APPROVED` khi bước cuối chuyển `APPROVED`.

### 17.5 API quản trị vai trò & policy

Tất cả dùng header demo 17.3; actor khác cửa hàng → `404 NOT_FOUND`; lỗi theo envelope 14.7; thành công HTTP `200`, JSON trực tiếp.

| Method & path | Quyền cần | Request | Response `200` |
|---|---|---|---|
| `GET /api/merchants/{merchant_id}/roles` | actor hợp lệ cùng shop | — | `{permissions: [{code,label}], roles: [{role_id,name,is_template,permissions[],actor_count}], policy}` |
| `POST /api/merchants/{merchant_id}/roles` | `roles.configure` | `{name, permissions[]}` | `RoleView` (`role_id` sinh dạng `{prefix}_role_{uuid8}`) |
| `PUT /api/merchants/{merchant_id}/roles/{role_id}` | `roles.configure` | `{name, permissions[]}` | `RoleView` (sửa được cả role mẫu) |
| `DELETE /api/merchants/{merchant_id}/roles/{role_id}` | `roles.configure` | — | `{deleted: true, role_id}` |
| `PUT /api/merchants/{merchant_id}/actors/{actor_id}/role` | `roles.configure` | `{role_id}` | `{actor_id, role_id, role_name}` |
| `GET /api/merchants/{merchant_id}/policy` | actor hợp lệ cùng shop | — | `{merchant_id, policy}` |
| `PUT /api/merchants/{merchant_id}/policy` | `roles.configure` | `{policy: DUAL_CONTROL \| SOLE_OWNER_2STEP}` | `{merchant_id, policy}` |

Luật cứng:

- Tên role rỗng sau trim → `422 VALIDATION_ERROR`; trùng tên trong cùng shop → `409 ROLE_NAME_CONFLICT`.
- Permission không hợp lệ → `422 VALIDATION_ERROR`.
- Role không thuộc shop / actor không thuộc shop → `404 NOT_FOUND`.
- **Chống tự khóa:** không được bỏ `roles.configure` khỏi role của chính actor đang gọi → `403 ROLE_FORBIDDEN`.
- Xóa role còn actor được gán → `409 ROLE_IN_USE`.
- Gán actor vào role khác shop → `404 NOT_FOUND`; actor có thể dùng `role_id` hoặc alias legacy hợp lệ cho các request sau.
- Audit mọi thao tác ghi qua `audit_logs`: `ROLE_CREATED`, `ROLE_UPDATED`, `ROLE_DELETED`, `ACTOR_ROLE_ASSIGNED`, `APPROVAL_POLICY_CHANGED`; `reason` ghi tên role hoặc policy (đã mask khi cần).

### 17.6 Demo reset

`POST /api/demo/reset` (demo mode; mọi actor demo trừ RM VPBank) ngoài khôi phục proposal/consent như cũ còn:

- Xóa toàn bộ role tùy biến và role mẫu hiện có, seed lại 4 role mẫu cho mọi merchant.
- Gán lại actor demo về role mặc định theo legacy role (`SUBMITTER` → Kế toán, `APPROVER_L1` → Trưởng vận hành, `APPROVER_L2` → Chủ shop, `RM_VPBANK` → RM VPBank).
- Đặt lại policy mọi merchant về `DUAL_CONTROL`.
- Vẫn ghi đúng một audit `DEMO_RESET` như hiện tại.

### 17.7 Điểm lệch với nhánh develop (cần hợp nhất sau)

- Develop đang dùng khái niệm `ActorRole` và `ApprovalPolicy` cố định (của Huy) gắn với quy trình duyệt cũ; slice này thay bằng bảng role động theo `merchant_id` + tập `role_permissions` + `merchant_approval_policy`.
- Cần hợp nhất sau:
  - Thống nhất enum/type `ApprovalPolicy` (dual vs sole-owner 2-step) giữa frontend/develop và backend contract này; giữ `DUAL_CONTROL` làm mặc định tương thích hành vi cũ.
  - Bỏ dần alias legacy `SUBMITTER`/`APPROVER_L1`/`APPROVER_L2`/`RM_VPBANK` phía client sau khi frontend chuyển sang dùng `role_id` trả từ `GET /api/merchants/{merchant_id}/roles` và `GET /api/demo-actors`.
  - Thay header demo (`X-Demo-Actor-Id`/`X-Demo-Role`) bằng phiên đăng nhập Google ở production như develop; giữ header demo chỉ cho môi trường demo.
  - Đồng bộ lại `next_actions` nếu phía frontend develop còn tự suy diễn theo `ActorRole`; server vẫn là nguồn duy nhất.
  - Đồng bộ 3 nơi (schema/backend, `frontend/src/domain/types.ts`, `CONTRACT.md`) trước khi nối UI role/policy.
