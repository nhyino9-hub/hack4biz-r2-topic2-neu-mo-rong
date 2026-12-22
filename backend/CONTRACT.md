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
- `matched_vnd`: sum of `customer_payable_vnd` of orders with `root_cause_code = 'NONE'` for the merchant, channel, latest `as_of_date`, and latest `rule_version` (`0` when none).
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
| `DashboardChannelSummary` | `channel_code`, `orders`, `match_rate`, `matched_vnd`, `gross_vnd`, `deductions_vnd`, `effective_fee_rate`, `avg_settlement_days`, `open_discrepancies`, `open_exposure_vnd` |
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

### Authentication & Session Requirement

- All `/api/*` merchant read endpoints (`GET /api/merchants`, `GET /api/merchants/{merchant_id}/dashboard`, `GET /api/merchants/{merchant_id}/orders`, `GET /api/orders/{order_id}`, `GET /api/merchants/{merchant_id}/audit-logs`, `GET /api/merchants/{merchant_id}/consent`), AI endpoints (`POST /api/orders/{order_id}/explain`, `POST /api/orders/{order_id}/draft`, `POST /api/orders/{order_id}/vpbank-suggestion`, `POST /api/merchants/{merchant_id}/vpbank-advisory`, `POST /api/merchants/{merchant_id}/period-summary`, `POST /api/merchants/{merchant_id}/cashflow-summary`, `POST /api/assistant/query`, `GET /api/assistant/investigations/{investigation_id}`), and operations endpoints require a valid signed `X-Session-Token` header (issued by `POST /api/auth/demo` or `POST /api/auth/google`) and return HTTP `401` when missing or invalid.
- Only `GET /health`, `POST /api/auth/demo`, `POST /api/auth/google`, `GET /api/auth/config`, and `POST /api/integrations/zalo/webhook` (authenticated via `X-Bot-Api-Secret-Token`) are public.
- Signed-in sessions not authorized for a `merchant_id` (including unknown merchant IDs) receive HTTP `403` from RBAC before querying the database; unknown `order_id` lookups return HTTP `404` for order-level roles.
- All AI endpoints — including `GET /api/assistant/investigations/{investigation_id}` — always resolve consent from the database (fail-closed `403` when `PENDING`, `REVOKED`, or when consent lookup fails) and ignore client-supplied consent booleans and `actor_role`.
- For `rm_vpbank` sessions calling `POST /api/assistant/query`, `authorized_merchant_ids` forwarded to the AI service is filtered to only the session's merchants with active dual DB consent (`ai_explanation` and `vpbank_sharing`, fail-closed on missing, revoked, or failed consent lookups), and forwarded `history` turns are filtered the same way (dropping any turn whose content mentions a merchant ID not in that dual-consented list).

Example (`curl`):

```bash
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/api/auth/demo \
  -H "Content-Type: application/json" \
  -d '{"profile":"merchant_owner"}' | python3 -c "import sys,json; print(json.load(sys.stdin)['session_token'])")

curl -s http://127.0.0.1:8000/api/merchants -H "X-Session-Token: $TOKEN"
```

## 13. Decision log and assumptions

- Dataset stays outside Git; `B1_DATASET_DIR` default `backend/data`; manifest only in the repo.
- Card rail with no fee match: `contractual_net_vnd = null`, `estimated_net_vnd` from `CARD_DOM`, `rail_assumption = true`. Practice oracle blanks net for these rows.
- Partial/failed/pending/held payments do not produce an expected payout date, matching the practice oracle.
- A settlement sale line proves capture only when no payment row exists for the order.
- Contract selection uses the order date. In this dataset `completed_at` date always equals the order date, so this is not observable in the practice set.
- Ageing uses positive overdue exposure only; excess (negative) exposure is reported separately.
- API priority values are the stable `P1`/`P2`/`P3`/`NONE` strings from the frontend mock; any numeric score stays internal.
- `GET /api/merchants/{merchant_id}/approvers` returns a bare JSON array of tenant-scoped approver options (`[{id, display_name, role_label, is_current_user}]`, PII-masked, blocked for `rm_vpbank`).
- All `/api/*` read, AI, and operations endpoints require `X-Session-Token` (HTTP `401` without a valid token); RBAC and DB-backed consent enforcement always run on signed-in sessions.
