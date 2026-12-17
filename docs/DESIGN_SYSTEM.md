# DOSANA Design System

Hệ thống thiết kế giao diện thống nhất cho **DOSANA** (*Một sản phẩm trong hệ sinh thái VPBank*) — nền tảng đối soát doanh thu & dòng tiền đa kênh cho SME bán lẻ.

> **Quy tắc số 1 cho lập trình viên & AI agent:**
> Nguồn chân lý duy nhất của token là [`frontend/src/index.css`](../frontend/src/index.css) (CSS / Tailwind v4) và [`frontend/src/lib/designTokens.ts`](../frontend/src/lib/designTokens.ts) (JS / Recharts).
> **Tuyệt đối không hardcode mã màu `#hex` trực tiếp trong `screens/` hay feature `components/`.**

---

## 1. Bản sắc & Nguyên tắc thị giác

- **Tông chủ đạo:** Tài chính tin cậy, sạch sẽ, hiện đại theo sắc xanh ngọc lục bảo **VPBank / DOSANA Emerald** trên nền mint sáng (`#eef6f2`) và bề mặt trắng tinh gọn.
- **Độ rõ ràng tài chính (Financial Clarity):**
  - Mọi con số tiền VND, phần trăm, mã đơn (`ORD-xxxxx`), ngày tháng dùng `tabular-nums` để căn thẳng hàng khi quét bảng.
  - Phân biệt rõ bằng **cả màu sắc lẫn icon/nhãn chữ** (không bao giờ chỉ dựa vào màu để truyền đạt trạng thái):
    - **Thu thừa của khách (Overpaid / P1):** Đỏ cảnh báo (`status-danger`) — ưu tiên xử lý cao nhất.
    - **Chưa nhận đủ / Lệch tiền (Underpaid / Exception):** Cam hổ phách (`status-warning`).
    - **Đang về (In-transit):** Xanh dương trung tính (`status-info`) — **không phải thất thoát**, không tô đỏ/cam gây hiểu nhầm.
    - **Khớp / Đã đối soát (Matched / Healthy):** Xanh ngọc thương hiệu (`status-success` / `brand`).
- **Tôn trọng in ấn & trợ năng:** hỗ trợ `print:*` cho báo cáo đối soát kỳ, `prefers-reduced-motion: reduce`, `:focus-visible` rõ nét bằng viền `ring` xanh ngọc.

---

## 2. Kiến trúc Token 3 tầng (Primitive → Semantic → Component)

```text
Layer 1: Primitive Tokens   (--emerald-600, --ink-950, --red-600 ...)   → Giá trị thô duy nhất
            │
            ▼
Layer 2: Semantic Tokens    (--brand, --ink, --status-danger-bg ...)    → Vai trò ngữ nghĩa + ánh xạ @theme inline của Tailwind v4
            │
            ▼
Layer 3: Component Tokens   (.dosana-sidebar, .dosana-shell, .dosana-card, <StatusPill />, <ChannelBadge />)
```

### 2.1 Bảng màu cốt lõi (Semantic Tokens dùng qua Tailwind)

| Nhóm | CSS Variable | Tailwind Class | Giá trị gốc | Mục đích sử dụng |
|---|---|---|---|---|
| **Brand Primary** | `--brand` | `bg-brand`, `text-brand` | `#0e7a5a` | Hành động thương hiệu, icon điểm nhấn, đường doanh thu chính |
| **Brand Dark** | `--brand-dark` | `bg-brand-dark`, `text-brand-dark` | `#0a5a43` | Avatar merchant, hover brand, link hành động |
| **Brand Deep** | `--brand-deep` | `bg-brand-deep` | `#064d38` | Đỉnh gradient sidebar |
| **App Canvas** | `--background` | `bg-background` | `#eef6f2` | Nền tổng thể ngoài khung shell |
| **Card Surface** | `--card` | `bg-card` | `#ffffff` | Thẻ KPI, bảng, popover, modal |
| **Surface Tint** | `--surface-tint` | `bg-surface-tint` | `#f7fcfa` | Nền vùng nội dung chính |
| **Surface Subtle** | `--surface-subtle` | `bg-surface-subtle` | `#f7faf9` | Item danh sách trong popover, ô trạng thái phụ |
| **Surface Hover** | `--surface-hover` | `hover:bg-surface-hover` | `#eef8f4` | Hover hàng / item tương tác |
| **Surface Border** | `--surface-border` | `border-surface-border` | `#dbe7e1` | Viền nút tròn, popover, thẻ phụ |
| **Border Subtle** | `--surface-border-subtle` | `border-surface-border-subtle` | `#edf2f0` | Đường kẻ phân tách nhẹ trong card/popover |
| **Ink Primary** | `--ink` | `text-ink` | `#12231d` | Tiêu đề, số liệu chính, mã đơn hàng |
| **Ink Secondary** | `--ink-secondary` | `text-ink-secondary` | `#455650` | Nhãn phụ, tên nguyên nhân gốc |
| **Ink Muted** | `--ink-muted` | `text-ink-muted` | `#5c6d67` | Mô tả phụ, timestamp, ghi chú |

