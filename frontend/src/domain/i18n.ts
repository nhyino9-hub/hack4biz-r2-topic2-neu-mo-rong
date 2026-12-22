import type { Locale } from './types.ts'

export const MESSAGES = {
  vi: {
    // App Shell & Navigation
    'nav.overview': 'Tổng quan',
    'nav.orders': 'Đối soát giao dịch',
    'nav.cashflow': 'Dòng tiền',
    'nav.reports': 'Báo cáo & phân tích',
    'nav.tasks': 'Yêu cầu xử lý',
    'nav.documents': 'Hồ sơ & đồng ý',
    'nav.channels': 'Nạp dữ liệu',
    'nav.audit': 'Nhật ký kiểm toán',
    'shell.vpbankTagline': 'Một sản phẩm trong hệ sinh thái VPBank',
    'shell.greetingMerchant': 'Chào bạn, {name} 👋',
    'shell.greetingDefault': 'Chào bạn 👋',
    'shell.subtitleMerchant': 'Dưới đây là bức tranh dòng tiền và đối soát của cửa hàng.',
    'shell.subtitleRm': 'Góc nhìn tổng hợp dành cho Chuyên viên QHKH VPBank (chỉ số tổng hợp, không chi tiết đơn).',
    'shell.cutoffDate': 'Số liệu đến 02/12/2026',
    'shell.cutoffDateDynamic': 'Số liệu đến {date}',
    'shell.replayTour': 'Hướng dẫn',
    'shell.replayTourAria': 'Xem lại hướng dẫn sử dụng 4 bước',
    'shell.switchRole': 'Đổi vai trò',
    'shell.signOut': 'Đăng xuất',
    'shell.loadingMerchants': 'Đang tải danh sách cửa hàng...',
    'shell.emptyMerchants': 'Không có cửa hàng nào trong danh sách.',
    'shell.retry': 'Thử lại',
    'shell.hide': 'Ẩn',
    'shell.notifications': 'Thông báo',
    'shell.priorityAlerts': 'Giao dịch ưu tiên xử lý',
    'shell.noAlerts': 'Không có giao dịch cần chú ý.',
    'shell.viewAllOrders': 'Xem tất cả giao dịch',
    'shell.askAiTitle': 'Hỏi AI',
    'shell.askAiSubtitle': 'VPBank DOSANA',
    'shell.askAiAria': 'Mở Trợ lý Hỏi AI VPBank DOSANA',
    'shell.rmOrderBlocked': 'Vai trò VPBank RM chỉ được xem số liệu tổng hợp (SC-7), không mở chi tiết từng đơn.',
    'role.merchant_owner': 'Chủ cửa hàng',
    'role.sme_owner': 'Doanh nghiệp SME',
    'role.accountant': 'Kế toán',
    'role.rm_vpbank': 'VPBank RM',

    // Login Gate
    'login.badge': 'Nền tảng Đối soát Doanh thu & Dòng tiền',
    'login.ecosystemBadge': 'Hệ sinh thái VPBank',
    'login.backToLanding': 'Về trang giới thiệu',
    'login.languageAriaLabel': 'Chọn ngôn ngữ',
    'login.title': 'Đăng nhập DOSANA',
    'login.subtitle': 'Chọn vai trò làm việc để vào xem dòng tiền và đối soát mẫu trên DOSANA.',
    'login.chooseRole': 'Chọn vai trò làm việc',
    'login.profile.merchant_owner.badge': 'HKD · MCH-018',
    'login.profile.merchant_owner.title': 'Chủ hộ kinh doanh (HKD)',
    'login.profile.merchant_owner.desc': 'Theo dõi dòng tiền, phát hiện đơn lệch và duyệt nhanh cho cửa hàng bán lẻ (MCH-018).',
    'login.profile.sme_owner.badge': 'SME · MCH-011',
    'login.profile.sme_owner.title': 'Giám đốc Doanh nghiệp SME',
    'login.profile.sme_owner.desc': 'Quản trị đa kênh, duyệt 2 cấp cho khoản lệch trên 1 triệu ₫ và xem gợi ý kênh VPBank (MCH-011).',
    'login.profile.accountant.badge': 'Kế toán',
    'login.profile.accountant.title': 'Kế toán viên / Kế toán trưởng',
    'login.profile.accountant.desc': 'Kiểm tra hạch toán, bút toán điều chỉnh, kiểm tra tệp CSV và xem nhật ký kiểm toán.',
    'login.profile.rm_vpbank.badge': 'Chỉ xem tổng hợp',
    'login.profile.rm_vpbank.title': 'Chuyên viên VPBank (RM)',
    'login.profile.rm_vpbank.desc': 'Chỉ xem tóm tắt dòng tiền tổng hợp khi cửa hàng cho phép chia sẻ — không xem chi tiết từng đơn.',
    'login.demoBtn': 'Vào Demo ngay (1 chạm)',
    'login.demoBusy': 'Đang mở phiên làm việc...',
    'login.modeLive': 'Dữ liệu từ máy chủ',
    'login.modeOffline': 'Chế độ dùng thử ngoại tuyến',
    'login.googleDivider': 'Hoặc đăng nhập bằng tài khoản Google',
    'login.googleRoleHint': 'Tài khoản Google sẽ đăng nhập theo đúng vai trò bạn đang chọn ở trên.',
    'login.googleLoadingSdk': 'Đang tải nút Đăng nhập Google...',
    'login.googleNotConfigured': 'Đăng nhập Google hiện không khả dụng.',
    'login.googleManualToggle': 'Nhập mã xác thực Google thủ công (dành cho kiểm thử)',
    'login.googlePlaceholder': 'Dán mã xác thực Google (ID token)...',
    'login.googleBtn': 'Đăng nhập Google',
    'login.advisoryNote': 'DOSANA chỉ đưa ra đề xuất & bản nháp tham khảo — không tự động hoàn tiền, ghi sổ hay đòi tiền.',
    'login.errMissingToken': 'Vui lòng nhập mã xác thực Google hợp lệ.',
    'login.errDemoFailed': 'Không thể bắt đầu phiên dùng thử.',
    'login.errGoogleFailed': 'Đăng nhập Google không thành công.',
    'login.errNetwork': 'Không kết nối được máy chủ. Kiểm tra mạng rồi thử lại.',
    'login.errTimeout': 'Máy chủ phản hồi quá lâu. Vui lòng thử lại.',
    'login.errServer': 'Máy chủ đang gặp sự cố. Vui lòng thử lại sau.',
    'login.serverWaking': 'Máy chủ đang khởi động, có thể mất khoảng 1 phút.',

    // Onboarding Tour (4 steps)
    'tour.stepLabel': 'Bước {step} / {total}',
    'tour.skip': 'Bỏ qua',
    'tour.back': 'Quay lại',
    'tour.next': 'Tiếp theo',
    'tour.finish': 'Bắt đầu dùng DOSANA',
    'tour.step1.title': '1. Tổng quan doanh thu & dòng tiền đa kênh',
    'tour.step1.body': 'Theo dõi tiền đã khớp, tiền đang về trong hạn SLA (không nhầm với thất thoát) và sai lệch mở theo từng kênh Shopee, TikTok, Grab, Web, POS.',
    'tour.step2.title': '2. Phân loại 20 nguyên nhân gốc & duyệt 2 cấp',
    'tour.step2.body': 'Tự động ưu tiên hoàn tiền thu thừa (P1) và khóa yêu cầu 2 người duyệt cho sai lệch > 1.000.000 ₫ hoặc có bút toán kế toán.',
    'tour.step3.title': '3. Cổng đồng ý tách biệt mục đích & kiểm toán',
    'tour.step3.body': 'Ba quyền tách bạch: Xử lý dữ liệu CSV, AI giải thích và Chia sẻ VPBank. Mọi thay đổi đều lưu xuống Backend và ghi Audit Log.',
    'tour.step4.title': '4. Trợ lý Hỏi AI hiểu ngữ cảnh & song ngữ VI/EN',
    'tour.step4.body': 'Hỏi số liệu xuyên màn hình, chạy điều tra System 2 Multi-Agent và chuyển ngôn ngữ VI / EN ngay trên thanh tiêu đề.',

    // Consent Gate Modal
    'consentModal.badge': 'Cổng đồng ý bảo vệ dữ liệu',
    'consentModal.purpose.data_processing.title': 'Cấp quyền xử lý dữ liệu CSV đối soát',
    'consentModal.purpose.data_processing.desc': 'Cho phép DOSANA đọc và kiểm tra cấu trúc tệp CSV (đơn hàng, sao kê, đối soát sàn, COD) cho cửa hàng {merchant}.',
    'consentModal.purpose.data_processing.scope': 'Dữ liệu chỉ phục vụ kiểm tra & đối soát nội bộ; không tự động chia sẻ cho AI hay VPBank.',
    'consentModal.purpose.ai_explanation.title': 'Cấp quyền AI đọc số liệu đã đối soát để giải thích',
    'consentModal.purpose.ai_explanation.desc': 'Cho phép Trợ lý AI đọc số liệu đã ẩn danh PII của cửa hàng {merchant} để giải thích nguyên nhân lệch và soạn bản nháp tham khảo.',
    'consentModal.purpose.ai_explanation.scope': 'AI không nhận SĐT/tên khách hàng và không bao giờ tự động hoàn tiền, khiếu nại hay ghi sổ.',
    'consentModal.purpose.vpbank_sharing.title': 'Cấp quyền chia sẻ tóm tắt dòng tiền với VPBank',
    'consentModal.purpose.vpbank_sharing.desc': 'Cho phép Chuyên viên QHKH VPBank xem chỉ số sức khỏe dòng tiền tổng hợp (SC-7) của cửa hàng {merchant}.',
    'consentModal.purpose.vpbank_sharing.scope': 'Không chia sẻ danh sách đơn hàng chi tiết hay thông tin cá nhân người mua; có thể thu hồi bất kỳ lúc nào.',
    'consentModal.revokedTitle': 'Bản ghi đồng ý đã bị thu hồi ở mức hệ thống (REVOKED)',
    'consentModal.revokedDesc': 'Không thể tự bật lại trên giao diện. Vui lòng liên hệ quản trị viên để ký lại hồ sơ đồng ý.',
    'consentModal.rmCannotGrant': 'Vai trò VPBank RM không thể tự bật đồng ý thay cửa hàng. Chủ cửa hàng cần bật cả AI và Chia sẻ VPBank tại mục Hồ sơ & chứng từ.',
    'consentModal.confirmBtn': 'Đồng ý & lưu vào hệ thống',
    'consentModal.savingBtn': 'Đang lưu đồng ý...',
    'consentModal.cancelBtn': 'Để sau',
    'consentModal.auditNotice': 'Thao tác đồng ý sẽ được ghi vào bảng merchant_consents và nhật ký kiểm toán (audit_logs).',
    'consentModal.errSaveFailed': 'Không thể lưu trạng thái đồng ý vào hệ thống.',

    // Assistant Panel
    'ai.title': 'Hỏi AI DOSANA',
    'ai.contextPrefix': 'Ngữ cảnh:',
    'ai.newChat': 'Chat mới',
    'ai.historyTitle': 'Hội thoại gần đây',
    'ai.historyEmpty': 'Chưa có hội thoại nào được lưu cho cửa hàng này.',
    'ai.historyDeleteAria': 'Xóa hội thoại {title}',
    'ai.suggestedFollowups': 'Gợi ý hỏi tiếp:',
    'ai.aiCapabilitiesLabel': 'Gợi ý chức năng AI:',
    'ai.systemFeaturesLabel': 'Chức năng hệ thống:',
    'ai.outOfScopeBadge': 'Ngoài phạm vi hỗ trợ',
    'ai.closeAria': 'Đóng bảng Hỏi AI',
    'ai.autoNav': 'Tự điều hướng / lọc trang khi AI gợi ý',
    'ai.syncingConsent': 'Đang đồng bộ trạng thái đồng ý AI cho {merchant}...',
    'ai.consentLoadError': 'Không thể xác minh trạng thái đồng ý AI từ máy chủ — tạm khóa gửi câu hỏi để đảm bảo an toàn.',
    'ai.consentLockedMerchant': 'Cần cấp quyền AI (ai_explanation) để trò chuyện.',
    'ai.consentLockedRm': 'RM cần cửa hàng bật đồng ý kép (ai_explanation & vpbank_sharing) để truy vấn.',
    'ai.grantNowBtn': 'Cấp quyền ngay',
    'ai.openConsentBtn': 'Mở Đồng ý',
    'ai.welcomeIntro': 'Mình đang theo dõi trang {screen} của {merchant}. Bạn có thể hỏi số liệu xuyên màn hình, yêu cầu System 2 kiểm tra lại, hoặc nhờ mở đơn & điền sẵn bản nháp.',
    'ai.inputPlaceholder': 'Hỏi về đơn lệch, hồ sơ kỳ này, hoặc biểu phí VPBank...',
    'ai.inputLockedPlaceholder': 'Cần bật đồng ý trước khi gửi câu hỏi...',
    'ai.sendAria': 'Gửi câu hỏi tới Trợ lý AI',
    'ai.evidenceLabel': 'Chứng từ:',
    'ai.missingEvidence': 'Thiếu chứng từ:',
    'ai.draftPreviewTitle': 'Bản nháp chuẩn bị sẵn (chờ bạn duyệt)',
    'ai.copy': 'Chép',
    'ai.copied': 'Đã chép',
    'ai.thinking': 'Trợ lý AI đang đối chiếu dữ liệu...',
    'ai.status.answered': 'Đã xác minh',
    'ai.status.needs_review': 'Cần xem xét',
    'ai.status.needs_clarification': 'Cần làm rõ',
    'ai.status.investigating': 'Đang điều tra',
    'ai.status.denied': 'Bị chặn quyền',
    'ai.model.deterministic': 'Trả lời theo luật, không dùng AI',
    'ai.model.faq': 'Câu trả lời có sẵn',
    'ai.model.guardrail': 'Bộ lọc an toàn',
    'ai.model.mock': 'Dữ liệu mẫu',
    'ai.model.ai': 'AI · {model}',
    'ai.quick.explainOrder': 'Giải thích {orderId}',
    'ai.quick.explainOrderPrompt': 'Vì sao đơn {orderId} bị lệch tiền?',
    'ai.quick.reinvestigate': 'Kiểm tra lại (System 2)',
    'ai.quick.reinvestigatePrompt': 'Kiểm tra lại giúp anh đơn {orderId} xem chứng từ và phí có khớp không?',
    'ai.quick.prefillDraft': 'Điền sẵn nháp xử lý',
    'ai.quick.prefillDraftPrompt': 'Điền sẵn bản nháp xử lý cho đơn {orderId}',
    'ai.quick.anomalies': 'Giao dịch bất thường',
    'ai.quick.anomaliesPrompt': 'Có bao nhiêu giao dịch bất thường?',
    'ai.quick.highRisk': 'Đơn rủi ro cao (P1)',
    'ai.quick.highRiskPrompt': 'Lọc các đơn rủi ro cao P1 giúp anh',
    'ai.quick.novCases': 'Hồ sơ tháng 11',
    'ai.quick.novCasesPrompt': 'Từ 01/11 đến 30/11/2026 có bao nhiêu hồ sơ mới và đã giải quyết?',
    'ai.quick.vpbank': 'Tư vấn kênh VPBank',
    'ai.quick.vpbankPrompt': 'Đề xuất kênh thu và biểu phí VPBank 01/08/2026 cho cửa hàng này',
    'ai.quick.rmPortfolio': 'Tổng hợp danh mục RM',
    'ai.quick.rmPortfolioPrompt': 'Tóm tắt chỉ số dòng tiền tổng hợp của các cửa hàng được phân công',

    // ImportData & AuditConsent additions
    'import.consentBanner': 'Cần bật đồng ý "Xử lý dữ liệu CSV" (data_processing) trước khi chọn hoặc kéo thả tệp.',
    'import.consentGrantBtn': 'Cấp quyền xử lý CSV',
    'import.consentGrantedBadge': 'Đã cấp quyền xử lý dữ liệu CSV',
    'consent.persistedLiveBadge': 'Lưu trực tiếp vào Backend & Audit Log',
    'consent.persistedMockBadge': 'Chế độ Demo ngoại tuyến (lưu cục bộ)',

    // Package 3: Daily Summary & Alerts
    'dailySummary.title': 'Tóm tắt đối soát chủ động',
    'dailySummary.badgeSimulated': 'Có dữ liệu MCP giả lập',
    'dailySummary.refresh': 'Làm mới',
    'dailySummary.p1Overpaid': 'Ưu tiên P1 — Thu thừa của khách',
    'dailySummary.overdue': 'Quá hạn & Sai lệch mở',
    'dailySummary.inTransit': 'Đang về trong hạn SLA',
    'dailySummary.inTransitSub': 'Tách riêng khỏi thất thoát',
    'dailySummary.matchRate': 'Tỷ lệ khớp',
    'dailySummary.noOrders': 'Chưa có đơn hàng',
    'dailySummary.ordersUnit': 'đơn',
    'dailySummary.topActions': 'Đơn cần xử lý ngay:',
    'dailySummary.sendZalo': 'Gửi tóm tắt qua Zalo',
    'dailySummary.sending': 'Đang gửi...',
    'dailySummary.alertDeduped': 'Cảnh báo đã được gửi trước đó (bỏ qua trùng lặp).',
    'dailySummary.alertSent': 'Đã gửi cảnh báo đã ẩn PII ({status}).',
    'dailySummary.advisory': 'Tóm tắt chỉ mang tính tham khảo, không chứa thông tin cá nhân khách hàng.',

    // Package 3: Sole-Owner 2-Step, Dual Control & Manual Close
    'ops.policyLabel': 'Chế độ phê duyệt',
    'ops.policySoleOwner': 'Chủ hộ xác nhận 2 bước',
    'ops.policyDualControl': 'Maker–Checker 2 người',
    'ops.switchPolicy': 'Đổi chế độ',
    'ops.step1Btn': 'Bước 1: Khởi tạo xác nhận',
    'ops.step2Btn': 'Bước 2: Chủ hộ xác nhận hoàn tất',
    'ops.step1DoneNotice': 'Đã hoàn tất Bước 1. Vui lòng kiểm tra lại số tiền và bấm xác nhận Bước 2.',
    'ops.approvedBanner': 'Đơn hàng đã được phê duyệt hoàn tất.',
    'ops.manualCloseTitle': 'Đóng hồ sơ thủ công (chỉ Chủ cửa hàng)',
    'ops.manualCloseNotice': 'Đóng thủ công chỉ ghi nhận trạng thái xử lý và Audit Log — không thay đổi nguyên nhân gốc hay tỷ lệ khớp.',
    'ops.manualCloseReasonLabel': 'Lý do đóng thủ công (5–500 ký tự, tự động ẩn PII)',
    'ops.manualCloseReasonPlaceholder': 'Ví dụ: Đã đối chiếu biên bản xác nhận từ đối tác vận chuyển...',
    'ops.manualCloseStep2Check': 'Tôi xác nhận bước 2 cho sai lệch vượt 1.000.000 ₫ trước khi đóng thủ công.',
    'ops.manualCloseBtn': 'Đóng hồ sơ thủ công',
    'ops.manualClosedBanner': 'Hồ sơ đã được đóng thủ công. Nguyên nhân gốc & tỷ lệ khớp được giữ nguyên.',

    // Package 3: MCP Mock Sync & Reset
    'mcp.title': 'Đồng bộ MCP giả lập (cách ly dữ liệu)',
    'mcp.subtitle': 'Mô phỏng nạp dữ liệu mới cập nhật mốc ngày (is_simulated=true) mà không làm biến đổi 2.400 đơn BTC gốc.',
    'mcp.syncBtn': 'Đồng bộ MCP giả lập',
    'mcp.syncingBtn': 'Đang đồng bộ...',
    'mcp.resetBtn': 'Khôi phục về 02/12/2026',
    'mcp.resettingBtn': 'Đang khôi phục...',
    'mcp.currentAsOf': 'Mốc dữ liệu hiện tại',
    'mcp.simulatedCount': 'Đơn giả lập đang cách ly',
    'mcp.isolatedBadge': 'Cách ly khỏi 2.400 đơn BTC',
    'mcp.emptySim': 'Chưa có đơn hàng MCP giả lập. Bấm "Đồng bộ MCP giả lập" để mô phỏng dữ liệu ngày mới.',
  },
  en: {
    // App Shell & Navigation
    'nav.overview': 'Overview',
    'nav.orders': 'Reconciliation',
    'nav.cashflow': 'Cashflow Health',
    'nav.reports': 'Reports & Advisory',
    'nav.tasks': 'Action Queue',
    'nav.documents': 'Consent & Privacy',
    'nav.channels': 'Import Data',
    'nav.audit': 'Audit Log',
    'shell.vpbankTagline': 'Part of the VPBank Ecosystem',
    'shell.greetingMerchant': 'Welcome, {name} 👋',
    'shell.greetingDefault': 'Welcome 👋',
    'shell.subtitleMerchant': 'Here is your multi-channel revenue reconciliation and cashflow snapshot.',
    'shell.subtitleRm': 'VPBank Relationship Manager aggregate view (portfolio metrics only; order-level details restricted).',
    'shell.cutoffDate': 'Data as of 02/12/2026',
    'shell.cutoffDateDynamic': 'Data as of {date}',
    'shell.replayTour': 'Tour',
    'shell.replayTourAria': 'Replay 4-step onboarding tour',
    'shell.switchRole': 'Switch role',
    'shell.signOut': 'Sign out',
    'shell.loadingMerchants': 'Loading merchants...',
    'shell.emptyMerchants': 'No merchants available in your scope.',
    'shell.retry': 'Retry',
    'shell.hide': 'Dismiss',
    'shell.notifications': 'Notifications',
    'shell.priorityAlerts': 'Priority Discrepancies',
    'shell.noAlerts': 'No urgent discrepancies require attention.',
    'shell.viewAllOrders': 'View all orders',
    'shell.askAiTitle': 'Ask AI',
    'shell.askAiSubtitle': 'VPBank DOSANA',
    'shell.askAiAria': 'Open VPBank DOSANA AI Assistant',
    'shell.rmOrderBlocked': 'VPBank RM role is restricted to aggregate metrics (SC-7) and cannot open order-level details.',
    'role.merchant_owner': 'Household Owner',
    'role.sme_owner': 'SME Director',
    'role.accountant': 'Accountant',
    'role.rm_vpbank': 'VPBank RM',

    // Login Gate
    'login.badge': 'Merchant Revenue Assurance Platform',
    'login.ecosystemBadge': 'VPBank Ecosystem',
    'login.backToLanding': 'Back to overview',
    'login.languageAriaLabel': 'Choose language',
    'login.title': 'Sign in to DOSANA',
    'login.subtitle': 'Choose a workspace role to explore revenue reconciliation and cashflow on DOSANA.',
    'login.chooseRole': 'Select workspace role',
    'login.profile.merchant_owner.badge': 'Household · MCH-018',
    'login.profile.merchant_owner.title': 'Household Business Owner',
    'login.profile.merchant_owner.desc': 'Track multi-channel cashflow, spot discrepancies, and review drafts for a retail shop (MCH-018).',
    'login.profile.sme_owner.badge': 'SME · MCH-011',
    'login.profile.sme_owner.title': 'SME Business Director',
    'login.profile.sme_owner.desc': 'Manage multi-channel controls, 2-level approvals above 1M VND, and VPBank guidance (MCH-011).',
    'login.profile.accountant.badge': 'Accounting',
    'login.profile.accountant.title': 'Accountant / Finance Lead',
    'login.profile.accountant.desc': 'Review journal adjustments, check CSV files, and inspect audit logs.',
    'login.profile.rm_vpbank.badge': 'Summary only',
    'login.profile.rm_vpbank.title': 'VPBank RM (Bank View)',
    'login.profile.rm_vpbank.desc': 'View summary cashflow health only when the merchant enables sharing — individual orders stay hidden.',
    'login.demoBtn': 'Enter Demo (1-click)',
    'login.demoBusy': 'Starting session...',
    'login.modeLive': 'Server data mode',
    'login.modeOffline': 'Offline demo mode',
    'login.googleDivider': 'Or sign in with Google',
    'login.googleRoleHint': 'Your Google account will sign in using the workspace role selected above.',
    'login.googleLoadingSdk': 'Loading Google Sign-In button...',
    'login.googleNotConfigured': 'Google sign-in is unavailable right now.',
    'login.googleManualToggle': 'Paste Google ID token manually (dev testing)',
    'login.googlePlaceholder': 'Paste Google ID token...',
    'login.googleBtn': 'Sign in with Google',
    'login.advisoryNote': 'DOSANA is advisory-only — it never executes refunds, ledger postings, or claims automatically.',
    'login.errMissingToken': 'Please enter a valid Google ID token.',
    'login.errDemoFailed': 'Unable to start demo session.',
    'login.errGoogleFailed': 'Google sign-in failed.',
    'login.errNetwork': 'Unable to reach the server. Check your connection and try again.',
    'login.errTimeout': 'The server took too long to respond. Please try again.',
    'login.errServer': 'The server is having problems. Please try again later.',
    'login.serverWaking': 'The server is waking up; this may take about a minute.',

    // Onboarding Tour (4 steps)
    'tour.stepLabel': 'Step {step} of {total}',
    'tour.skip': 'Skip',
    'tour.back': 'Back',
    'tour.next': 'Next',
    'tour.finish': 'Start using DOSANA',
    'tour.step1.title': '1. Multi-Channel Revenue & Cashflow Overview',
    'tour.step1.body': 'Monitor matched revenue, in-transit payouts within SLA (distinct from actual losses), and open discrepancies across Shopee, TikTok, Grab, Web, and POS.',
    'tour.step2.title': '2. 20 Root Causes & 2-Level Approval Controls',
    'tour.step2.body': 'Automatically prioritizes customer overpayments (P1) and enforces 2-person approval whenever exposure exceeds 1,000,000 VND or affects accounting books.',
    'tour.step3.title': '3. Purpose-Separated Consent & Audit Trail',
    'tour.step3.body': 'Three independent consent gates: CSV Data Processing, AI Explanation, and VPBank Sharing. Every grant or revocation persists to Backend and Audit Logs.',
    'tour.step4.title': '4. Bilingual VI/EN Contextual AI Assistant',
    'tour.step4.body': 'Query metrics across screens, trigger System 2 Multi-Agent reinvestigations, and switch VI / EN language anytime from the header.',

    // Consent Gate Modal
    'consentModal.badge': 'Data Governance Consent Gate',
    'consentModal.purpose.data_processing.title': 'Grant CSV Data Processing Consent',
    'consentModal.purpose.data_processing.desc': 'Allow DOSANA to parse and validate reconciliation CSV files (OMS orders, bank statements, settlements, COD) for merchant {merchant}.',
    'consentModal.purpose.data_processing.scope': 'Used strictly for internal reconciliation checks; does not enable AI chat or VPBank sharing.',
    'consentModal.purpose.ai_explanation.title': 'Grant AI Explanation Consent',
    'consentModal.purpose.ai_explanation.desc': 'Allow DOSANA AI Assistant to read PII-masked reconciled metrics for merchant {merchant} to explain discrepancies and prepare advisory drafts.',
    'consentModal.purpose.ai_explanation.scope': 'No customer phone numbers or names are sent; AI never executes refunds, claims, or journal entries.',
    'consentModal.purpose.vpbank_sharing.title': 'Grant VPBank Cashflow Sharing Consent',
    'consentModal.purpose.vpbank_sharing.desc': 'Allow your VPBank Relationship Manager to view aggregate cashflow health summaries (SC-7) for merchant {merchant}.',
    'consentModal.purpose.vpbank_sharing.scope': 'Never exposes order-level details or buyer PII; can be revoked at any time.',
    'consentModal.revokedTitle': 'Consent is REVOKED at the system level',
    'consentModal.revokedDesc': 'Revoked consent cannot be self-re-enabled on the UI. Please contact an administrator to re-sign.',
    'consentModal.rmCannotGrant': 'VPBank RM cannot grant consent on behalf of a merchant. The merchant owner must enable both AI Explanation and VPBank Sharing in Consent & Audit.',
    'consentModal.confirmBtn': 'Agree & Save to Backend',
    'consentModal.savingBtn': 'Saving consent...',
    'consentModal.cancelBtn': 'Not now',
    'consentModal.auditNotice': 'This consent action is persisted to merchant_consents and recorded in audit_logs.',
    'consentModal.errSaveFailed': 'Unable to save consent status to backend.',

    // Assistant Panel
    'ai.title': 'DOSANA AI Assistant',
    'ai.contextPrefix': 'Context:',
    'ai.newChat': 'New chat',
    'ai.historyTitle': 'Recent conversations',
    'ai.historyEmpty': 'No saved conversations for this merchant yet.',
    'ai.historyDeleteAria': 'Delete conversation {title}',
    'ai.suggestedFollowups': 'Suggested follow-ups:',
    'ai.aiCapabilitiesLabel': 'AI capabilities to try:',
    'ai.systemFeaturesLabel': 'System features:',
    'ai.outOfScopeBadge': 'Out of scope',
    'ai.closeAria': 'Close AI Assistant panel',
    'ai.autoNav': 'Auto-navigate / filter when AI suggests',
    'ai.syncingConsent': 'Syncing AI consent status for {merchant}...',
    'ai.consentLoadError': 'Unable to verify AI consent from server — chat input locked fail-closed.',
    'ai.consentLockedMerchant': 'AI explanation consent (ai_explanation) is required to chat.',
    'ai.consentLockedRm': 'RM requires dual consent (ai_explanation & vpbank_sharing) from the merchant.',
    'ai.grantNowBtn': 'Grant Consent',
    'ai.openConsentBtn': 'Open Consent',
    'ai.welcomeIntro': 'Tracking {screen} for {merchant}. Ask cross-screen reconciliation questions, trigger System 2 reinvestigation, or prepare advisory drafts.',
    'ai.inputPlaceholder': 'Ask about anomalies, period metrics, or VPBank fees...',
    'ai.inputLockedPlaceholder': 'Consent is required before sending messages...',
    'ai.sendAria': 'Send question to AI Assistant',
    'ai.evidenceLabel': 'Evidence:',
    'ai.missingEvidence': 'Missing evidence:',
    'ai.draftPreviewTitle': 'Prepared Advisory Draft (awaiting human approval)',
    'ai.copy': 'Copy',
    'ai.copied': 'Copied',
    'ai.thinking': 'AI Assistant is verifying data...',
    'ai.status.answered': 'Verified',
    'ai.status.needs_review': 'Needs Review',
    'ai.status.needs_clarification': 'Clarify',
    'ai.status.investigating': 'Investigating',
    'ai.status.denied': 'Access Denied',
    'ai.model.deterministic': 'Rule-based, no AI',
    'ai.model.faq': 'Prepared answer',
    'ai.model.guardrail': 'Safety filter',
    'ai.model.mock': 'Sample data',
    'ai.model.ai': 'AI · {model}',
    'ai.quick.explainOrder': 'Explain {orderId}',
    'ai.quick.explainOrderPrompt': 'Why is order {orderId} discrepant?',
    'ai.quick.reinvestigate': 'Reinvestigate (System 2)',
    'ai.quick.reinvestigatePrompt': 'Reinvestigate order {orderId} and verify evidence and fees.',
    'ai.quick.prefillDraft': 'Prepare action draft',
    'ai.quick.prefillDraftPrompt': 'Prepare an advisory draft for order {orderId}',
    'ai.quick.anomalies': 'Anomalous orders',
    'ai.quick.anomaliesPrompt': 'How many anomalous transactions are there?',
    'ai.quick.highRisk': 'High-risk P1 orders',
    'ai.quick.highRiskPrompt': 'Filter high-risk P1 anomalies',
    'ai.quick.novCases': 'November cases',
    'ai.quick.novCasesPrompt': 'How many new and resolved cases in November 2026?',
    'ai.quick.vpbank': 'VPBank channel advisory',
    'ai.quick.vpbankPrompt': 'Recommend VPBank channels and 01/08/2026 fee schedule',
    'ai.quick.rmPortfolio': 'RM portfolio summary',
    'ai.quick.rmPortfolioPrompt': 'Show aggregate cashflow summary for my assigned merchants',

    // ImportData & AuditConsent additions
    'import.consentBanner': 'CSV Data Processing consent (data_processing) is required before selecting or dropping CSV files.',
    'import.consentGrantBtn': 'Grant CSV Consent',
    'import.consentGrantedBadge': 'CSV Data Processing Consent Active',
    'consent.persistedLiveBadge': 'Persisted to Backend & Audit Log',
    'consent.persistedMockBadge': 'Offline Demo Mode (local storage)',

    // Package 3: Daily Summary & Alerts
    'dailySummary.title': 'Proactive Daily Summary',
    'dailySummary.badgeSimulated': 'Includes isolated MCP data',
    'dailySummary.refresh': 'Refresh',
    'dailySummary.p1Overpaid': 'P1 Priority — Customer Overpaid',
    'dailySummary.overdue': 'Overdue & Open Discrepancies',
    'dailySummary.inTransit': 'In-Transit Within SLA',
    'dailySummary.inTransitSub': 'Strictly separated from losses',
    'dailySummary.matchRate': 'Match rate',
    'dailySummary.noOrders': 'No orders yet',
    'dailySummary.ordersUnit': 'orders',
    'dailySummary.topActions': 'Top actions:',
    'dailySummary.sendZalo': 'Send summary via Zalo',
    'dailySummary.sending': 'Sending...',
    'dailySummary.alertDeduped': 'Alert already sent for this summary (deduplicated).',
    'dailySummary.alertSent': 'PII-masked alert dispatched ({status}).',
    'dailySummary.advisory': 'Advisory summary only — strictly zero customer PII.',

    // Package 3: Sole-Owner 2-Step, Dual Control & Manual Close
    'ops.policyLabel': 'Approval policy',
    'ops.policySoleOwner': 'Sole Owner 2-Step',
    'ops.policyDualControl': 'Dual Control Maker–Checker',
    'ops.switchPolicy': 'Switch policy',
    'ops.step1Btn': 'Step 1: Initiate confirmation',
    'ops.step2Btn': 'Step 2: Sole-Owner Final Confirm',
    'ops.step1DoneNotice': 'Step 1 initiated. Please verify the exposure and complete Step 2 confirmation.',
    'ops.approvedBanner': 'Order approval completed.',
    'ops.manualCloseTitle': 'Manual Case Closure (Owner Only)',
    'ops.manualCloseNotice': 'Manual closure records an audit trail without changing root cause classification or match rate.',
    'ops.manualCloseReasonLabel': 'Closure reason (5–500 chars, auto PII-masked)',
    'ops.manualCloseReasonPlaceholder': 'E.g. Verified offline settlement confirmation from carrier...',
    'ops.manualCloseStep2Check': 'I confirm Step 2 review for exposure exceeding 1,000,000 VND before closing.',
    'ops.manualCloseBtn': 'Close Case Manually',
    'ops.manualClosedBanner': 'Case manually closed. Root cause & match rate preserved.',

    // Package 3: MCP Mock Sync & Reset
    'mcp.title': 'Isolated MCP Mock Sync',
    'mcp.subtitle': 'Simulate new daily orders (is_simulated=true) with dynamic as-of date without touching the 2,400 BTC baseline orders.',
    'mcp.syncBtn': 'Run MCP Mock Sync',
    'mcp.syncingBtn': 'Syncing...',
    'mcp.resetBtn': 'Reset to 02/12/2026',
    'mcp.resettingBtn': 'Resetting...',
    'mcp.currentAsOf': 'Active data as-of date',
    'mcp.simulatedCount': 'Isolated simulated orders',
    'mcp.isolatedBadge': 'Isolated from 2,400 BTC orders',
    'mcp.emptySim': 'No simulated MCP orders yet. Click "Run MCP Mock Sync" to simulate a new settlement day.',
  },
} as const

