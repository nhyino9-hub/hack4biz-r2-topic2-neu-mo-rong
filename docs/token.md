# Token giao diện DOSANA: trường nào dùng CSS như thế nào

## 1. Phạm vi và nguồn

Tài liệu áp dụng cho mã giao diện ở nhánh `docs/financial-model-v2` (`frontend/`); khi gộp nhánh, đặt cạnh `docs/DESIGN_SYSTEM.md`. Tệp mô tả trường dữ liệu nào dùng CSS và token nào cho giao diện React + Tailwind của ứng dụng đối soát doanh thu. Nguồn được dùng: `DESIGN_SYSTEM.md`, `designTokens.ts`, `index.css`, các component dùng chung trong `ui/` và ba màn hình mẫu trong `screens/`. Mỗi dòng ghi kèm `file:dòng` ở cột Nguồn; mục 9 liệt kê các chỗ code còn dùng màu cứng.

## 2. Kiến trúc token

Hệ thống gồm ba tầng: primitive → semantic → component (`DESIGN_SYSTEM.md:25-35`). Biến CSS khai báo trong `index.css`; hằng JS cho biểu đồ khai báo trong `designTokens.ts`.

| Tầng | Nội dung | Nơi khai báo | Nguồn |
|---|---|---|---|
| Primitive | Giá trị màu thô: `--emerald-*`, `--ink-*`, `--surface-*`, `--status-*`, `--channel-*` | `:root` trong `index.css` | `index.css:8-52`, `DESIGN_SYSTEM.md:28` |
| Semantic | Alias theo vai trò: `--brand`, `--ink`, `--ink-secondary`, `--ink-muted`, `--background`, `--card`, `--status-danger-bg`, `--chart-1`… | `:root` trong `index.css` | `index.css:54-94`, `DESIGN_SYSTEM.md:31` |
| Semantic → Tailwind | Ánh xạ `--color-*` sang lớp tiện ích Tailwind v4 trong `@theme inline` | `@theme inline` trong `index.css` | `index.css:97-176`, `DESIGN_SYSTEM.md:31` |
| Component (CSS) | `.surface`, `[data-slot='card']`, `.dosana-sidebar`, `.dosana-sidebar-glow`, `.dosana-shell`, `.dosana-card`, `.dosana-popover`; quy tắc `[data-slot='table-head']`, `[data-slot='table-cell']` | `@layer components` trong `index.css` | `index.css:195-252`, `DESIGN_SYSTEM.md:34` |
| Component (React) | `StatusPill`, `ChannelBadge`, `Alert`, `Badge`, `Button`, `Card`, `Table`, `Tabs`, `Input`, `ApprovalForm`, `AiAssist`, `AiBanner` | `ui/` | `ui/status-pill.tsx:4-40`, `ui/channel-badge.tsx:3-80`, `DESIGN_SYSTEM.md:122-131` |
| Token JS cho biểu đồ / SVG | `CHART_COLORS`, `CASHFLOW_CHART_COLORS`, `RECONCILIATION_SLICE_COLORS`; giá trị là chuỗi `var(--...)` | `designTokens.ts` | `designTokens.ts:6-28` |

- `designTokens.ts` chỉ chứa màu cho Recharts/SVG; không có hằng typography, spacing hay radius (`designTokens.ts:1-28`).
- Font, radius và bóng được khai báo trực tiếp trong `index.css`, không có hằng tương ứng trong `designTokens.ts` (`index.css:94`, `index.css:98-100`, `index.css:169-175`, `index.css:206-244`).
- Quy ước bắt buộc: không viết mã hex trực tiếp trong `screens/` hoặc component tính năng (`DESIGN_SYSTEM.md:5-7`, `DESIGN_SYSTEM.md:151`).

## 3. Bảng token màu

Giá trị ghi theo màu đã phân giải; tên primitive trong ngoặc đơn là biến nguồn trong `index.css`.