### 2.2 Màu trạng thái đối soát (Status Tokens)

| Trạng thái | Background Token | Text Token | Ý nghĩa |
|---|---|---|---|
| **Danger / Overpaid (`overpaid`, `P1`)** | `bg-status-danger-bg` (`#feeceb`) | `text-status-danger-fg` (`#b91c1c`) | Thu thừa của khách, cần hoàn/xử lý khẩn |
| **Danger Solid (Badge đếm / chấm thông báo)** | `bg-status-danger-solid` (`#dc2626`) | `text-white` | Badge số lượng yêu cầu xử lý trên sidebar |
| **Warning / Underpaid (`underpaid`, `P2`)** | `bg-status-warning-bg` (`#fff3e0`) | `text-status-warning-fg` (`#9a4a0c`) | Chưa nhận đủ, chậm đối soát, lệch phí |
| **Info / In-transit (`in_transit`)** | `bg-status-info-bg` (`#e7f1ff`) | `text-status-info-fg` (`#1d4ed8`) | Tiền đang trong hạn SLA, chưa phải lỗi |
| **Success / Reconciled (`reconciled`)** | `bg-status-success-bg` (`#e3f6ee`) | `text-status-success-fg` (`#0e7a5a`) | Đã khớp hoàn toàn, dòng tiền an toàn |

### 2.3 Màu biểu đồ & Kênh bán hàng

- **Chart Palette (`--chart-1` → `--chart-5` & `CHART_COLORS` trong `src/lib/designTokens.ts`):**
  - `--chart-1`: `#0e7a5a` (Doanh thu / Kênh top 1)
  - `--chart-2`: `#25b482` (Kênh top 2)
  - `--chart-3`: `#5ccf9f` (Đã đối soát / Kênh top 3)
  - `--chart-4`: `#a4e6cb` (Đang chờ về / Kênh top 4)
  - `--chart-5`: `#ccefe0` (Kênh top 5)
- **Channel Badges (`<ChannelBadge channelCode="..." />`):**
  - `SHOPEE` / `SFOOD`: `bg-channel-shopee text-white` (`#ee4d2d`)
  - `TIKTOK`: `bg-channel-tiktok text-white` (`#111827`)
  - `LAZADA`: `bg-channel-lazada text-white` (`#0f146d`)
  - `GRAB`: `bg-channel-grab text-white` (`#00b14f`)
  - `WEB` / `POS` / khác: `bg-status-success-bg text-status-success-fg` (`#e3f6ee` / `#0e7a5a`)

---

## 3. Typography & Định dạng số liệu

- **Font chữ:**
  - Sans / Heading / UI: `'Be Vietnam Pro'` (tải local qua `@fontsource/be-vietnam-pro`) theo Brand Identity v1.0.
  - Bảng - Sans / Heading: `'Onest Variable', system-ui, sans-serif` (tải local qua `@fontsource-variable/onest`, hỗ trợ đầy đủ dấu tiếng Việt). số liệu: `'Inter Variable'` (`@fontsource-variable/inter`), tự áp cho `.tabular-nums` và `[data-slot=table]`.
  - Logo, app icon, mascot DOSA: `frontend/public/brand/`; dùng `<DosaMascot mood=... />` cho trạng thái chào, suy nghĩ, phân tích, cảnh báo, hoàn thành, đề xuất, bảo vệ, chờ.
  - Monospace: `ui-monospace, SFMono-Regular, Consolas, monospace` — chỉ dùng cho mã định danh (`ORD-00047`, `MCH-018`, `record_id`).

| Vai trò | Size / Leading | Weight | Class khuyến nghị |
|---|---|---|---|
| Page Greeting / H1 | `22px` → `24px` / tight | `700` | `text-[22px] sm:text-[24px] font-bold tracking-tight text-ink` |
| Section / Card Title | `15px`–`16px` / snug | `600` | `text-[15px] font-semibold text-ink` |
| KPI Hero Figure | `24px`–`28px` / none | `700` | `text-2xl font-bold tracking-tight text-ink tabular-nums` |
| Body / Table Cell | `13px`–`14px` | `400`–`500` | `text-[13px] text-ink` |
| Table Header / Meta | `12px` | `500` | `text-xs font-medium text-ink-muted` |
| Pill / Badge | `11px` | `600` | `text-[11px] font-semibold whitespace-nowrap` |

**Quy tắc định dạng số:**
- Tiền VND đầy đủ: luôn gọi `formatVnd(amount)` từ `@/domain/rootCauses` (format `vi-VN` kèm `₫`, số âm giữ dấu rõ ràng).
- Luôn thêm `tabular-nums` cho mọi cột số, KPI, badge đếm, tooltip chart, ngày tháng.

---

## 4. Bố cục, Khoảng cách & Bo góc