export type MessageKey = keyof typeof MESSAGES.vi

export function normalizeLocale(raw: string | null | undefined): Locale {
  return raw?.trim().toLowerCase() === 'en' ? 'en' : 'vi'
}

export function t(
  locale: Locale,
  key: MessageKey,
  params?: Record<string, string | number>,
): string {
  const dict = locale === 'en' ? MESSAGES.en : MESSAGES.vi
  let template: string = dict[key] ?? MESSAGES.vi[key]
  if (params) {
    for (const [k, v] of Object.entries(params)) {
      template = template.replaceAll(`{${k}}`, String(v))
    }
  }
  return template
}

export function screenLabelLocalized(screenId: string, locale: Locale): string {
  if (locale !== 'en') {
    switch (screenId.trim().toUpperCase()) {
      case 'SC-1':
        return 'Tổng quan'
      case 'SC-2':
        return 'Danh sách đơn lệch'
      case 'SC-3':
        return 'Chi tiết đơn'
      case 'SC-4':
        return 'Yêu cầu xử lý & duyệt'
      case 'SC-5':
        return 'Báo cáo & đề xuất kênh'
      case 'SC-6':
        return 'Hồ sơ & đồng ý'
      case 'SC-7':
        return 'Sức khỏe dòng tiền'
      case 'SC-8':
        return 'Nhật ký kiểm toán'
      default:
        return 'DOSANA'
    }
  }
  switch (screenId.trim().toUpperCase()) {
    case 'SC-1':
      return 'Overview'
    case 'SC-2':
      return 'Discrepancy Orders'
    case 'SC-3':
      return 'Order Detail'
    case 'SC-4':
      return 'Action & Approval Queue'
    case 'SC-5':
      return 'Reports & VPBank Advisory'
    case 'SC-6':
      return 'Consent & Privacy'
    case 'SC-7':
      return 'Cashflow Health'
    case 'SC-8':
      return 'Audit Log'
    default:
      return 'DOSANA'
  }
}