| Token | Biến CSS | Giá trị | Lớp Tailwind dùng | Áp dụng cho trường/thành phần | Nguồn |
|---|---|---|---|---|---|
| Brand chính | `--brand` | `#0e7a5a` (`--emerald-600`) | `bg-brand`, `text-brand`, `border-brand`, `ring-brand` | Viền tiêu điểm `:focus-visible` qua `--ring`; hành động thương hiệu, icon điểm nhấn, đường doanh thu chính theo tài liệu | `index.css:16,64,86,103,190`, `DESIGN_SYSTEM.md:41` |
| Brand đậm | `--brand-dark` | `#0a5a43` (`--emerald-800`) | `bg-brand-dark`, `text-brand-dark` | Hover brand, avatar merchant, link hành động theo tài liệu | `index.css:14,65,104`, `DESIGN_SYSTEM.md:42` |
| Brand sâu | `--brand-deep` | `#064d38` (`--emerald-950`) | `bg-brand-deep` | Điểm đầu gradient `.dosana-sidebar` | `index.css:12,66,105,209`, `DESIGN_SYSTEM.md:43` |
| Brand giữa | `--brand-mid` | `#096248` (`--emerald-900`) | `bg-brand-mid` | Điểm giữa 56% của gradient `.dosana-sidebar` | `index.css:13,67,106,210` |
| Brand nhạt | `--brand-light` | `#0c7455` (`--emerald-700`) | `bg-brand-light` | Điểm cuối gradient `.dosana-sidebar` | `index.css:15,68,107,211` |
| Brand accent | `--brand-accent` | `#1f9a72` (`--emerald-500`) | `bg-brand-accent`, `text-brand-accent` | Chỉ khai báo; không thấy dùng trong `ui/` và `screens/` | `index.css:17,69,108` |
| Nền ứng dụng | `--background` | `#eef6f2` (`--emerald-50`) | `bg-background` | Nền `body`; nền `Button` variant `outline` | `index.css:22,57,166,183`, `ui/button.tsx:13`, `DESIGN_SYSTEM.md:44` |
| Bề mặt thẻ | `--card` | `#ffffff` (`--surface-white`) | `bg-card` | `Card`; `Alert` mặc định; `Input` và `SelectTrigger` khi gắn thêm `bg-card` | `index.css:29,71,164,201`, `ui/card.tsx:14`, `ui/alert.tsx:10`, `screens/Orders.tsx:252` |
| Surface tint | `--surface-tint` | `#f7fcfa` | `bg-surface-tint` | Điểm giữa 50% gradient `.dosana-shell`; nền vùng nội dung chính theo tài liệu | `index.css:30,115,226`, `DESIGN_SYSTEM.md:46` |
| Surface mint | `--surface-mint` | `#edf8f3` | `bg-surface-mint` | Điểm cuối gradient `.dosana-shell` | `index.css:31,116,228` |
| Surface subtle | `--surface-subtle` | `#f7faf9` | `bg-surface-subtle` | Item danh sách trong popover, ô trạng thái phụ theo tài liệu | `index.css:32,117`, `DESIGN_SYSTEM.md:47` |
| Surface hover | `--surface-hover` | `#eef8f4` | `hover:bg-surface-hover` | Hover hàng / item tương tác theo tài liệu | `index.css:33,118`, `DESIGN_SYSTEM.md:48` |
| Surface border | `--surface-border` | `#dbe7e1` | `border-surface-border` | Viền `.dosana-popover`; viền nút tròn, popover, thẻ phụ theo tài liệu | `index.css:34,119,241`, `DESIGN_SYSTEM.md:49` |
| Surface border hover | `--surface-border-hover` | `#bfe3d4` | `border-surface-border-hover` | Chỉ khai báo; không thấy dùng trong `ui/` và `screens/` | `index.css:35,120` |
| Surface border subtle | `--surface-border-subtle` | `#edf2f0` | `border-surface-border-subtle` | Đường kẻ phân tách nhẹ; token `grid` của `CASHFLOW_CHART_COLORS` | `index.css:36,121`, `designTokens.ts:18`, `DESIGN_SYSTEM.md:50` |
| Chữ chính | `--ink` | `#12231d` (`--ink-950`) | `text-ink` | Tiêu đề, số liệu chính, mã đơn hàng theo tài liệu | `index.css:24,59,109`, `DESIGN_SYSTEM.md:51` |
| Chữ phụ | `--ink-secondary` | `#455650` (`--ink-700`) | `text-ink-secondary` | Nhãn phụ, tên nguyên nhân gốc theo tài liệu | `index.css:25,60,110`, `DESIGN_SYSTEM.md:52` |
| Chữ mờ | `--ink-muted` | `#5c6d67` (`--ink-500`) | `text-ink-muted` | Mô tả phụ, timestamp, ghi chú; token `axis` của `CASHFLOW_CHART_COLORS` | `index.css:27,61,111`, `designTokens.ts:19`, `DESIGN_SYSTEM.md:53` |
| Chữ subtle | `--ink-subtle` | `#52635c` (`--ink-600`) | `text-ink-subtle` | Chỉ khai báo; không thấy dùng trong `ui/` và `screens/` | `index.css:26,62,112` |
| Danger nền | `--status-danger-bg` | `#feeceb` | `bg-status-danger-bg` | `StatusPill` nhánh `overpaid`; nền cảnh báo thu thừa / lỗi | `index.css:38,124`, `ui/status-pill.tsx:8`, `DESIGN_SYSTEM.md:59` |
| Danger chữ | `--status-danger-fg` | `#b91c1c` | `text-status-danger-fg` | `StatusPill` nhánh `overpaid`; `RECONCILIATION_SLICE_COLORS.overpaid` | `index.css:39,125`, `ui/status-pill.tsx:8`, `designTokens.ts:26`, `DESIGN_SYSTEM.md:59` |
| Danger solid | `--status-danger-solid` | `#dc2626` | `bg-status-danger-solid` | Badge đếm / chấm thông báo theo tài liệu; không thấy dùng trong `ui/` và `screens/` | `index.css:40,126`, `DESIGN_SYSTEM.md:60` |
| Danger dot | `--status-danger-dot` | `#ef4444` | `bg-status-danger-dot` | Chấm thông báo; chỉ khai báo, không thấy dùng | `index.css:41,127` |
| Warning nền | `--status-warning-bg` | `#fff3e0` | `bg-status-warning-bg` | `StatusPill` nhánh `underpaid`; nền cảnh báo chưa nhận đủ, lệch phí | `index.css:42,128`, `ui/status-pill.tsx:19`, `DESIGN_SYSTEM.md:61` |
| Warning chữ | `--status-warning-fg` | `#9a4a0c` | `text-status-warning-fg` | `StatusPill` nhánh `underpaid`; `RECONCILIATION_SLICE_COLORS.action_needed` | `index.css:43,129`, `ui/status-pill.tsx:19`, `designTokens.ts:25`, `DESIGN_SYSTEM.md:61` |
| Info nền | `--status-info-bg` | `#e7f1ff` | `bg-status-info-bg` | `StatusPill` nhánh `in_transit` | `index.css:44,130`, `ui/status-pill.tsx:30`, `DESIGN_SYSTEM.md:62` |
| Info chữ | `--status-info-fg` | `#1d4ed8` | `text-status-info-fg` | `StatusPill` nhánh `in_transit`; `RECONCILIATION_SLICE_COLORS.pending` | `index.css:45,131`, `ui/status-pill.tsx:30`, `designTokens.ts:24`, `DESIGN_SYSTEM.md:62` |
| Success nền | `--status-success-bg` | `#e3f6ee` | `bg-status-success-bg` | `ChannelBadge` cho `WEB`, `POS`, kênh khác; trạng thái đã khớp theo tài liệu | `index.css:46,132`, `ui/channel-badge.tsx:55,64,73`, `DESIGN_SYSTEM.md:63` |
| Success chữ | `--status-success-fg` | `#0e7a5a` | `text-status-success-fg` | `ChannelBadge` cho `WEB`, `POS`, kênh khác; trạng thái đã khớp theo tài liệu | `index.css:47,133`, `ui/channel-badge.tsx:55,64,73`, `DESIGN_SYSTEM.md:63` |
| Shopee | `--channel-shopee` | `#ee4d2d` | `bg-channel-shopee` | `ChannelBadge` cho `SHOPEE` và `SFOOD` | `index.css:49,136`, `ui/channel-badge.tsx:8,46`, `DESIGN_SYSTEM.md:74` |
| TikTok | `--channel-tiktok` | `#111827` | `bg-channel-tiktok` | `ChannelBadge` cho `TIKTOK` | `index.css:50,137`, `ui/channel-badge.tsx:17`, `DESIGN_SYSTEM.md:75` |
| Lazada | `--channel-lazada` | `#0f146d` | `bg-channel-lazada` | `ChannelBadge` cho `LAZADA` | `index.css:51,138`, `ui/channel-badge.tsx:28`, `DESIGN_SYSTEM.md:76` |
| Grab | `--channel-grab` | `#00b14f` | `bg-channel-grab` | `ChannelBadge` cho `GRAB` | `index.css:52,139`, `ui/channel-badge.tsx:37`, `DESIGN_SYSTEM.md:77` |
| Chart 1 | `--chart-1` | `#0e7a5a` | `bg-chart-1`, `text-chart-1`, `var(--chart-1)` | `CHART_COLORS[0]`; `CASHFLOW_CHART_COLORS.revenue`; `RECONCILIATION_SLICE_COLORS.reconciled` | `index.css:88,146`, `designTokens.ts:7,15,23`, `DESIGN_SYSTEM.md:68` |
| Chart 2 | `--chart-2` | `#25b482` | `bg-chart-2`, `text-chart-2`, `var(--chart-2)` | `CHART_COLORS[1]`; kênh top 2 theo tài liệu | `index.css:89,145`, `designTokens.ts:8`, `DESIGN_SYSTEM.md:69` |
| Chart 3 | `--chart-3` | `#5ccf9f` | `bg-chart-3`, `text-chart-3`, `var(--chart-3)` | `CHART_COLORS[2]`; `CASHFLOW_CHART_COLORS.reconciled`; đã đối soát theo tài liệu | `index.css:90,144`, `designTokens.ts:9,16`, `DESIGN_SYSTEM.md:70` |
| Chart 4 | `--chart-4` | `#a4e6cb` | `bg-chart-4`, `text-chart-4`, `var(--chart-4)` | `CHART_COLORS[3]`; `CASHFLOW_CHART_COLORS.pending`; `RECONCILIATION_SLICE_COLORS.other` | `index.css:91,143`, `designTokens.ts:10,17,27`, `DESIGN_SYSTEM.md:71` |
| Chart 5 | `--chart-5` | `#ccefe0` | `bg-chart-5`, `text-chart-5`, `var(--chart-5)` | `CHART_COLORS[4]`; kênh top 5 theo tài liệu | `index.css:92,142`, `designTokens.ts:11`, `DESIGN_SYSTEM.md:72` |
| Foreground | `--foreground` | `#171717` | `text-foreground` | Chữ mặc định `body`; `TabsTrigger`; `Input`; `Badge` outline; `TableHead` | `index.css:58,165,183`, `ui/input.tsx:10`, `ui/badge.tsx:17`, `ui/tabs.tsx:65`, `ui/table.tsx:70` |
| Card foreground | `--card-foreground` | `#171717` | `text-card-foreground` | `Card`; `Alert` mặc định | `index.css:72,163`, `ui/card.tsx:14`, `ui/alert.tsx:10` |
| Primary nền | `--primary` | `#171717` | `bg-primary`, `bg-primary/5`, `border-primary/20` | `Button` mặc định; `Badge` default; nền `AiBanner`; hover hàng `Orders` dùng `hover:bg-primary/5` | `index.css:75,160`, `ui/button.tsx:11`, `ui/badge.tsx:11`, `ui/AiBanner.tsx:9`, `screens/Orders.tsx:443` |
| Primary chữ | `--primary-foreground` | `#ffffff` (`--surface-white`) | `text-primary-foreground` | Chữ trên `Button` mặc định; `Badge` default | `index.css:29,76,159`, `ui/button.tsx:11`, `ui/badge.tsx:11` |
| Secondary nền | `--secondary` | `#efede7` | `bg-secondary`, `hover:bg-secondary` | `Button` và `Badge` variant `secondary`; rãnh thanh tỷ lệ khớp | `index.css:77,158`, `ui/button.tsx:15`, `ui/badge.tsx:12-13`, `screens/Dashboard.tsx:292` |
| Secondary chữ | `--secondary-foreground` | `#171717` | `text-secondary-foreground` | `Button` và `Badge` variant `secondary` | `index.css:78,157`, `ui/button.tsx:15`, `ui/badge.tsx:12-13` |
| Muted nền | `--muted` | `#f4f2ed` | `bg-muted`, `hover:bg-muted`, `bg-muted/50`, `bg-muted/40` | Hover hàng bảng; `TableFooter`; `TabsList` mặc định; nền badge kênh; badge loại hình | `index.css:79,156`, `ui/table.tsx:44,57`, `ui/tabs.tsx:31`, `screens/Orders.tsx:464`, `screens/Dashboard.tsx:191` |
| Muted chữ | `--muted-foreground` | `#66625c` | `text-muted-foreground` | Mô tả, nhãn phụ, trạng thái tải/rỗng, placeholder, `[data-slot='table-head']` | `index.css:80,155,247`, `ui/alert.tsx:57`, `ui/tabs.tsx:27`, `ui/input.tsx:10`, `screens/Dashboard.tsx:159` |
| Destructive | `--destructive` | `#b42318` | `text-destructive`, `bg-destructive`, `border-destructive`, `bg-destructive/10`, `bg-destructive/5` | `Alert` destructive; `Badge` destructive; lỗi xác nhận form; trạng thái `aria-invalid`; badge và chấm "Lệch" bằng chứng | `index.css:83,152`, `ui/alert.tsx:12`, `ui/badge.tsx:15`, `ui/input.tsx:10`, `screens/OrderDetail.tsx:213,220` |
| Border | `--border` | `#e4e1da` | `border-border`, `border-t`, `border-b` | Viền mặc định toàn cục; `.surface`; bảng; đường kẻ phân tách | `index.css:84,151,180,202`, `ui/table.tsx:23,57`, `screens/Orders.tsx:372` |
| Input | `--input` | `#d3cfc6` | `border-input` | Viền `Input`; `Button` outline ở dark | `index.css:85,150`, `ui/input.tsx:10` |
| Ring | `--ring` | `#0e7a5a` (`--brand`) | `border-ring`, `ring-ring/50` | Viền focus `focus-visible:border-ring`; outline `:focus-visible` | `index.css:86,149,190`, `ui/button.tsx:7`, `ui/tabs.tsx:65`, `ui/badge.tsx:7` |

## 4. Trạng thái → màu