- **Khung ứng dụng (App Shell):**
  - Container tối đa `max-w-[1680px]`, padding ngoài `p-2.5`, khoảng cách sidebar–panel `gap-2.5`.
  - **Left Sidebar (`.dosana-sidebar`):** rộng cố định `lg:w-[188px]`, bo góc `rounded-[20px]`, gradient xanh ngọc dọc, trên mobile/tablet tự chuyển thành thanh cuộn ngang.
  - **Main Content Panel (`.dosana-shell`):** bo góc `rounded-[24px]`, gradient trắng → mint rất nhẹ, `print:rounded-none print:bg-white`.
- **Thang bo góc (Radius Scale):**
  - Control nhỏ / nút / item nav: `rounded-[10px]` hoặc `rounded-lg` (`8px`–`10px`)
  - Card chuẩn (`.dosana-card`): `rounded-[16px]`
  - Shell & Sidebar: `rounded-[20px]`–`rounded-[24px]`
  - Pill / Avatar / Nút icon tròn: `rounded-full`
- **Đổ bóng (Elevation):** ưu tiên phẳng + viền mảnh (`border-surface-border`); chỉ dùng bóng xanh ngọc nhẹ (`.dosana-card`, `.dosana-shell`, `.dosana-popover`) để tạo chiều sâu tinh tế, tránh bóng đen nặng.

---

## 5. Thư viện Component chuẩn (`frontend/src/components/ui/`)

Ưu tiên tái sử dụng trước khi tạo mới:

| Component | File | Vai trò & Lưu ý |
|---|---|---|
| `Button` | `ui/button.tsx` | Variants: `default`, `outline`, `secondary`, `ghost`, `destructive`, `link`; Sizes: `xs`, `sm`, `default`, `lg`, `icon*` |
| `Card` | `ui/card.tsx` | Thẻ nội dung; ghép thêm class `.dosana-card` cho card dashboard nổi |
| `Badge` | `ui/badge.tsx` | Nhãn metadata chung (`default`, `secondary`, `destructive`, `outline`) |
| `StatusPill` | `ui/status-pill.tsx` | Nhãn trạng thái đối soát chuẩn (`overpaid`, `underpaid`, `in_transit`) kèm icon |
| `ChannelBadge` | `ui/channel-badge.tsx` | Icon vuông `18×18px` nhận diện kênh (`SHOPEE`, `TIKTOK`, `LAZADA`, `GRAB`, `SFOOD`, `WEB`, `POS`) |
| `Alert` | `ui/alert.tsx` | Cảnh báo lỗi API, cảnh báo nghiệp vụ |
| `Table` | `ui/table.tsx` | Bảng dữ liệu (header `12px`, cell padding dọc `12px`) |
| `Tabs` / `Select` / `Input` / `Label` | `ui/*.tsx` | Form & bộ lọc theo chuẩn Radix UI accessibility |

**Bộ Icon:** chỉ dùng `lucide-react` (stroke `1.75` mặc định, `2`–`2.2` khi active hoặc trong pill nhỏ). Không trộn nhiều bộ icon khác nhau.

---

## 6. Trạng thái giao diện bắt buộc (UI States)

Mọi màn hình tải dữ liệu từ API **phải** xử lý đủ 4 trạng thái:
1. **Loading:** Card/skeleton có `role="status"` và `aria-live="polite"`.
2. **Error:** `<Alert variant="destructive">` hiển thị thông điệp tiếng Việt dễ hiểu + nút **Thử lại** (không lộ stack trace hay raw URL nội bộ).
3. **Empty:** Thông điệp rõ ngữ cảnh (vd: *"Không có giao dịch cần chú ý."*) thay vì bảng trống trơn.
4. **Data / Degraded:** Hiển thị `<MockNotice />` khi chạy dữ liệu mock (`VITE_API_URL` trống); hiển thị `<AiBanner />` rõ tính chất *đề xuất tham khảo* cho mọi nội dung AI.

---

## 7. Checklist Do / Don't cho AI Agent

| Nên làm (DO) | Cấm làm (DON'T) |
|---|---|
| Dùng class Tailwind semantic (`text-ink`, `text-ink-muted`, `bg-brand`, `border-surface-border`, `bg-status-warning-bg`) | Viết mã hex trực tiếp (`text-[#12231d]`, `bg-[#feeceb]`) trong JSX |
| Tái sử dụng `<StatusPill />` và `<ChannelBadge />` từ `@/components/ui/` | Copy-paste lại hàm `StatusPill` hoặc `ChannelIcon` sang màn hình khác |
| Đọc màu biểu đồ Recharts từ `CHART_COLORS` trong `@/lib/designTokens` | Hardcode mảng màu hex rời rạc trong từng component biểu đồ |
| Gắn `tabular-nums` cho mọi số tiền, phần trăm, mã đơn | Để số nhảy chiều rộng khi lọc/cập nhật bảng |
| Dùng tiếng Việt tự nhiên, rõ nghiệp vụ SME (không bê nguyên tên biến snake_case lên UI) | Hiển thị nguyên `COD_NOT_REMITTED` mà không qua `rootCauseName()` |
| Giữ `aria-label`, `aria-hidden="true"` cho icon trang trí, hỗ trợ phím `Escape` cho popover | Dùng `<div onClick>` thay cho `<button type="button">` |