| Trạng thái / nhãn | Giá trị trong nguồn | Token màu | Lớp CSS / thành phần | Nguồn |
|---|---|---|---|---|
| Thu thừa của khách | `overpaid`; nhãn `Thu thừa của khách` | `--status-danger-bg`, `--status-danger-fg` | `StatusPill`: `inline-flex items-center gap-1 rounded-full bg-status-danger-bg px-2 py-0.5 text-[11px] font-semibold whitespace-nowrap text-status-danger-fg`; icon `CircleAlert` `size-3` `strokeWidth={2.2}` | `ui/status-pill.tsx:6-16`, `DESIGN_SYSTEM.md:17,59` |
| Chưa nhận đủ | `underpaid`; nhãn `Chưa nhận đủ` | `--status-warning-bg`, `--status-warning-fg` | `StatusPill`: thay cặp `bg-status-warning-bg text-status-warning-fg`; icon `TriangleAlert` `size-3` `strokeWidth={2.2}` | `ui/status-pill.tsx:17-27`, `DESIGN_SYSTEM.md:18,61` |
| Đang về | `in_transit`; nhãn `Đang về` | `--status-info-bg`, `--status-info-fg` | `StatusPill`: thay cặp `bg-status-info-bg text-status-info-fg`; icon `Clock` `size-3` `strokeWidth={2.2}` | `ui/status-pill.tsx:28-38`, `DESIGN_SYSTEM.md:19,62` |
| Đã đối soát / khớp | `reconciled` | `--status-success-bg`, `--status-success-fg`; lát biểu đồ `reconciled` dùng `--chart-1` | `StatusPill` không có nhánh `reconciled`; `ChannelBadge` `WEB`/`POS`/khác dùng cặp success; `RECONCILIATION_SLICE_COLORS.reconciled = var(--chart-1)` | `DESIGN_SYSTEM.md:63`, `ui/status-pill.tsx:5-39`, `ui/channel-badge.tsx:52-78`, `designTokens.ts:23` |
| Cảnh báo lỗi tải dữ liệu (API) | `variant="destructive"` | `--destructive`; nền `--card`; viền/nền phủ `border-destructive/40 bg-destructive/5` | `Alert` + `AlertDescription` + `Button` outline `size="sm"` nhãn `Thử lại`; icon `CircleAlert` | `ui/alert.tsx:11-12`, `screens/Dashboard.tsx:222-244`, `screens/Orders.tsx:211-233`, `screens/OrderDetail.tsx:136-158` |
| Lỗi khi chạy AI | `explainError`, `draftError` | `--destructive` | `Alert variant="destructive"` + `className="border-destructive/40 bg-destructive/5"`; `Button` outline `Thử lại` | `ui/AiAssist.tsx:320-339`, `ui/AiAssist.tsx:480-499` |
| Bằng chứng lệch | `item.mismatch` | `--destructive`; nền hiện mã hex `#fdf3f2` | Chấm `bg-destructive`; badge `bg-destructive text-white` + `TriangleAlert` nhãn `Lệch`; khung `border-destructive/50 bg-[#fdf3f2]` (lệch, nên dùng `bg-status-danger-bg`); chấm không lệch dùng `bg-[#b8b3a9]` | `screens/OrderDetail.tsx:213-224` |
| Lỗi xác nhận form duyệt | `isDuplicateApprover` | `--destructive` | `<p role="alert" className="text-xs font-medium text-destructive">` dưới `Input` | `ui/ApprovalForm.tsx:174-183` |
| Lỗi sao chép bản nháp | `copyError` | `--destructive` | `<p role="alert" className="text-xs font-medium text-destructive">` | `ui/AiAssist.tsx:532-539` |
| Trường nhập không hợp lệ | `aria-invalid` | `--destructive` | `Input`: `aria-invalid:border-destructive aria-invalid:ring-destructive/20`; `aria-invalid:bg-destructive/5` | `ui/input.tsx:10`, `ui/ApprovalForm.tsx:161-163` |
| Thành công — không cần hành động | `approval_level === 0`; nhãn `Không cần hành động — chờ hết hạn` | Màu cứng `emerald-300/50/900/700`; token nên dùng `--status-success-bg`, `--status-success-fg` | `Alert role="status"`; nền/viền `border-emerald-300 bg-emerald-50 text-emerald-900`; icon `CircleCheck` `text-emerald-700`; chữ `font-semibold text-emerald-900` | `ui/ApprovalForm.tsx:43-52` |
| Thành công — đã ghi nhận cục bộ | `justSubmitted`; nhãn `Đã ghi nhận (mock) — chưa gửi backend` | Màu cứng `emerald-300/50/900/700`; token nên dùng `--status-success-bg`, `--status-success-fg` | `Alert role="status" aria-live="polite"`; cùng cặp lớp với mục trên | `ui/ApprovalForm.tsx:203-214` |
| Cảnh báo yêu cầu Maker–Checker | `needsSecond`; nhãn `Yêu cầu Maker–Checker (2 người duyệt độc lập)` | Màu cứng `amber-300/50/900/700`; token nên dùng `--status-warning-bg`, `--status-warning-fg` | `Alert role="note"`; `border-amber-300 bg-amber-50 text-amber-900`; icon `Users` `text-amber-700` | `ui/ApprovalForm.tsx:94-108` |
| Cảnh báo khóa AI | `!aiConsentAllowed`; lý do: chưa kiểm tra xong, không xác minh được, `REVOKED`, chưa bật đồng ý | Màu cứng `amber-300/50/950/800/400/100`; token nên dùng `--status-warning-bg`, `--status-warning-fg` | `Alert role="status"`; `border-amber-300 bg-amber-50 text-amber-950`; icon `Lock` `text-amber-800`; `Button` outline `border-amber-400 bg-white text-amber-950 hover:bg-amber-100` | `ui/AiAssist.tsx:247-276` |
| Cảnh báo IN_TRANSIT khi soạn nháp | `isInTransit` (`root_cause_code === 'IN_TRANSIT'`) | Màu cứng `amber-300/50/950/800`; theo quy ước IN_TRANSIT dùng `--status-info-bg`, `--status-info-fg` | `Alert role="status"`; icon `Lock` `text-amber-800` | `ui/AiAssist.tsx:120`, `ui/AiAssist.tsx:399-410`, `DESIGN_SYSTEM.md:19,62` |
| Nhãn AI toàn cục | `AiBanner`; nhãn `AI chỉ đề xuất — không tự thực thi` | `--primary` (#171717) cho nền/viền; `--foreground`; `--muted-foreground`; không dùng `--brand` | `Alert role="note"`: `border-primary/20 bg-primary/5 px-3.5 py-2.5`; icon `Info` `text-muted-foreground`; chữ `text-sm font-semibold text-foreground` | `ui/AiBanner.tsx:4-18` |
| Nhãn "Mô phỏng AI" | `Badge variant="outline"`; nhãn `Mô phỏng AI — chưa nối dịch vụ AI` | Màu cứng `#cbe4d8`, `#f2fbf7`, `#0a5a43`; token gần nhất `--surface-border-hover`, `--surface-tint`, `--brand-dark` | `Badge` outline với `border-[#cbe4d8] bg-[#f2fbf7] text-[#0a5a43]` | `ui/AiAssist.tsx:233-238` |
| Badge metadata chung | `Badge` variant | `default`: `--primary`; `secondary`: `--secondary`; `destructive`: `--destructive`; `outline`: `--border`, `--foreground`; `ghost`: `--muted`; `link`: `--primary` | `badgeVariants` cva; khung `h-5 rounded-4xl border border-transparent px-2 py-0.5 text-xs font-medium` | `ui/badge.tsx:6-27` |
| Nút | `Button` variant | `default`: `--primary`; `outline`: `--border`, `--background`; `secondary`: `--secondary`; `ghost`: `--muted`; `destructive`: `--destructive`; `link`: `--primary` | `buttonVariants` cva; `disabled:opacity-50`; `focus-visible:ring-ring/50` | `ui/button.tsx:6-41` |
| Đang tải / rỗng | `loading`, `notFound`, mảng dữ liệu rỗng | `--card`, `--muted-foreground` | `Card role="status"`; tải có `aria-live="polite"`; chữ `text-sm text-muted-foreground` | `screens/Dashboard.tsx:204-220`, `screens/Orders.tsx:193-209`, `screens/OrderDetail.tsx:118-134` |
| Quá hạn / trong hạn | Không có nhãn trạng thái riêng trong `ui/` và `screens/` | Không có ánh xạ màu riêng | IN_TRANSIT hiển thị chữ `Tiền đang về trong hạn quyết toán — chưa cần hành động` và `Không cần hành động — chờ hết hạn`; tài liệu ghi `Tiền đang trong hạn SLA, chưa phải lỗi` | `screens/OrderDetail.tsx:181-183`, `screens/Orders.tsx:482-486`, `ui/ApprovalForm.tsx:49`, `DESIGN_SYSTEM.md:62` |
| Ưu tiên `P1` / `P2` / `P3` / `NONE` | `PRIORITY_LABEL`: `P1`, `P2`, `P3`, `Không` | Tài liệu gắn `P1` với danger, `P2` với warning; code chỉ hiển thị chữ, không tô màu | `TableCell` chữ thường | `screens/Orders.tsx:46-51,488-490`, `DESIGN_SYSTEM.md:59,61` |
| Trạng thái duyệt `NONE` / `PROPOSED` / `PENDING_APPROVAL` / `APPROVED` / `REJECTED` | `APPROVAL_STATUS_LABEL`: `Không cần duyệt`, `Đã đề xuất`, `Chờ phê duyệt`, `Đã duyệt`, `Từ chối` | Không có ánh xạ màu trong nguồn | `TableCell` chữ thường; `SelectItem` hiển thị `nhãn (mã)` | `screens/Orders.tsx:53-59,363-365,497-500` |
| Đang tải AI | `explainLoading`, `draftLoading` | Màu cứng `#dceae3`, `#f7fcfa`, `#455650`, `#0e7a5a`; token gần nhất `--surface-border`, `--surface-tint`, `--ink-secondary`, `--brand` | `<p role="status">` `border-[#dceae3] bg-[#f7fcfa] text-[#455650]`; icon `LoaderCircle` `animate-spin text-[#0e7a5a]` | `ui/AiAssist.tsx:310-318`, `ui/AiAssist.tsx:464-478` |

### Màu biểu đồ đối soát khai báo trong `designTokens.ts`

| Hằng | Khóa | Giá trị | Nguồn |
|---|---|---|---|
| `RECONCILIATION_SLICE_COLORS` | `reconciled` | `var(--chart-1)` | `designTokens.ts:23` |
| `RECONCILIATION_SLICE_COLORS` | `pending` | `var(--status-info-fg)` | `designTokens.ts:24` |
| `RECONCILIATION_SLICE_COLORS` | `action_needed` | `var(--status-warning-fg)` | `designTokens.ts:25` |
| `RECONCILIATION_SLICE_COLORS` | `overpaid` | `var(--status-danger-fg)` | `designTokens.ts:26` |
| `RECONCILIATION_SLICE_COLORS` | `other` | `var(--chart-4)` | `designTokens.ts:27` |
| `CASHFLOW_CHART_COLORS` | `revenue` | `var(--chart-1)` | `designTokens.ts:15` |
| `CASHFLOW_CHART_COLORS` | `reconciled` | `var(--chart-3)` | `designTokens.ts:16` |
| `CASHFLOW_CHART_COLORS` | `pending` | `var(--chart-4)` | `designTokens.ts:17` |
| `CASHFLOW_CHART_COLORS` | `grid` | `var(--surface-border-subtle)` | `designTokens.ts:18` |
| `CASHFLOW_CHART_COLORS` | `axis` | `var(--ink-muted)` | `designTokens.ts:19` |

## 5. Kênh bán hàng → màu

`ChannelBadge` nhận `channelCode`, chuyển sang chữ hoa rồi chọn icon vuông `size-[18px] shrink-0 rounded-[5px]` (`ui/channel-badge.tsx:3-80`).

| Kênh (mã) | Biểu tượng | Lớp nền / chữ | Token | Ghi chú | Nguồn |
|---|---|---|---|---|---|
| `SHOPEE` | `ShoppingBag` `size-3` `strokeWidth={2.2}` | `bg-channel-shopee text-white` | `--channel-shopee` | Khung `inline-flex size-[18px] rounded-[5px]` | `ui/channel-badge.tsx:5-13`, `index.css:49,136`, `DESIGN_SYSTEM.md:74` |
| `SFOOD` | `Truck` `size-3` `strokeWidth={2}` | `bg-channel-shopee text-white` | `--channel-shopee` | Dùng chung màu với `SHOPEE` | `ui/channel-badge.tsx:43-51`, `DESIGN_SYSTEM.md:74` |
| `TIKTOK` | SVG nội tuyến `viewBox="0 0 16 16"`, `fill-current` | `bg-channel-tiktok text-white` | `--channel-tiktok` | Không dùng icon `lucide-react` cho kênh này | `ui/channel-badge.tsx:14-24`, `index.css:50,137`, `DESIGN_SYSTEM.md:75` |
| `LAZADA` | `ShoppingBag` `size-3` `strokeWidth={2.2}` | `bg-channel-lazada text-white` | `--channel-lazada` | | `ui/channel-badge.tsx:25-33`, `index.css:51,138`, `DESIGN_SYSTEM.md:76` |
| `GRAB` | `Truck` `size-3` `strokeWidth={2}` | `bg-channel-grab text-white` | `--channel-grab` | | `ui/channel-badge.tsx:34-42`, `index.css:52,139`, `DESIGN_SYSTEM.md:77` |
| `WEB` | `Globe` `size-3` `strokeWidth={2}` | `bg-status-success-bg text-status-success-fg` | `--status-success-bg`, `--status-success-fg` | Không có token màu riêng cho `WEB` | `ui/channel-badge.tsx:52-60`, `DESIGN_SYSTEM.md:78` |
| `POS` | `Store` `size-3` `strokeWidth={2}` | `bg-status-success-bg text-status-success-fg` | `--status-success-bg`, `--status-success-fg` | Không có token màu riêng cho `POS` | `ui/channel-badge.tsx:61-69`, `DESIGN_SYSTEM.md:78` |
| Mã khác (`default`) | `LayoutGrid` `size-3` `strokeWidth={2}` | `bg-status-success-bg text-status-success-fg` | `--status-success-bg`, `--status-success-fg` | Nhánh dự phòng | `ui/channel-badge.tsx:70-78`, `DESIGN_SYSTEM.md:78` |
| `COD` | Không có nhánh trong `ChannelBadge` | Không có ánh xạ màu | Không có token | `COD` chỉ xuất hiện là nguồn bằng chứng, nhãn `Thu hộ COD`; `COD_NOT_REMITTED` là mã nguyên nhân gốc | `screens/OrderDetail.tsx:33`, `DESIGN_SYSTEM.md:155` |

- Màu kênh theo thứ hạng biểu đồ: `--chart-1` đến `--chart-5` cho kênh top 1 đến top 5 (`DESIGN_SYSTEM.md:67-72`, `designTokens.ts:6-12`).
- Ba màn hình không dùng `ChannelBadge`; mã kênh hiển thị bằng `Badge variant="outline"` với `bg-muted/50 font-mono text-xs font-semibold` (`screens/Orders.tsx:461-468`, `screens/Dashboard.tsx:189-195`, `screens/OrderDetail.tsx:165-167`).
- Bộ lọc kênh hiển thị mã kênh dạng chữ trong `SelectItem`, không kèm màu (`screens/Orders.tsx:284-290`).

## 6. Chữ và số

### Token font

| Vai trò | Giá trị | Khai báo | Nguồn |
|---|---|---|---|
| Sans / heading | `'Onest Variable', system-ui, sans-serif` | `--font-sans`; `--font-heading: var(--font-sans)`; `html { @apply font-sans }`; tải bằng `@import "@fontsource-variable/onest"` | `index.css:4,98-99,186-188`, `DESIGN_SYSTEM.md:85` |
| Monospace | `ui-monospace, SFMono-Regular, Consolas, monospace` | `--font-mono`; lớp `font-mono`; chỉ dùng cho mã định danh | `index.css:100`, `DESIGN_SYSTEM.md:86` |
| Chữ mặc định toàn trang | `bg-background text-foreground`; `min-height: 100vh` | `body` trong `@layer base` | `index.css:182-185` |

### Thang chữ

| Vai trò | Size / leading | Weight | Class khuyến nghị | Nguồn |
|---|---|---|---|---|
| Page Greeting / H1 | `22px` → `24px` / tight | `700` | `text-[22px] sm:text-[24px] font-bold tracking-tight text-ink` | `DESIGN_SYSTEM.md:90` |
| Section / Card Title | `15px`–`16px` / snug | `600` | `text-[15px] font-semibold text-ink` | `DESIGN_SYSTEM.md:91` |
| KPI Hero Figure | `24px`–`28px` / none | `700` | `text-2xl font-bold tracking-tight text-ink tabular-nums` | `DESIGN_SYSTEM.md:92` |
| Body / Table Cell | `13px`–`14px` | `400`–`500` | `text-[13px] text-ink` | `DESIGN_SYSTEM.md:93` |
| Table Header / Meta | `12px` | `500` | `text-xs font-medium text-ink-muted` | `DESIGN_SYSTEM.md:94` |
| Pill / Badge | `11px` | `600` | `text-[11px] font-semibold whitespace-nowrap` | `DESIGN_SYSTEM.md:95` |

Ghi nhận trong component: `CardTitle` dùng `font-heading text-base leading-snug font-medium`, bản `size="sm"` dùng `text-sm` (`ui/card.tsx:40`); `Badge` dùng `h-5 text-xs font-medium` (`ui/badge.tsx:7`); `StatusPill` dùng `text-[11px] font-semibold whitespace-nowrap` (`ui/status-pill.tsx:8`); `[data-slot='table-head']` đặt `font-size: 0.75rem; color: var(--muted-foreground)`, không phải `--ink-muted` (`index.css:245-248`, đối chiếu `DESIGN_SYSTEM.md:94`).

### Quy tắc số, tiền, ngày, mã

| Quy tắc | Cách làm trong nguồn | Nơi áp dụng | Nguồn |
|---|---|---|---|
| Tiền VND đầy đủ | Gọi `formatVnd(amount)` từ `@/domain/rootCauses`; format `vi-VN` kèm `₫`; số âm giữ dấu | `Orders`, `OrderDetail`, `ApprovalForm` import từ `@/domain/rootCauses` | `DESIGN_SYSTEM.md:98`, `screens/Orders.tsx:12`, `screens/OrderDetail.tsx:10`, `ui/ApprovalForm.tsx:9` |
| Bản `formatVnd` cục bộ | `Dashboard` tự định nghĩa `formatVnd` bằng `Intl.NumberFormat('vi-VN')` + `' ₫'` thay vì import từ `@/domain/rootCauses` | `screens/Dashboard.tsx` | `screens/Dashboard.tsx:60,71-73`, `DESIGN_SYSTEM.md:98` |
| `tabular-nums` | Gắn cho mọi cột số tiền, tỷ lệ, số đếm, tổng, KPI, chuỗi ngày chênh lệch | Cột tiền và tổng ở `Dashboard`, `Orders`, `OrderDetail`; số KPI hero | `DESIGN_SYSTEM.md:15,99`, `screens/Dashboard.tsx:277,288,299,307,315,327,337,345,364,372,471,485,536,551`, `screens/Orders.tsx:472,491`, `screens/OrderDetail.tsx:176,227,262,270,278,286,294,302,310,318,328,338` |
| Căn lề cột tiền | Header cột tiền `text-right`; ô tiền `text-right tabular-nums`; footer tổng `text-right font-semibold tabular-nums` | `Orders` (Khách phải trả, Sai lệch mở), `OrderDetail` (Số tiền (VND)), `Dashboard` (Giá trị sai lệch mở, Số tiền) | `screens/Orders.tsx:427-434,472-474,491-493`, `screens/OrderDetail.tsx:252-255,262-264,328-340`, `screens/Dashboard.tsx:460-461,471-473,522-524,536-538` |
| Số tiền hero ở chi tiết đơn | `text-3xl font-semibold tracking-tight whitespace-nowrap tabular-nums`; IN_TRANSIT hiển thị `customer_payable_vnd`, trường hợp khác hiển thị `Math.abs(open_exposure_vnd)` | `OrderDetail` | `screens/OrderDetail.tsx:176-180` |
| Số tiền âm / dấu | `formatVnd(order.open_exposure_vnd)` giữ dấu ở dòng tổng; hướng lệch mô tả bằng chữ: `< 0` "Shop đang giữ thừa tiền của khách", `> 0` "Shop chưa nhận được", `= 0` "Không lệch tiền" | `OrderDetail` | `screens/OrderDetail.tsx:181-189,338-340`, `DESIGN_SYSTEM.md:98` |
| Phần trăm | `Intl.NumberFormat('vi-VN', { style: 'percent', minimumFractionDigits: 1, maximumFractionDigits: 1 })`; thiếu số hiển thị `—` | Tỷ lệ khớp, tỷ lệ phí thực tế ở thẻ kênh | `screens/Dashboard.tsx:61-65,288-289,315-320` |
| Số ngày | `Intl.NumberFormat('vi-VN', { minimumFractionDigits: 1, maximumFractionDigits: 1 })` + ` ngày` | Đối soát trung bình | `screens/Dashboard.tsx:66-69,328-330` |
| Trục tiền biểu đồ | `formatVndAxis`: `>= 1.000.000` dùng `tr ₫`, `>= 1.000` dùng `k ₫`, còn lại `₫` | Trục Y biểu đồ tuổi nợ | `screens/Dashboard.tsx:75-83,420-423` |
| Ngày tháng | Không có formatter ngày trong nguồn; `order_time` hiển thị nguyên chuỗi, header cắt 10 ký tự đầu; `expected_payout_date` hiển thị nguyên chuỗi hoặc `Chưa xác định`; `submittedAt` hiển thị ISO với `font-mono text-xs` | `Orders`, `OrderDetail`, `ApprovalForm` | `screens/Orders.tsx:469-471`, `screens/OrderDetail.tsx:165-167,372-373`, `ui/ApprovalForm.tsx:239-240` |
| Mã đơn, mã định danh | `font-mono`; mã đơn trong bảng dùng `font-mono text-xs font-semibold underline`; `merchant_id`, `record_id`, `root_cause_code` dùng `font-mono text-xs`; `record_id` thêm `break-all` | `Orders`, `Dashboard`, `OrderDetail`, `ApprovalForm` | `DESIGN_SYSTEM.md:86`, `screens/Orders.tsx:451-454`, `screens/Dashboard.tsx:159-161`, `screens/OrderDetail.tsx:165-167,230,374-375`, `ui/ApprovalForm.tsx:239-240` |
| Nội dung bản nháp AI | `textarea` dùng `font-mono text-xs leading-relaxed` dù là nội dung văn bản, không phải mã định danh | `ui/AiAssist.tsx` | `ui/AiAssist.tsx:541-547`, `DESIGN_SYSTEM.md:86` |
| Số đếm đơn | `Intl.NumberFormat('vi-VN')` + hậu tố ` đơn` | Thẻ kênh | `screens/Dashboard.tsx:60,277-279` |
| Icon | Chỉ dùng `lucide-react`; pill nhỏ dùng `strokeWidth={2.2}`, icon thường `1.75`–`2` | Toàn bộ `ui/` và `screens/` | `DESIGN_SYSTEM.md:133`, `ui/status-pill.tsx:11,22,33`, `ui/channel-badge.tsx:11,31,40,58,67,76` |

## 7. Khoảng cách, bo góc, đổ bóng

### Bo góc

| Thành phần | Class / giá trị | Token / biến | Nguồn |
|---|---|---|---|
| Thang radius gốc | `--radius: 0.625rem`; `--radius-sm` đến `--radius-4xl` = `calc(var(--radius) * 0.6)` đến `* 2.6` | `--radius-sm`, `--radius-md`, `--radius-lg`, `--radius-xl`, `--radius-2xl`, `--radius-3xl`, `--radius-4xl` | `index.css:94,169-175` |
| Thang bo góc theo tài liệu | Control nhỏ / nút / item nav: `rounded-[10px]` hoặc `rounded-lg` (`8px`–`10px`); card chuẩn `.dosana-card`: `rounded-[16px]`; shell & sidebar: `rounded-[20px]`–`rounded-[24px]`; pill / avatar / nút icon tròn: `rounded-full` | — | `DESIGN_SYSTEM.md:109-113` |
| `Button` | Base `rounded-lg`; `size="default"`/`lg`/`icon`/`icon-lg` kế thừa base; `xs` và `icon-xs` dùng `rounded-[min(var(--radius-md),10px)]`; `sm` và `icon-sm` dùng `rounded-[min(var(--radius-md),12px)]` | `--radius-md` | `ui/button.tsx:7,25,26,29-32` |
| `Badge` | `rounded-4xl` | `--radius-4xl` | `ui/badge.tsx:7` |
| `StatusPill` | `rounded-full` | — | `ui/status-pill.tsx:8,19,30` |
| `ChannelBadge` | Khung `size-[18px]` `rounded-[5px]` | — | `ui/channel-badge.tsx:8,17,28,37,46,55,64,73` |
| `Card` | `rounded-xl`; ảnh đầu/cuối `rounded-t-xl`/`rounded-b-xl`; header `rounded-t-xl`; footer `rounded-b-xl` | `--radius-xl` | `ui/card.tsx:14,27,86` |
| `.surface` và `[data-slot='card']` | `border-radius: 12px` | — | `index.css:199-205` |
| `.dosana-card` | `border-radius: 16px` | — | `index.css:234-239` |
| `Alert` | `rounded-lg` | `--radius-lg` | `ui/alert.tsx:6` |
| `Input` | `rounded-lg` | `--radius-lg` | `ui/input.tsx:10` |
| `Tabs` | `TabsList` `rounded-lg`, bản `line` `rounded-none`; `TabsTrigger` `rounded-md` | `--radius-lg`, `--radius-md` | `ui/tabs.tsx:27,65` |
| `AiAssist` | `Card` ghi đè `rounded-[16px]`; khối giải thích/nháp `rounded-xl`; nhóm nút chọn `rounded-xl`; nút chọn `rounded-full`; `textarea` `rounded-xl` | — | `ui/AiAssist.tsx:219,313,343,415,433,467,541,546` |
| `ApprovalForm` | Ô ghi nhận trong phiên `rounded-lg` | `--radius-lg` | `ui/ApprovalForm.tsx:228` |

### Khoảng cách

| Vị trí | Giá trị | Nguồn |
|---|---|---|
| Khung ứng dụng | Container tràn hết bề ngang, không giới hạn tối đa; padding ngoài `p-2.5`; khoảng cách sidebar–panel `gap-2.5`; sidebar `lg:w-[188px]` | `DESIGN_SYSTEM.md:106-107` |
| `Card` | `--card-spacing: --spacing(4)`; `size="sm"` dùng `--spacing(3)`; padding dọc thân `py-(--card-spacing)`; padding ngang `px-(--card-spacing)`; footer `p-(--card-spacing)`; header action/description qua grid | `ui/card.tsx:14,27,75,86` |
| Bảng | `TableHead`: `h-10 px-2`; `TableCell`: `p-2`; CSS `[data-slot='table-cell']` thêm `padding-block: 0.75rem` | `ui/table.tsx:70,83`, `index.css:249-251`, `DESIGN_SYSTEM.md:130` |
| `Alert` | Khung `gap-0.5 rounded-lg border px-2.5 py-2 text-sm`; có action thì `pr-18`; `AlertAction` `absolute top-2 right-2`; biến thể màn hình thêm `px-3.5 py-2.5` hoặc `px-4 py-3` | `ui/alert.tsx:6,69`, `ui/AiAssist.tsx:250,269`, `ui/ApprovalForm.tsx:45` |
| `Button` | `default`: `h-8 gap-1.5 px-2.5`; `xs`: `h-6 gap-1 px-2`; `sm`: `h-7 gap-1 px-2.5`; `lg`: `h-9 gap-1.5 px-2.5`; `icon`: `size-8`; `icon-xs`: `size-6`; `icon-sm`: `size-7`; `icon-lg`: `size-9` | `ui/button.tsx:22-34` |
| `Badge` | `h-5 w-fit gap-1 px-2 py-0.5` | `ui/badge.tsx:7` |
| `StatusPill` | `gap-1 px-2 py-0.5`; icon `size-3` | `ui/status-pill.tsx:8` |
| `ChannelBadge` | Khung `size-[18px]`; icon `size-3` | `ui/channel-badge.tsx:8` |
| `Input` | `h-8 px-2.5 py-1`; khi dùng bộ lọc ghi đè `h-9` | `ui/input.tsx:10`, `screens/Orders.tsx:252` |
| Khoảng cách màn hình | `div` gốc `space-y-4`; lưới thẻ kênh `gap-3 sm:grid-cols-2 lg:grid-cols-3`; lưới bộ lọc `gap-3 lg:grid-cols-4`; chi tiết đơn `gap-4 lg:grid-cols-[minmax(0,1fr)_20rem]`; header đơn `p-5 sm:p-6`; cột phải `lg:sticky lg:top-4` | `screens/Dashboard.tsx:154,266`, `screens/Orders.tsx:190,241`, `screens/OrderDetail.tsx:109,163,193,355` |
| `Alert` mặc định | `px-2.5 py-2`; `AiBanner` ghi đè `px-3.5 py-2.5` | `ui/alert.tsx:6`, `ui/AiBanner.tsx:9` |

### Đổ bóng và viền

| Thành phần / class | Giá trị | Nguồn |
|---|---|---|
| `.surface`, `[data-slot='card']` | `box-shadow: none`; `border: 1px solid var(--border)`; `border-radius: 12px` | `index.css:199-205` |
| `.dosana-sidebar` | `box-shadow: 0 12px 32px -16px rgb(10 90 67 / 0.45)` | `index.css:206-214` |
| `.dosana-sidebar-glow` | `radial-gradient(ellipse 115% 85% at 18% 100%, rgb(74 222 168 / 0.36) 0%, rgb(31 154 114 / 0.16) 52%, transparent 78%)` | `index.css:215-222` |
| `.dosana-shell` | `box-shadow: 0 1px 3px rgb(0 0 0 / 0.04), 0 12px 32px -16px rgb(16 80 60 / 0.14)`; nền gradient `--surface-white` → `--surface-tint` → `--surface-mint` | `index.css:223-233` |
| `.dosana-card` | `box-shadow: 0 1px 2px rgb(0 0 0 / 0.04), 0 8px 24px -12px rgb(16 80 60 / 0.12)` | `index.css:234-239` |
| `.dosana-popover` | `box-shadow: 0 12px 32px -8px rgb(16 80 60 / 0.22)`; viền `1px solid var(--surface-border)` | `index.css:240-244` |
| `Card` | Base dùng `ring-1 ring-foreground/10`, không đặt shadow; quy tắc `[data-slot='card']` trong `index.css` đặt `border` và `box-shadow: none` | `ui/card.tsx:14`, `index.css:200-205` |
| `AiAssist` | `Card` tự chép chuỗi bóng dạng arbitrary `shadow-[0_1px_2px_rgb(0_0_0/0.04),0_8px_24px_-12px_rgb(16_80_60/0.12)]` trùng số với `.dosana-card`, không gắn class `.dosana-card` | `ui/AiAssist.tsx:219`, `index.css:236-238` |
| Nguyên tắc elevation | Ưu tiên phẳng + viền `border-surface-border`; chỉ dùng bóng xanh ngọc nhẹ cho `.dosana-card`, `.dosana-shell`, `.dosana-popover` | `DESIGN_SYSTEM.md:114` |
| Focus ring | `:focus-visible { outline: 2px solid var(--ring); outline-offset: 2px; }`; component dùng `focus-visible:border-ring` và `focus-visible:ring-3` / `ring-[3px]` với `ring-ring/50` | `index.css:189-192`, `ui/button.tsx:7`, `ui/badge.tsx:7`, `ui/tabs.tsx:65` |
| Giảm chuyển động | `@media (prefers-reduced-motion: reduce)` tắt toàn bộ `transition` và `animation` | `index.css:254-259`, `DESIGN_SYSTEM.md:21` |
| Ẩn thanh cuộn | `.no-scrollbar`: `scrollbar-width: none`; `-ms-overflow-style: none`; `::-webkit-scrollbar { display: none }` | `index.css:261-268` |

## 8. Theo trường dữ liệu

| Trường dữ liệu hiển thị | Thành phần | Token / lớp CSS | Quy tắc | Nguồn |
|---|---|---|---|---|
| Mã cửa hàng `merchant_id` | `<p>` đầu `CardHeader`; câu đếm trong bộ lọc | `font-mono text-xs text-muted-foreground`; `text-xs text-muted-foreground` | Mã định danh dùng mono | `screens/Dashboard.tsx:159-161`, `screens/Orders.tsx:373-377` |
| Tên cửa hàng `trade_name` | `<h2>` trong `CardHeader` | `text-xl font-semibold tracking-tight text-foreground` | Heading cấp 2 | `screens/Dashboard.tsx:162-164` |
| Loại hình `business_type` | `Badge variant="secondary"` | Hiện `bg-blue-100 text-blue-800` cho `company` và `bg-amber-100 text-amber-900` cho `household`; token nên dùng `bg-status-info-bg text-status-info-fg` / `bg-status-warning-bg text-status-warning-fg` | Nhãn metadata; màu cứng, xem mục 9 | `screens/Dashboard.tsx:42-45,166-176` |
| Danh sách kênh của cửa hàng `merchant.channels` | `Badge variant="outline"` trong `<ul>` | `bg-muted/50 font-mono text-xs font-semibold` | Mỗi mã kênh một badge; không dùng `ChannelBadge` | `screens/Dashboard.tsx:183-197` |
| Mã đơn `order_id` (cột Mã đơn) | `Button variant="link" size="sm"` trong `TableCell` | `h-auto p-0 font-mono text-xs font-semibold underline`; base `text-primary` | Link mở chi tiết; tránh lan sự kiện click hàng; `font-mono` | `screens/Orders.tsx:12,446-459`, `ui/button.tsx:7,20,26` |
| Mã đơn `order_id` (header chi tiết) | `<p>` cùng kênh và ngày | `font-mono text-xs text-muted-foreground`; ngày cắt `order_time.slice(0, 10)` | Dòng meta: mã đơn · kênh · ngày | `screens/OrderDetail.tsx:165-167` |
| Kênh `channel_code` (cột Kênh) | `Badge variant="outline"` | `bg-muted/50 font-mono text-xs font-semibold` | Hiển thị mã chữ; `ChannelBadge` có token `bg-channel-*` nhưng màn hình chưa dùng | `screens/Orders.tsx:461-468`, `ui/channel-badge.tsx:5-78` |
| Thời gian đặt `order_time` | `TableCell` | `whitespace-nowrap` | Hiển thị nguyên chuỗi, không formatter, không `tabular-nums` | `screens/Orders.tsx:469-471` |
| Khách phải trả `customer_payable_vnd` | `TableCell` | `text-right tabular-nums`; `formatVnd` | Cột tiền căn phải; tiền VND | `screens/Orders.tsx:427-429,472-474` |
| Khách hàng phải trả `customer_payable_vnd` (bảng hợp đồng) | `TableCell` trong `details.surface` | `text-right tabular-nums`; nhãn `whitespace-normal` | Cùng `formatVnd` | `screens/OrderDetail.tsx:274-281` |
| Nguyên nhân gốc `root_cause_code` (cột Nguyên nhân) | Ô hai dòng: tên `font-sans text-sm`, mã `font-mono text-xs`; `rootCauseName(code)` | Tên tiếng Việt dòng trên; mã gốc mono dòng dưới; ghi chú IN_TRANSIT `mt-0.5 text-xs text-muted-foreground` | Không hiển thị mã snake_case trần; IN_TRANSIT thêm `Không cần hành động — chờ hết hạn` | `screens/Orders.tsx:475-487`, `DESIGN_SYSTEM.md:155` |
| Nguyên nhân gốc (tiêu đề chi tiết) | `<h2>` + `<span className="sr-only">` | `mt-1 rounded-sm text-xl font-semibold sm:text-2xl`; nhận focus `tabIndex={-1}` | Heading là tên nguyên nhân; mã đơn ẩn bổ sung cho trình đọc màn hình | `screens/OrderDetail.tsx:168-175` |
| Ưu tiên `priority` | `TableCell` chữ | `PRIORITY_LABEL`: `P1`, `P2`, `P3`, `Không` | Không màu, không badge; tài liệu gắn `P1` danger, `P2` warning | `screens/Orders.tsx:46-51,488-490`, `DESIGN_SYSTEM.md:59,61` |
| Sai lệch mở `open_exposure_vnd` (bảng) | `TableCell` | `text-right tabular-nums`; `formatVnd` giữ dấu âm/dương | Cột tiền căn phải | `screens/Orders.tsx:432-434,491-493` |
| Sai lệch mở `open_exposure_vnd` (hero chi tiết) | `<p>` số lớn + `<p>` mô tả + dòng tổng | Số: `text-3xl font-semibold tracking-tight whitespace-nowrap tabular-nums`; mô tả: `text-sm text-muted-foreground`; dòng tổng: `text-right font-semibold tabular-nums` | IN_TRANSIT hiển thị `customer_payable_vnd`; còn lại hiển thị trị tuyệt đối; dấu mô tả bằng chữ; dòng tổng giữ dấu | `screens/OrderDetail.tsx:176-189,334-340` |
| Cấp duyệt `approval_level` | `TableCell` (cột Cấp duyệt); `<dd>` cột Cấp duyệt | `whitespace-nowrap` với `Cấp {n}`; `text-right font-semibold` | Không màu | `screens/Orders.tsx:435,494-496`, `screens/OrderDetail.tsx:364-365` |
| Trạng thái duyệt `approval_status` | `TableCell`; `SelectItem` bộ lọc | Chữ thường; `APPROVAL_STATUS_LABEL[status] ?? status`; bộ lọc `nhãn (mã)` | Không ánh xạ màu | `screens/Orders.tsx:53-59,363-365,497-500` |
| Trạng thái đối soát `overpaid` / `underpaid` / `in_transit` | `StatusPill` trong `ui/` | `inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[11px] font-semibold whitespace-nowrap` + cặp `bg-status-*-bg text-status-*-fg`; icon `size-3` `strokeWidth={2.2}` | Phân biệt bằng màu, icon và nhãn chữ; ba màn hình chưa import `StatusPill` | `ui/status-pill.tsx:4-40`, `DESIGN_SYSTEM.md:16-20,127` |
| Tổng sai lệch đang mở, tổng giá trị sai lệch mở | Khối tóm tắt `rounded-lg border border-primary/20 bg-primary/5 px-4 py-3` | Nhãn `text-xs font-semibold text-muted-foreground`; số `text-lg font-bold tabular-nums`; nhãn khối `flex flex-wrap ... gap-4` | Tổng hợp từ `channels`; số đếm và tiền | `screens/Dashboard.tsx:132-137,356-376` |
| Thẻ kênh: số đơn, tỷ lệ khớp, doanh thu gộp, khấu trừ & phí, tỷ lệ phí thực tế, đối soát trung bình, sai lệch đang mở, giá trị sai lệch mở | `Card size="sm" className="h-full bg-muted/40"`; `<dl>` | `<dt>` `text-muted-foreground`; `<dd>` `text-right font-semibold tabular-nums`; số đơn `text-xs font-semibold text-muted-foreground tabular-nums`; thanh tỷ lệ: rãnh `h-1 rounded-full bg-secondary`, phần đầy `h-full rounded-full bg-foreground`; dòng "Sai lệch đang mở" có `border-t border-dashed border-border pt-2` | Thiếu số hiển thị `—`; nhãn kênh `font-bold`; grid `gap-3 sm:grid-cols-2 lg:grid-cols-3` | `screens/Dashboard.tsx:266-353` |
| Tuổi nợ `ageing[].bucket` và `exposure_vnd` (bảng) | `Table` trong `Card` | `TableCell text-right tabular-nums`; footer `TableFooter` nền `bg-muted/50 font-medium`, tổng `font-semibold tabular-nums`; nhãn tổng `p-2 text-left font-semibold` | Nhãn `0–7 ngày`, `8–14 ngày`, `15–30 ngày`, `>30 ngày`; tổng từ `ageing` | `screens/Dashboard.tsx:47-52,138-140,456-490` |
| Tuổi nợ (biểu đồ cột) | `BarChart` + `ResponsiveContainer` trong `div.h-64` | `CartesianGrid stroke="var(--border)"`; tick `fontSize: 12, fill: 'var(--muted-foreground)'`; `Bar fill="#ff7a2f" radius={[3, 3, 0, 0]} maxBarSize={56} isAnimationActive={false}`; `Tooltip contentStyle` `borderRadius: '8px'`, `border: '1px solid var(--border)'`, `fontSize: '0.875rem'` | `fill="#ff7a2f"` là màu cứng, xem mục 9; trục Y dùng `formatVndAxis` | `screens/Dashboard.tsx:399-453` |
| Báo có phi doanh thu `kind`, `label`, `amount_vnd` | `Card className="border border-dashed border-border ring-0"`; `Table` | Cột tiền `text-right tabular-nums`; footer tổng `font-semibold tabular-nums`; diễn giải `whitespace-normal`; nhãn loại qua `NON_REVENUE_KIND_LABEL` | Tách khỏi doanh thu bán hàng; card viền nét đứt | `screens/Dashboard.tsx:54-58,497-559` |
| Bảng khoản mục hợp đồng: GMV, cơ sở tính phí, khách hàng phải trả, phí xử lý, hoa hồng, thuế khấu trừ, phí vận chuyển, tổng phí, thực nhận theo hợp đồng, giá trị sai lệch mở | `<details className="surface p-4">`; `<summary className="cursor-pointer font-semibold">`; `Table` | Ô tiền `text-right tabular-nums`; nhãn `whitespace-normal`; footer tổng `font-semibold tabular-nums`; nhãn tổng `p-2 text-left font-semibold` | Giá trị thiếu hiển thị `Chưa xác định`; `totalFeesVnd` cộng 4 loại phí | `screens/OrderDetail.tsx:101-106,240-345` |
| Ngày tiền về dự kiến `expected_payout_date` | `<dd>` cột nhãn `Dự kiến chi trả` | `text-right font-semibold`; giá trị `?? 'Chưa xác định'` | Hiển thị chuỗi nguyên, không `font-mono`, không `tabular-nums`, không formatter | `screens/OrderDetail.tsx:363,372-373` |
| Phụ trách `owner_team` | `<dd>` cột nhãn `Phụ trách` | `text-right font-semibold break-words`; `ownerTeamLabel(order.owner_team)` | Nhãn tiếng Việt từ `ownerTeamLabel` | `screens/OrderDetail.tsx:368-371` |
| Sửa sổ kế toán `changes_books` | `<dd>` cột nhãn `Sửa sổ kế toán` | `text-right font-semibold`; `Có` / `Không` | Giá trị boolean dạng chữ | `screens/OrderDetail.tsx:366-367` |
| Mã lỗi `root_cause_code` | `<dd>` cột nhãn `Mã lỗi` | `text-right font-mono text-xs break-all` | Mã định danh dùng mono | `screens/OrderDetail.tsx:374-375` |
| Bằng chứng `evidence`: `source`, `record_id`, `summary`, `amount_vnd`, `mismatch` | `Card` "Đường đi của tiền"; `<ol>` các `<li>` nối bằng đường dọc; khung `rounded-lg border p-3` | Đường `before:bg-border`; chấm `size-2.5 rounded-full`: lệch `bg-destructive`, không lệch `bg-[#b8b3a9]`; khung lệch `border-destructive/50 bg-[#fdf3f2]`, không lệch `border-border`; badge lệch `bg-destructive text-white` + `TriangleAlert`; số tiền `font-semibold tabular-nums`; `record_id` `font-mono text-xs break-all text-muted-foreground`; tóm tắt `mt-1 text-sm`; tên nguồn `font-semibold` + `EVIDENCE_SOURCE_LABEL` | Nguồn bằng chứng: `OMS`, `Payment`, `Refund`, `COD`, `Settlement`, `BankStatement`, `GL`, `Ticket`; nhãn lệch là chữ kèm icon; nền `#fdf3f2` và chấm `#b8b3a9` là màu cứng | `screens/OrderDetail.tsx:29-38,195-238` |
| Nhãn AI `AiBanner` | `Alert role="note"` | `border-primary/20 bg-primary/5 px-3.5 py-2.5`; `Info` `size-4 text-muted-foreground` `strokeWidth={1.5}`; chữ `text-sm font-semibold text-foreground` | Nền dùng `--primary` (#171717); nhãn cố định `AI chỉ đề xuất — không tự thực thi` | `ui/AiBanner.tsx:4-18`, `DESIGN_SYSTEM.md:143` |
| Khối AI giải thích & soạn nháp: tiêu đề, mô tả, nút giải thích, kết quả giải thích | `Card`; `CardTitle`; `Badge`; `Button`; `<ul>` bullet | Tiêu đề `text-[#12231d]`; icon `Sparkles` khung `size-7 rounded-lg bg-[#e3f6ee] text-[#0e7a5a]`; Badge `border-[#cbe4d8] bg-[#f2fbf7] text-[#0a5a43]`; mô tả `text-xs text-[#6b7a74]`; nút chính `h-9 rounded-full bg-[#0e7a5a] px-4 text-sm font-semibold text-white hover:bg-[#0a5a43]`; kết quả khung `rounded-xl border border-[#d8ece3] bg-[#f7fcfa] p-4`, chữ `text-sm leading-relaxed text-[#12231d]`, bullet `size-1.5 rounded-full bg-[#0e7a5a]` | Toàn bộ là mã hex cứng, xem mục 9; `Card` ghi đè `rounded-[16px]` và chuỗi bóng | `ui/AiAssist.tsx:219-245,281-307,342-380` |
| Nhóm nút chọn loại bản nháp `draftOptions` | `<div role="group">`; các `<button type="button">` | Nhóm `flex flex-wrap gap-1.5 rounded-xl bg-[#f1f5f3] p-1.5`; nút `rounded-full px-3 py-1.5 text-xs font-semibold transition-colors`; chọn `bg-[#0e7a5a] text-white shadow-xs`; không chọn `bg-white text-[#12231d] hover:bg-[#e3f6ee] hover:text-[#0a5a43]`; vô hiệu `cursor-not-allowed bg-transparent text-[#6b7a74] opacity-60` | Khiếm khuyết/thiếu đồng ý thì `disabled`; dùng `aria-pressed`; có `aria-describedby` trỏ lý do khóa | `ui/AiAssist.tsx:412-445` |
| Lý do nút nháp bị khóa | `<div id={disabledReasonsId}>` | `space-y-1 rounded-lg bg-[#f6f8f7] px-3 py-2 text-xs text-[#52635c]`; tên nút `font-semibold text-[#12231d]` | Mỗi lý do một `<p>` | `ui/AiAssist.tsx:447-461` |
| Bản nháp AI (vùng chỉ đọc) | `<textarea readOnly rows={10}>`; nhãn `<label>`; nút `Sao chép` / `Đã sao chép` | Nhãn `text-xs font-semibold text-[#12231d]`; nút `rounded-full border-[#bfe3d4] bg-[#f4fbf8] text-[#0a5a43] hover:bg-[#e5f5ee]`; textarea `w-full resize-y rounded-xl border border-[#d6e4dd] bg-[#f9fcfa] p-3 font-mono text-xs leading-relaxed text-[#12231d] focus-visible:border-[#0e7a5a] focus-visible:ring-3 focus-visible:ring-[#0e7a5a]/25 focus-visible:outline-none` | Nội dung không tự gửi; sao chép chỉ đổi nhãn nút trong 2,5 giây; dùng mono cho văn bản nháp | `ui/AiAssist.tsx:502-551`, `ui/AiAssist.tsx:195-215` |
| Trạng thái bản nháp và lỗi AI | `<p role="status">`; `Alert variant="destructive"`; `<p role="alert">` | Đang tải `border-[#dceae3] bg-[#f7fcfa] text-[#455650]`, spinner `text-[#0e7a5a]`; lỗi `border-destructive/40 bg-destructive/5`; `copyError` `text-xs font-medium text-destructive` | Giữ nguyên số liệu đối soát trên trang; nút `Thử lại` | `ui/AiAssist.tsx:309-339,463-499,532-539` |
| Nút duyệt và phản hồi phê duyệt | `ApprovalForm`: `Alert`, `Label`, `Input`, `Button type="submit"` | `Label` `text-xs font-semibold text-muted-foreground`; `Input` `h-10 bg-card`, ô người duyệt 2 thêm `aria-invalid:bg-destructive/5`; nút submit mặc định `Button` (`bg-primary text-primary-foreground hover:bg-primary/80`, `disabled:opacity-50`); cảnh báo thành công hiện `border-emerald-300 bg-emerald-50 text-emerald-900`; cảnh báo Maker–Checker hiện `border-amber-300 bg-amber-50 text-amber-900` | Dấu `*` có `aria-hidden="true"`; lỗi trùng `role="alert"`; gợi ý thiếu `text-xs text-muted-foreground`; alert không cần hành động dùng icon `CircleCheck`; Maker–Checker dùng `Users` | `ui/ApprovalForm.tsx:43-52,94-108,129-214`, `ui/button.tsx:7,11` |
| Danh sách phê duyệt đã ghi nhận trong phiên | `Alert role="status" aria-live="polite"`; `<ul>` các `<li>`; `<h4>` | `<li>` `flex flex-wrap items-baseline justify-between gap-2 rounded-lg border border-border bg-muted/40 px-3.5 py-2.5 text-sm`; thời gian `font-mono text-xs text-muted-foreground`; tiêu đề nhóm `text-xs font-semibold text-muted-foreground`; khối `space-y-2.5 border-t border-border pt-4` | `submittedAt` hiển thị chuỗi ISO nguyên; số bản ghi trong ngoặc | `ui/ApprovalForm.tsx:203-246` |
| Ô tìm kiếm và bộ lọc (mã đơn, kênh, nguyên nhân, trạng thái duyệt) | `Input type="search"`; `Select`; `Label` | `Label` `text-xs font-semibold text-muted-foreground`; `Input` và `SelectTrigger` `h-9 bg-card`; `Input` base `rounded-lg border border-input`, placeholder `text-muted-foreground`, focus `focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50`; `SelectContent` `max-h-72` | Placeholder `Ví dụ: ORD-00047`; dòng đếm `text-xs text-muted-foreground`; nút `Xóa bộ lọc` outline `sm` kèm icon `X` | `screens/Orders.tsx:238-397`, `ui/input.tsx:10`, `DESIGN_SYSTEM.md:131` |
| Trạng thái tải, rỗng, không tìm thấy | `Card role="status"`; `Card role="status" aria-live="polite"`; `<p className="text-sm text-muted-foreground">` | `CardContent` `text-sm text-muted-foreground` | Tải có `aria-live="polite"`; thông điệp rỗng theo ngữ cảnh; không hiển thị bảng trống trơn | `screens/Dashboard.tsx:204-220,260-264,393-397,512-516`, `screens/Orders.tsx:193-209,412-420`, `screens/OrderDetail.tsx:118-134,202-204`, `DESIGN_SYSTEM.md:140-142` |

## 9. Điểm lệch so với hệ thống token

Bảng ghi 15 chỗ dùng màu cứng (mã hex, lớp màu Tailwind thô) thay vì token. Cột "Token nên dùng" ghi token gần nhất trong `index.css`; trường hợp giá trị không trùng khít được ghi rõ.

| # | Vị trí | Màu cứng đang dùng | Token nên dùng | Ghi chú | Nguồn |
|---|---|---|---|---|---|
| 1 | `CardTitle` AI | `text-[#12231d]` | `text-ink` | `#12231d` trùng `--ink` (`--ink-950`) | `ui/AiAssist.tsx:222`, `index.css:24,59` |
| 2 | Khung icon `Sparkles` tiêu đề AI | `bg-[#e3f6ee] text-[#0e7a5a]` | `bg-status-success-bg text-status-success-fg` | `#0e7a5a` trùng cả `--brand`; cặp nền/chữ trùng cặp success | `ui/AiAssist.tsx:224`, `index.css:38-47` |
| 3 | `Badge` "Mô phỏng AI" | `border-[#cbe4d8] bg-[#f2fbf7] text-[#0a5a43]` | `border-surface-border-hover bg-surface-tint text-brand-dark` | `#0a5a43` trùng `--brand-dark`; `#f2fbf7` không có token trùng, gần nhất `--surface-tint` | `ui/AiAssist.tsx:235`, `index.css:30,35,65` |
| 4 | `CardDescription` AI | `text-[#6b7a74]` | `text-ink-muted` | `#6b7a74` không có token trùng, gần nhất `--ink-muted` `#5c6d67` | `ui/AiAssist.tsx:240`, `index.css:27,61` |
| 5 | `Alert` khóa AI | `border-amber-300 bg-amber-50 text-amber-950`; icon `text-amber-800` | `border-status-warning-fg bg-status-warning-bg text-status-warning-fg` | Cặp amber thô; dùng token warning | `ui/AiAssist.tsx:250,252`, `index.css:42-43` |
| 6 | `Button` mở Hồ sơ & chứng từ | `border-amber-400 bg-white text-amber-950 hover:bg-amber-100` | `border-status-warning-fg bg-card text-status-warning-fg hover:bg-status-warning-bg` | Nút phụ trong cảnh báo khóa AI | `ui/AiAssist.tsx:269`, `index.css:42-43,71` |
| 7 | `Button` "Giải thích đơn này" | `bg-[#0e7a5a] text-white hover:bg-[#0a5a43]` | `bg-brand text-white hover:bg-brand-dark` | `#0e7a5a` trùng `--brand`; `#0a5a43` trùng `--brand-dark` | `ui/AiAssist.tsx:285`, `index.css:16,14,64-65` |
| 8 | `<p>` đang tải giải thích | `border-[#dceae3] bg-[#f7fcfa] text-[#455650]` | `border-surface-border bg-surface-tint text-ink-secondary` | `#f7fcfa` trùng `--surface-tint`; `#455650` trùng `--ink-secondary`; `#dceae3` gần nhất `--surface-border` | `ui/AiAssist.tsx:313`, `index.css:25,30,34` |
| 9 | Nhóm nút chọn loại bản nháp | `bg-[#0e7a5a]`, `text-[#12231d]`, `hover:bg-[#e3f6ee]`, `hover:text-[#0a5a43]`, `text-[#6b7a74]` | `bg-brand`, `text-ink`, `hover:bg-status-success-bg`, `hover:text-brand-dark`, `text-ink-muted` | Ba nhánh trạng thái: chọn, không chọn, vô hiệu | `ui/AiAssist.tsx:433-438`, `index.css:16,24,46,65` |
| 10 | `textarea` bản nháp | `border-[#d6e4dd] bg-[#f9fcfa] text-[#12231d] focus-visible:border-[#0e7a5a] focus-visible:ring-[#0e7a5a]/25` | `border-surface-border bg-surface-tint text-ink focus-visible:border-brand focus-visible:ring-brand/25` | `#d6e4dd`, `#f9fcfa` không có token trùng; dùng token gần nhất | `ui/AiAssist.tsx:546`, `index.css:30,34,24,16` |
| 11 | `Alert` không cần hành động (và alert đã ghi nhận) | `border-emerald-300 bg-emerald-50 text-emerald-900`; icon `text-emerald-700` | `border-status-success-fg bg-status-success-bg text-status-success-fg` | Dùng cùng cặp token success cho cả hai alert | `ui/ApprovalForm.tsx:45,47,207,209`, `index.css:46-47` |
| 12 | `Alert` yêu cầu Maker–Checker | `border-amber-300 bg-amber-50 text-amber-900`; icon `text-amber-700` | `border-status-warning-fg bg-status-warning-bg text-status-warning-fg` | Cặp amber thô; dùng token warning | `ui/ApprovalForm.tsx:97,99`, `index.css:42-43` |
| 13 | `Badge` loại hình doanh nghiệp / hộ kinh doanh | `bg-blue-100 text-blue-800`; `bg-amber-100 text-amber-900` | `bg-status-info-bg text-status-info-fg`; `bg-status-warning-bg text-status-warning-fg` | Không có token riêng cho loại hình; dùng cặp info và warning | `screens/Dashboard.tsx:170-171`, `index.css:44-45,42-43` |
| 14 | Cột biểu đồ tuổi nợ | `fill="#ff7a2f"` | `CHART_COLORS[0]` (tức `var(--chart-1)`) | Bảng màu biểu đồ không có màu cam; dùng `CHART_COLORS` thay vì hex rời | `screens/Dashboard.tsx:447`, `designTokens.ts:6-12`, `DESIGN_SYSTEM.md:152` |
| 15 | Khung bằng chứng lệch | `bg-[#fdf3f2]` | `bg-status-danger-bg` | `#fdf3f2` gần nhất `--status-danger-bg` `#feeceb`; token theo tài liệu cho thu thừa/lệch | `screens/OrderDetail.tsx:215`, `index.css:38`, `DESIGN_SYSTEM.md:59` |

Ghi chú thêm về lệch vai trò token, không phải màu cứng:

- `AiBanner` dùng `border-primary/20 bg-primary/5` với `--primary` là `#171717`, không dùng `--brand` (`ui/AiBanner.tsx:9`, `index.css:75`).
- `Alert` destructive gốc dùng `text-destructive` (`#b42318`), không dùng `--status-danger-fg` (`#b91c1c`) (`ui/alert.tsx:12`, `index.css:39,83`).
- Nhánh `Lệch` ở bằng chứng dùng `bg-destructive` và `text-white`, không dùng cặp `status-danger` (`screens/OrderDetail.tsx:220`, `ui/status-pill.tsx:8`).
- `[data-slot='table-head']` dùng `--muted-foreground` (`#66625c`) thay vì `--ink-muted` (`#5c6d67`) như thang chữ khuyến nghị (`index.css:245-248`, `DESIGN_SYSTEM.md:94`).
