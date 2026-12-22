import type { Locale } from './types.ts'

export type LandingDosaMood =
  | 'greet'
  | 'think'
  | 'analyze'
  | 'warn'
  | 'done'
  | 'suggest'
  | 'protect'
  | 'relax'

export type LandingStatusKind = 'overpaid' | 'underpaid' | 'in_transit'

export type LandingRoleIcon = 'store' | 'building' | 'calculator' | 'landmark'

export interface LandingNavLink {
  id: string
  label: string
}

export interface LandingChannelRow {
  code: string
  name: string
  settlementPattern: string
  commonGap: string
}

export interface LandingStatusNote {
  kind: LandingStatusKind
  label: string
  detail: string
}

export interface WorkedExampleDeduction {
  label: string
  amountVnd: number
}

export interface WorkedExampleData {
  sectionTitle: string
  sectionLead: string
  sampleLabel: string
  orderCode: string
  channelCode: string
  channelName: string
  orderDate: string
  statusLabel: string
  grossLabel: string
  grossVnd: number
  deductionsHeading: string
  deductions: readonly WorkedExampleDeduction[]
  totalDeductionsLabel: string
  totalDeductionsVnd: number
  expectedNetLabel: string
  expectedNetVnd: number
  actualReceivedLabel: string
  actualReceivedVnd: number
  discrepancyLabel: string
  discrepancyVnd: number
  formulaNote: string
  findingHeading: string
  causeLabel: string
  causeDetail: string
  approvalLabel: string
  approvalDetail: string
  actionLabel: string
  actionDetail: string
  inTransitNote: string
}

export interface LandingStepItem {
  mood: LandingDosaMood
  title: string
  body: string
}

export interface AssistantSampleItem {
  id: string
  buttonLabel: string
  question: string
  answer: string
  evidenceLabel: string
  evidenceIds: readonly string[]
  nextStep: string
}

export interface LandingRoleItem {
  icon: LandingRoleIcon
  title: string
  scope: string
  body: string
}

export interface LandingSafetyPoint {
  title: string
  body: string
}

export interface LandingFaqItem {
  question: string
  answer: string
}

export interface LandingCopy {
  skipToContent: string
  brandSubtitle: string
  navAriaLabel: string
  languageAriaLabel: string
  mobileMenuOpenLabel: string
  mobileMenuCloseLabel: string
  navLinks: readonly LandingNavLink[]
  loginButton: string
  hero: {
    headlinePrefix: string
    headlineEmphasis: string
    headlineSuffix: string
    description: string
    primaryCta: string
    secondaryCta: string
    advisoryLine: string
    mascotAlt: string
    speechBubble: string
    sampleCardOrderPrefix: string
    sampleCardGapPrefix: string
  }
  problem: {
    title: string
    lead: string
    channelColHeading: string
    cadenceColHeading: string
    gapColHeading: string
    channels: readonly LandingChannelRow[]
    statusesHeading: string
    statuses: readonly LandingStatusNote[]
  }
  workedExample: WorkedExampleData
  howItWorks: {
    title: string
    lead: string
    steps: readonly LandingStepItem[]
  }
  assistant: {
    title: string
    lead: string
    sampleLabel: string
    promptGroupLabel: string
    userLabel: string
    assistantLabel: string
    advisoryDisclaimer: string
    samples: readonly AssistantSampleItem[]
  }
  audiences: {
    title: string
    lead: string
    roles: readonly LandingRoleItem[]
  }
  safety: {
    title: string
    lead: string
    mascotAlt: string
    points: readonly LandingSafetyPoint[]
  }
  faq: {
    title: string
    lead: string
    items: readonly LandingFaqItem[]
  }
  closing: {
    title: string
    body: string
    cta: string
  }
  footer: {
    ecosystemNote: string
    disclosure: string
    navHeading: string
    accessHeading: string
  }
}

export const WORKED_EXAMPLE_NUMBERS = {
  grossVnd: 650_000,
  processingFeeVnd: 16_250,
  commissionVnd: 39_000,
  shippingVnd: 18_500,
  withholdingVnd: 9_750,
  totalDeductionsVnd: 83_500,
  expectedNetVnd: 566_500,
  actualReceivedVnd: 546_500,
  discrepancyVnd: 20_000,
} as const

const VI_COPY: LandingCopy = {
  skipToContent: 'Bỏ qua đến nội dung chính',
  brandSubtitle: 'Dự án Hack4Biz 2026',
  navAriaLabel: 'Điều hướng trang giới thiệu',
  languageAriaLabel: 'Chọn ngôn ngữ',
  mobileMenuOpenLabel: 'Mở danh mục điều hướng',
  mobileMenuCloseLabel: 'Đóng danh mục điều hướng',
  navLinks: [
    { id: 'van-de', label: 'Vấn đề' },
    { id: 'vi-du', label: 'Ví dụ đối soát' },
    { id: 'cach-hoat-dong', label: 'Cách hoạt động' },
    { id: 'tro-ly-ai', label: 'Hỏi AI' },
    { id: 'an-toan', label: 'An toàn' },
    { id: 'cau-hoi', label: 'Câu hỏi' },
  ],
  loginButton: 'Đăng nhập',
  hero: {
    headlinePrefix: 'Biết rõ ',
    headlineEmphasis: 'từng đồng',
    headlineSuffix: ' tiền bán hàng đang ở đâu',
    description:
      'DOSANA đối soát đơn hàng đa kênh với sao kê ngân hàng theo số nguyên đồng, tách riêng tiền đang về đúng hạn khỏi khoản lệch thật và soạn sẵn bản nháp để bạn duyệt.',
    primaryCta: 'Vào DOSANA',
    secondaryCta: 'Xem ví dụ đối soát',
    advisoryLine:
      'Dự án Hack4Biz 2026. Chỉ đề xuất tham khảo — luôn cần người duyệt.',
    mascotAlt: 'Linh vật Dosa của DOSANA vẫy tay chào',
    speechBubble:
      'Lệch phí hay tiền đang về? Dosa tách rõ từng khoản trước khi bạn gửi tra soát.',
    sampleCardOrderPrefix: 'Đơn mẫu',
    sampleCardGapPrefix: 'Còn thiếu',
  },
  problem: {
    title: 'Tiền từ nhiều kênh về khác ngày, khác số tiền',
    lead: 'Mỗi sàn, cổng thanh toán và hãng giao hàng trừ phí và quyết toán theo chu kỳ riêng. Đối chiếu thủ công dễ bỏ sót đơn quá hạn, hoàn chậm cho khách hoặc đòi nhầm khoản đang trên đường về.',
    channelColHeading: 'Kênh bán hàng',
    cadenceColHeading: 'Cách tiền về',
    gapColHeading: 'Điểm dễ lệch khi đối soát',
    channels: [
      {
        code: 'SHOPEE',
        name: 'Shopee & ShopeeFood',
        settlementPattern: 'Quyết toán gộp theo đợt sau khi trừ hoa hồng, phí thanh toán và thuế.',
        commonGap: 'Phí thực trừ khác biểu phí hiệu lực hoặc tiền về thiếu phí vận chuyển.',
      },
      {
        code: 'TIKTOK',
        name: 'TikTok Shop',
        settlementPattern: 'Thanh toán gộp theo từng đợt sau khi trừ phí và các khoản hoàn trả phát sinh.',
        commonGap: 'Biểu phí thay đổi theo từng giai đoạn hoặc khoản trừ đơn hoàn khó khớp với sổ nội bộ.',
      },
      {
        code: 'LAZADA',
        name: 'Lazada',
        settlementPattern: 'Chuyển tiền theo lô định kỳ kèm nhiều dòng phí áp dụng theo từng kỳ và khấu trừ hoàn trả.',
        commonGap: 'Biểu phí thay đổi theo giai đoạn hoặc khoản khấu trừ hoàn trả chưa đối chiếu kịp.',
      },
      {
        code: 'GRAB',
        name: 'Grab',
        settlementPattern: 'Quyết toán theo đợt, khấu trừ phí dịch vụ theo kỳ và các khoản hoàn trả trước khi chuyển.',
        commonGap: 'Khoản trừ phí theo kỳ hoặc đơn hoàn trả không khớp với số ghi nhận tại cửa hàng.',
      },
      {
        code: 'WEB',
        name: 'Website',
        settlementPattern: 'Thu qua cổng thanh toán hoặc chuyển khoản ngân hàng có mã tham chiếu.',
        commonGap: 'Khách bị trừ tiền hai lần, hoặc báo có ngân hàng thiếu mã đơn.',
      },
      {
        code: 'POS',
        name: 'POS tại quầy',
        settlementPattern: 'Quẹt thẻ và QR tại cửa hàng, đối chiếu theo lô chốt ca và sao kê.',
        commonGap: 'Máy báo thành công nhưng chưa có tiền về, hoặc thiếu tiền cuối ca.',
      },
      {
        code: 'COD',
        name: 'Thu hộ COD',
        settlementPattern: 'Hãng vận chuyển thu tiền từ khách rồi đối soát và nộp lại theo phiên.',
        commonGap: 'Đã giao thành công và thu hộ nhưng quá hạn vẫn chưa nộp về tài khoản.',
      },
    ],
    statusesHeading: 'Ba nhóm trạng thái DOSANA luôn tách bạch',
    statuses: [
      {
        kind: 'overpaid',
        label: 'Thu thừa của khách',
        detail: 'Đẩy lên ưu tiên cao nhất để kiểm tra hoàn tiền kịp thời, tránh ảnh hưởng uy tín cửa hàng.',
      },
      {
        kind: 'underpaid',
        label: 'Chưa nhận đủ / Quá hạn',
        detail: 'Chỉ rõ nguyên nhân lệch và số tiền chênh lệch mở theo hợp đồng hiệu lực tại ngày đơn.',
      },
      {
        kind: 'in_transit',
        label: 'Đang về đúng hạn',
        detail: 'Tách riêng khỏi thất thoát và khóa tạo khiếu nại để cửa hàng không đòi nhầm đối tác.',
      },
    ],
  },
  workedExample: {
    sectionTitle: 'Một đơn hàng được đối soát theo số nguyên đồng như thế nào',
    sectionLead:
      'Mọi số tiền trong DOSANA được tính theo số nguyên đồng dựa trên hợp đồng còn hiệu lực tại ngày đặt đơn.',
    sampleLabel: 'Ví dụ minh họa',
    orderCode: 'ORD-M-1042',
    channelCode: 'SHOPEE',
    channelName: 'Shopee',
    orderDate: '18/11/2026',
    statusLabel: 'Chưa nhận đủ',
    grossLabel: 'Khách đã trả',
    grossVnd: WORKED_EXAMPLE_NUMBERS.grossVnd,
    deductionsHeading: 'Khấu trừ theo hợp đồng hiệu lực',
    deductions: [
      { label: 'Phí thanh toán (2,5%)', amountVnd: WORKED_EXAMPLE_NUMBERS.processingFeeVnd },
      { label: 'Hoa hồng sàn (6%)', amountVnd: WORKED_EXAMPLE_NUMBERS.commissionVnd },
      { label: 'Phí vận chuyển người bán chịu', amountVnd: WORKED_EXAMPLE_NUMBERS.shippingVnd },
      { label: 'Thuế khấu trừ tại nguồn (1,5%)', amountVnd: WORKED_EXAMPLE_NUMBERS.withholdingVnd },
    ],
    totalDeductionsLabel: 'Tổng khấu trừ theo hợp đồng',
    totalDeductionsVnd: WORKED_EXAMPLE_NUMBERS.totalDeductionsVnd,
    expectedNetLabel: 'Tiền ròng dự kiến theo hợp đồng',
    expectedNetVnd: WORKED_EXAMPLE_NUMBERS.expectedNetVnd,
    actualReceivedLabel: 'Thực nhận trên sao kê ngân hàng',
    actualReceivedVnd: WORKED_EXAMPLE_NUMBERS.actualReceivedVnd,
    discrepancyLabel: 'Chênh lệch mở cần xử lý',
    discrepancyVnd: WORKED_EXAMPLE_NUMBERS.discrepancyVnd,
    formulaNote:
      '650.000 ₫ − 83.500 ₫ = 566.500 ₫ · 566.500 ₫ − 546.500 ₫ = 20.000 ₫',
    findingHeading: 'Kết quả đối soát & đề xuất xử lý',
    causeLabel: 'Nguyên nhân xác định',
    causeDetail:
      'Phí cao hơn hợp đồng: sàn trừ phí thanh toán 36.250 ₫ thay vì 16.250 ₫ theo biểu phí hiệu lực, chênh lệch 20.000 ₫.',
    approvalLabel: 'Mức phê duyệt áp dụng',
    approvalDetail:
      'Duyệt 1 cấp vì khoản chênh lệch không vượt 1.000.000 ₫ và không làm thay đổi sổ sách kế toán.',
    actionLabel: 'Bản nháp chuẩn bị sẵn',
    actionDetail:
      'DOSANA soạn sẵn nội dung tra soát gửi sàn kèm mã đơn và chứng từ đối chiếu. Chủ cửa hàng kiểm tra và tự quyết định gửi.',
    inTransitNote:
      'Nếu đơn vẫn còn trong hạn tiền về theo hợp đồng, hệ thống giữ trạng thái Đang về và khóa nút tạo khiếu nại.',
  },
  howItWorks: {
    title: 'Từ tệp dữ liệu đến quyết định duyệt trong bốn bước',
    lead: 'Bộ luật tính mọi con số trước; AI chỉ giải thích và soạn bản nháp từ kết quả đã đối soát; người có quyền đưa ra quyết định cuối cùng.',
    steps: [
      {
        mood: 'greet',
        title: 'Kiểm tra tệp CSV đơn hàng và sao kê',
        body: 'Kiểm tra tệp CSV đơn hàng, đối soát sàn, vận đơn COD và sao kê ngân hàng ngay trên trình duyệt để phát hiện sớm cột thiếu hoặc sai định dạng.',
      },
      {
        mood: 'analyze',
        title: 'Đối soát theo số nguyên đồng',
        body: 'Khớp đơn theo hợp đồng hiệu lực tại ngày giao dịch, phân loại 20 nguyên nhân gốc và tách tiền đang về đúng hạn khỏi khoản lệch thật.',
      },
      {
        mood: 'suggest',
        title: 'Giải thích nguyên nhân và tạo bản nháp',
        body: 'Ưu tiên cảnh báo đơn thu thừa của khách, đính kèm mã chứng từ liên quan và chuẩn bị nháp tra soát, hoàn tiền hoặc bút toán điều chỉnh.',
      },
      {
        mood: 'done',
        title: 'Người có quyền duyệt và lưu nhật ký',
        body: 'Khoản lệch trên 1.000.000 ₫ hoặc có thay đổi sổ sách bắt buộc duyệt 2 cấp. Mọi xác nhận đều ghi vào nhật ký kiểm toán.',
      },
    ],
  },
  assistant: {
    title: 'Hỏi trợ lý về từng đơn lệch và hồ sơ trong kỳ',
    lead: 'Trợ lý Hỏi AI đọc dữ liệu đơn hàng đã đối soát sau khi loại bỏ hoặc che tên khách hàng, số điện thoại và số tài khoản, trả lời song ngữ Việt – Anh kèm chứng từ. Không nên nhập thông tin cá nhân vào khung chat.',
    sampleLabel: 'Câu hỏi & trả lời mẫu',
    promptGroupLabel: 'Chọn một câu hỏi mẫu để xem cách trả lời',
    userLabel: 'Câu hỏi mẫu',
    assistantLabel: 'Trả lời mẫu từ DOSANA AI',
    advisoryDisclaimer:
      'Nội dung mang tính tham khảo. Trợ lý AI không tự động hoàn tiền, ghi sổ hay gửi khiếu nại.',
    samples: [
      {
        id: 'fee-gap',
        buttonLabel: 'Vì sao đơn lệch phí?',
        question: 'Vì sao đơn mẫu ORD-M-1042 bị lệch 20.000 ₫?',
        answer:
          'Đơn ORD-M-1042 trên kênh Shopee có tiền ròng dự kiến 566.500 ₫ theo hợp đồng hiệu lực, nhưng sao kê ngân hàng ghi nhận 546.500 ₫. Phần chênh 20.000 ₫ đến từ phí thanh toán thực trừ là 36.250 ₫ thay vì 16.250 ₫.',
        evidenceLabel: 'Chứng từ tham chiếu mẫu',
        evidenceIds: ['OMS-M-1042', 'SET-M-1042', 'BNK-M-1042'],
        nextStep:
          'Đề xuất: kiểm tra bản nháp tra soát phí gửi sàn và xác nhận duyệt 1 cấp.',
      },
      {
        id: 'in-transit',
        buttonLabel: 'Đơn đang về có đòi không?',
        question: 'Đơn mới giao xong nhưng chưa thấy tiền về tài khoản có cần gửi khiếu nại không?',
        answer:
          'Chưa nên gửi khiếu nại nếu đơn vẫn nằm trong hạn tiền về theo hợp đồng. DOSANA xếp đơn này vào nhóm Đang về, không cộng vào thất thoát và tạm khóa bản nháp khiếu nại cho đến khi quá hạn.',
        evidenceLabel: 'Căn cứ kiểm soát',
        evidenceIds: ['Hạn tiền về theo hợp đồng', 'Khóa khiếu nại khi đang về'],
        nextStep:
          'Đề xuất: tiếp tục theo dõi đến ngày tiền về dự kiến; trạng thái đơn sẽ chuyển sang nhóm quá hạn ở lần đối soát tiếp theo sau ngày đến hạn.',
      },
      {
        id: 'approval-rule',
        buttonLabel: 'Khi nào cần duyệt 2 cấp?',
        question: 'Khoản thu thừa của khách hoặc đơn lệch trên 1.000.000 ₫ cần duyệt thế nào?',
        answer:
          'Mọi hồ sơ có chênh lệch mở lớn hơn 1.000.000 ₫ hoặc làm thay đổi sổ sách kế toán đều bắt buộc duyệt 2 cấp. Với hộ kinh doanh, chỉ chủ hộ xác nhận theo 2 bước; với doanh nghiệp SME, cần hai tên người duyệt khác nhau và kế toán có thể tham gia (hệ thống đối chiếu hai tên chứ không xác minh hai tài khoản đăng nhập riêng).',
        evidenceLabel: 'Quy tắc áp dụng',
        evidenceIds: ['Ngưỡng 1.000.000 ₫', 'Duyệt 2 cấp'],
        nextStep:
          'Đề xuất: kiểm tra số tiền hoàn gộp so với chênh lệch ròng trước khi xác nhận bước 2.',
      },
    ],
  },
  audiences: {
    title: 'Vai trò làm việc và quy tắc duyệt rõ ràng',
    lead: 'Chủ cửa hàng và kế toán dùng chung các màn hình đối soát; điểm khác nhau là quyền xác nhận ở hộ kinh doanh, quyền đóng hồ sơ thủ công và cơ chế cần hai tên người duyệt khác nhau ở SME. Chỉ chuyên viên QHKH VPBank (RM) bị giới hạn ở số liệu tổng hợp.',
    roles: [
      {
        icon: 'store',
        title: 'Chủ hộ kinh doanh (HKD)',
        scope: 'Toàn bộ màn hình · chủ hộ xác nhận 2 bước',
        body: 'Dùng chung toàn bộ màn hình đối soát với kế toán. Ở hộ kinh doanh, chỉ chủ hộ xác nhận — thực hiện 2 bước với hồ sơ vượt 1.000.000 ₫ hoặc có đổi sổ sách — và chỉ chủ cửa hàng mới được đóng hồ sơ thủ công.',
      },
      {
        icon: 'building',
        title: 'Giám đốc doanh nghiệp SME',
        scope: 'Toàn bộ màn hình · duyệt theo hai tên',
        body: 'Dùng chung không gian đối soát với kế toán và có quyền đóng hồ sơ thủ công. Với chế độ kiểm soát kép SME cho hồ sơ vượt 1.000.000 ₫ hoặc có đổi sổ sách, hệ thống cần hai tên người duyệt khác nhau và kế toán có thể tham gia; hệ thống đối chiếu hai tên này chứ không xác minh hai tài khoản đăng nhập riêng.',
      },
      {
        icon: 'calculator',
        title: 'Kế toán viên / Kế toán trưởng',
        scope: 'Cùng màn hình · rà soát & tham gia duyệt ở SME',
        body: 'Truy cập cùng các màn hình đối soát, kiểm tra tệp CSV trên trình duyệt, rà soát nháp bút toán và nhật ký kiểm toán. Ở hộ kinh doanh, chỉ chủ hộ xác nhận; ở doanh nghiệp SME, kế toán có thể tham gia duyệt theo hai tên người duyệt khác nhau; chỉ chủ cửa hàng mới được đóng hồ sơ thủ công.',
      },
      {
        icon: 'landmark',
        title: 'Chuyên viên QHKH VPBank (RM)',
        scope: 'Chỉ xem số liệu dòng tiền tổng hợp',
        body: 'Vai trò duy nhất bị giới hạn màn hình: chỉ xem chỉ số sức khỏe dòng tiền tổng hợp khi cửa hàng cấp quyền chia sẻ, không mở được chi tiết đơn hàng hay nhật ký nội bộ.',
      },
    ],
  },
  safety: {
    title: 'Kiểm soát rủi ro chặt chẽ ngay từ đầu',
    lead: 'DOSANA không thay mặt cửa hàng chuyển tiền hay sửa sổ kế toán. Các kiểm soát phê duyệt, đồng ý dùng AI và chia sẻ với VPBank được khóa từ máy chủ với phiên đã đăng nhập.',
    mascotAlt: 'Linh vật Dosa cầm khiên bảo vệ dữ liệu',
    points: [
      {
        title: 'Chỉ đề xuất, không tự thực thi',
        body: 'Hệ thống và trợ lý AI chỉ tính toán, giải thích và tạo bản nháp tham khảo; tuyệt đối không tự động hoàn tiền, ghi sổ hay gửi khiếu nại.',
      },
      {
        title: 'Con người duyệt mọi quyết định',
        body: 'Áp dụng duyệt 2 cấp cho khoản chênh lệch trên 1.000.000 ₫ hoặc có đổi sổ sách: ở hộ kinh doanh chỉ chủ hộ xác nhận 2 bước; ở SME cần hai tên người duyệt khác nhau (hệ thống đối chiếu hai tên, không xác minh hai tài khoản đăng nhập riêng).',
      },
      {
        title: 'Loại bỏ và che dữ liệu cá nhân trong dữ liệu đơn hàng',
        body: 'Tên khách hàng, số điện thoại và số tài khoản ngân hàng trong dữ liệu đơn hàng được loại bỏ hoặc che trước khi trả qua API, ghi nhật ký hoặc gửi tới AI. Không nên nhập thông tin cá nhân vào khung chat.',
      },
      {
        title: 'Chia sẻ phải có đồng ý tách biệt',
        body: 'Ba công tắc độc lập cho kiểm tra tệp CSV trên trình duyệt, AI giải thích và chia sẻ với VPBank. Quyền AI giải thích và chia sẻ với VPBank được kiểm tra từ máy chủ với phiên đã đăng nhập.',
      },
    ],
  },
  faq: {
    title: 'Câu hỏi thường gặp',
    lead: 'Những điểm quan trọng về phạm vi hoạt động và bảo vệ dữ liệu của DOSANA.',
    items: [
      {
        question: 'DOSANA có tự động hoàn tiền cho khách hoặc tự ghi sổ kế toán không?',
        answer:
          'Không. DOSANA chỉ đối soát dữ liệu, chỉ ra nguyên nhân chênh lệch và soạn sẵn bản nháp tham khảo. Mọi quyết định hoàn tiền, tra soát hay ghi sổ đều do người có quyền trong cửa hàng tự thực hiện.',
      },
      {
        question: 'Đơn hàng mới giao xong chưa thấy tiền về có bị báo là thất thoát không?',
        answer:
          'Không. Các đơn còn trong thời hạn tiền về theo hợp đồng được xếp riêng vào nhóm Đang về. Hệ thống không tính vào thất thoát và khóa tạo khiếu nại để tránh đòi nhầm đối tác.',
      },
      {
        question: 'Thông tin cá nhân của khách mua hàng có bị gửi cho AI không?',
        answer:
          'Tên khách hàng, số điện thoại và số tài khoản ngân hàng trong dữ liệu đơn hàng được loại bỏ hoặc che trước khi đưa vào ngữ cảnh AI, trả API hay ghi nhật ký. Tuy nhiên, bạn không nên tự nhập thông tin cá nhân vào khung chat.',
      },
      {
        question: 'Chuyên viên VPBank có xem được chi tiết từng đơn hàng của cửa hàng không?',
        answer:
          'Không. Khi cửa hàng bật quyền chia sẻ dòng tiền, chuyên viên VPBank chỉ xem được chỉ số sức khỏe dòng tiền tổng hợp. Mọi yêu cầu mở chi tiết từng đơn hàng hoặc nhật ký nội bộ đều bị chặn ở máy chủ với phiên đã đăng nhập.',
      },
      {
        question: 'Làm sao để trải nghiệm thử các vai trò khác nhau?',
        answer:
          'Bấm Đăng nhập ở góc trên hoặc cuối trang, chọn vai trò muốn xem (Chủ hộ kinh doanh, Giám đốc SME, Kế toán hoặc VPBank RM) rồi đăng nhập để mở không gian làm việc tương ứng.',
      },
    ],
  },
  closing: {
    title: 'Bắt đầu xem bức tranh dòng tiền đa kênh',
    body: 'Chọn vai trò làm việc và đăng nhập để mở không gian đối soát phù hợp.',
    cta: 'Đăng nhập vào DOSANA',
  },
  footer: {
    ecosystemNote: 'Dự án Hack4Biz 2026',
    disclosure:
      'DOSANA chỉ đưa ra đề xuất và bản nháp tham khảo. Các số liệu trên trang giới thiệu chỉ nhằm minh họa cách đối soát.',
    navHeading: 'Nội dung trên trang',
    accessHeading: 'Truy cập hệ thống',
  },
}

const EN_COPY: LandingCopy = {
  skipToContent: 'Skip to main content',
  brandSubtitle: 'A Hack4Biz 2026 project',
  navAriaLabel: 'Landing page navigation',
  languageAriaLabel: 'Choose language',
  mobileMenuOpenLabel: 'Open navigation menu',
  mobileMenuCloseLabel: 'Close navigation menu',
  navLinks: [
    { id: 'van-de', label: 'The problem' },
    { id: 'vi-du', label: 'Worked example' },
    { id: 'cach-hoat-dong', label: 'How it works' },
    { id: 'tro-ly-ai', label: 'Ask AI' },
    { id: 'an-toan', label: 'Safety' },
    { id: 'cau-hoi', label: 'FAQ' },
  ],
  loginButton: 'Sign in',
  hero: {
    headlinePrefix: 'Know where ',
    headlineEmphasis: 'every đồng',
    headlineSuffix: ' of your sales revenue is',
    description:
      'DOSANA reconciles multi-channel orders against bank statements in whole đồng, separates on-time incoming funds from real discrepancies, and prepares drafts for your approval.',
    primaryCta: 'Open DOSANA',
    secondaryCta: 'See worked example',
    advisoryLine:
      'A Hack4Biz 2026 project. Advisory-only — a person always approves.',
    mascotAlt: 'Dosa, the DOSANA mascot, waving hello',
    speechBubble:
      'Fee overcharge or still on the way? Dosa separates both before you file a claim.',
    sampleCardOrderPrefix: 'Sample',
    sampleCardGapPrefix: 'Short by',
  },
  problem: {
    title: 'Money from every channel arrives on different days and amounts',
    lead: 'Each marketplace, payment gateway, and COD carrier deducts fees and settles on its own schedule. Manual checks miss overdue transfers, delay customer refunds, or chase money that is still on the way.',
    channelColHeading: 'Sales channel',
    cadenceColHeading: 'How money arrives',
    gapColHeading: 'Where discrepancies happen',
    channels: [
      {
        code: 'SHOPEE',
        name: 'Shopee & ShopeeFood',
        settlementPattern: 'Batched settlements after deducting commission, payment fees, and tax.',
        commonGap: 'Charged fees differ from active contracts or shipping amounts are omitted.',
      },
      {
        code: 'TIKTOK',
        name: 'TikTok Shop',
        settlementPattern: 'Paid in batches net of fees and deductions for returned or refunded orders.',
        commonGap: 'Fees that change across periods or return deductions are hard to match to internal records.',
      },
      {
        code: 'LAZADA',
        name: 'Lazada',
        settlementPattern: 'Batched payouts with fee rates that vary by period and deductions for returns.',
        commonGap: 'Period-by-period fee changes or return deductions do not line up with store books.',
      },
      {
        code: 'GRAB',
        name: 'Grab',
        settlementPattern: 'Settled in batches after deducting service fees by period and return or refund adjustments.',
        commonGap: 'Fee changes across periods or deducted returns differ from what the store recorded.',
      },
      {
        code: 'WEB',
        name: 'Website',
        settlementPattern: 'Paid through gateways or bank transfers using reference codes.',
        commonGap: 'Duplicate customer charges or bank credits missing an order reference.',
      },
      {
        code: 'POS',
        name: 'In-store POS',
        settlementPattern: 'Card and QR payments settled by shift batch and bank statement.',
        commonGap: 'Terminal shows paid with no bank credit, or end-of-shift cash drawer short.',
      },
      {
        code: 'COD',
        name: 'Cash on delivery (COD)',
        settlementPattern: 'Carriers collect cash from buyers and remit on scheduled cycles.',
        commonGap: 'Delivered and collected orders remain unpaid past the agreed schedule.',
      },
    ],
    statusesHeading: 'Three states DOSANA always keeps separate',
    statuses: [
      {
        kind: 'overpaid',
        label: 'Customer overpaid',
        detail: 'Ranked top priority so your team can verify and prepare a refund quickly.',
      },
      {
        kind: 'underpaid',
        label: 'Shortpaid / Overdue',
        detail: 'Pinpoints the root cause and open exposure under the effective contract.',
      },
      {
        kind: 'in_transit',
        label: 'In transit on time',
        detail: 'Kept out of realized losses with claim drafts locked so you never chase early.',
      },
    ],
  },
  workedExample: {
    sectionTitle: 'How one order is reconciled in whole đồng',
    sectionLead:
      'All amounts in DOSANA are calculated in whole đồng based on the contract effective on the order date.',
    sampleLabel: 'Illustrative example',
    orderCode: 'ORD-M-1042',
    channelCode: 'SHOPEE',
    channelName: 'Shopee',
    orderDate: '18/11/2026',
    statusLabel: 'Shortpaid',
    grossLabel: 'Customer paid',
    grossVnd: WORKED_EXAMPLE_NUMBERS.grossVnd,
    deductionsHeading: 'Deductions per effective contract',
    deductions: [
      { label: 'Processing fee (2.5%)', amountVnd: WORKED_EXAMPLE_NUMBERS.processingFeeVnd },
      { label: 'Platform commission (6%)', amountVnd: WORKED_EXAMPLE_NUMBERS.commissionVnd },
      { label: 'Merchant-borne shipping', amountVnd: WORKED_EXAMPLE_NUMBERS.shippingVnd },
      { label: 'Withholding tax (1.5%)', amountVnd: WORKED_EXAMPLE_NUMBERS.withholdingVnd },
    ],
    totalDeductionsLabel: 'Total contractual deductions',
    totalDeductionsVnd: WORKED_EXAMPLE_NUMBERS.totalDeductionsVnd,
    expectedNetLabel: 'Expected contractual net',
    expectedNetVnd: WORKED_EXAMPLE_NUMBERS.expectedNetVnd,
    actualReceivedLabel: 'Actual bank statement credit',
    actualReceivedVnd: WORKED_EXAMPLE_NUMBERS.actualReceivedVnd,
    discrepancyLabel: 'Open discrepancy to review',
    discrepancyVnd: WORKED_EXAMPLE_NUMBERS.discrepancyVnd,
    formulaNote:
      '650.000 ₫ − 83.500 ₫ = 566.500 ₫ · 566.500 ₫ − 546.500 ₫ = 20.000 ₫',
    findingHeading: 'Reconciliation finding & prepared draft',
    causeLabel: 'Identified root cause',
    causeDetail:
      'Fee overcharge: the settlement deducted 36.250 ₫ for processing instead of 16.250 ₫ under the active contract, leaving a 20.000 ₫ gap.',
    approvalLabel: 'Approval rule applied',
    approvalDetail:
      'Level-1 approval because the open discrepancy is at or below 1.000.000 ₫ and does not alter accounting books.',
    actionLabel: 'Advisory draft ready',
    actionDetail:
      'DOSANA drafts a fee inquiry citing the order and evidence records. Your team reviews and decides whether to send it.',
    inTransitNote:
      'If an order is still within its contractual payment window, DOSANA marks it In transit and keeps claim actions locked.',
  },
  howItWorks: {
    title: 'From raw records to reviewed decisions in four steps',
    lead: 'Deterministic rules calculate every figure first; AI explains and drafts from verified records; an authorized person approves.',
    steps: [
      {
        mood: 'greet',
        title: 'Check sales and bank statement CSV files',
        body: 'Check the structure of order, marketplace settlement, COD waybill, and bank statement CSV files right in the browser to spot missing columns or format issues early.',
      },
      {
        mood: 'analyze',
        title: 'Reconcile in whole đồng',
        body: 'Match orders against contracts effective on the order date, classify 20 root causes, and keep on-time incoming funds separate from realized losses.',
      },
      {
        mood: 'suggest',
        title: 'Explain root causes and prepare drafts',
        body: 'Flag customer overpayments first, link supporting evidence IDs, and draft claim, refund, or journal adjustment proposals.',
      },
      {
        mood: 'done',
        title: 'Approve with controls and keep an audit log',
        body: 'Discrepancies above 1.000.000 ₫ or affecting accounting books require 2-level approval. Every action is written to the audit log.',
      },
    ],
  },
  assistant: {
    title: 'Ask the assistant about discrepancies and period cases',
    lead: 'The bilingual VI/EN AI assistant reads reconciled order data with customer names, phone numbers, and bank account numbers removed or masked, and cites supporting evidence. Do not type personal data into chat.',
    sampleLabel: 'Sample question & answer',
    promptGroupLabel: 'Pick a sample question to preview the answer',
    userLabel: 'Sample question',
    assistantLabel: 'Sample reply from DOSANA AI',
    advisoryDisclaimer:
      'Advisory-only response. The AI assistant never executes refunds, ledger postings, or claims.',
    samples: [
      {
        id: 'fee-gap',
        buttonLabel: 'Why is the fee off?',
        question: 'Why does sample order ORD-M-1042 have a 20.000 ₫ discrepancy?',
        answer:
          'Sample Shopee order ORD-M-1042 has an expected contractual net of 566.500 ₫, while the bank statement received 546.500 ₫. The 20.000 ₫ gap comes from a 36.250 ₫ processing fee charged instead of the contracted 16.250 ₫.',
        evidenceLabel: 'Sample evidence IDs',
        evidenceIds: ['OMS-M-1042', 'SET-M-1042', 'BNK-M-1042'],
        nextStep:
          'Suggested next step: review the prepared fee claim draft and confirm Level-1 approval.',
      },
      {
        id: 'in-transit',
        buttonLabel: 'Should I claim in-transit?',
        question: 'An order was delivered recently and has not hit the bank yet. Should I file a claim?',
        answer:
          'Not while it is still within the contractual payment window. DOSANA places the order in In transit, excludes it from losses, and keeps claim drafts locked until it becomes overdue.',
        evidenceLabel: 'Control references',
        evidenceIds: ['Contractual settlement window', 'Claim locked while in transit'],
        nextStep:
          'Suggested next step: wait until the expected settlement date; the order moves to the overdue group at the next reconciliation run after the due date.',
      },
      {
        id: 'approval-rule',
        buttonLabel: 'When is 2-level needed?',
        question: 'How are customer overpayments or exposures above 1.000.000 ₫ approved?',
        answer:
          'Any case with open exposure above 1.000.000 ₫ or requiring accounting book changes triggers Level-2 approval. In a household shop, only the owner confirms in 2 steps; in an SME, dual control requires two different approver names and the accountant can take part (the system compares the two names and does not verify two separate logins).',
        evidenceLabel: 'Governance rules',
        evidenceIds: ['Threshold 1.000.000 ₫', '2-level approval'],
        nextStep:
          'Suggested next step: verify gross refund amount against net exposure before Step-2 confirmation.',
      },
    ],
  },
  audiences: {
    title: 'Clear workspace scope and approval rules',
    lead: 'Owners and accountants share the same reconciliation screens; they differ in household confirmation, manual case closure (owner only), and SME approval requiring two different approver names where the accountant can take part. Only the VPBank RM role is restricted to aggregate totals.',
    roles: [
      {
        icon: 'store',
        title: 'Household business owner',
        scope: 'Full screens · 2-step owner confirmation',
        body: 'Uses the same reconciliation screens as the accountant. In a household shop, only the owner confirms — in 2 steps for cases above 1.000.000 ₫ or book changes — and only the owner can close a case manually.',
      },
      {
        icon: 'building',
        title: 'SME business director',
        scope: 'Full screens · two-name approval',
        body: 'Shares the reconciliation workspace with accounting and can close cases manually. Under SME dual control for cases above 1.000.000 ₫ or book changes, approval requires two different approver names and the accountant can take part; the system compares the two names and does not verify two separate logins.',
      },
      {
        icon: 'calculator',
        title: 'Accountant / Finance Ops',
        scope: 'Same screens · review & SME approval',
        body: 'Sees the same reconciliation screens, checks CSV files in the browser, and reviews adjustment drafts and audit logs. In a household shop, only the owner confirms; in an SME, the accountant can take part in the two-name approval; only the owner can close a case manually.',
      },
      {
        icon: 'landmark',
        title: 'VPBank RM (Bank view)',
        scope: 'Aggregate totals only',
        body: 'The only role limited in screen scope: sees aggregate cashflow health totals when the merchant enables sharing, with individual orders and internal audit logs blocked.',
      },
    ],
  },
  safety: {
    title: 'Built to control risk from the start',
    lead: 'DOSANA never moves money or posts to your ledger on its own. Approval controls, AI consent, and VPBank sharing limits are enforced at the server for signed-in sessions.',
    mascotAlt: 'Dosa mascot holding a shield to protect data',
    points: [
      {
        title: 'Advisory-only suggestions',
        body: 'Rules and AI only calculate, explain, and draft. The system never triggers refunds, ledger entries, or external claims automatically.',
      },
      {
        title: 'A person always approves',
        body: 'Exposures above 1.000.000 ₫ or book-changing actions require 2-level approval: in a household shop only the owner confirms in 2 steps; in an SME, dual control requires two different approver names (the system compares the two names and does not verify two separate logins).',
      },
      {
        title: 'Personal data removed from order data',
        body: 'Customer names, phone numbers, and bank account numbers are removed or masked from order data before API responses, logs, or AI prompts. Do not type personal data into chat.',
      },
      {
        title: 'Purpose-separated consent',
        body: 'Three independent switches cover in-browser CSV checks, AI explanations, and VPBank sharing. AI explanation and VPBank sharing consent are checked by the server for signed-in sessions.',
      },
    ],
  },
  faq: {
    title: 'Frequently asked questions',
    lead: 'Key details on how DOSANA handles approvals, on-time incoming funds, and privacy.',
    items: [
      {
        question: 'Does DOSANA automatically issue customer refunds or post accounting entries?',
        answer:
          'No. DOSANA reconciles your records, explains root causes, and drafts reference actions. Authorized people in your business always review and execute the final action.',
      },
      {
        question: 'Are recently delivered orders counted as lost revenue before the money arrives?',
        answer:
          'No. Orders still inside their contractual settlement window are grouped under In transit, excluded from losses, and locked against premature claims.',
      },
      {
        question: 'Is buyer personal data sent to the AI assistant?',
        answer:
          'Customer names, phone numbers, and bank account numbers are removed or masked from order data before API responses, logs, or AI prompts. You should still avoid typing personal data directly into chat.',
      },
      {
        question: 'Can a VPBank Relationship Manager inspect individual orders?',
        answer:
          'No. With merchant consent, the VPBank RM role only sees aggregate cashflow health summaries. Order-level details and internal audit logs are blocked by the server for signed-in sessions.',
      },
      {
        question: 'How can I explore the different workspace roles?',
        answer:
          'Click Sign in at the top or bottom of this page, choose any of the four roles (Household Owner, SME Director, Accountant, or VPBank RM), and sign in to open that workspace.',
      },
    ],
  },
  closing: {
    title: 'Ready to inspect your multi-channel cashflow?',
    body: 'Choose a workspace role and sign in to open the matching reconciliation view.',
    cta: 'Sign in to DOSANA',
  },
  footer: {
    ecosystemNote: 'A Hack4Biz 2026 project',
    disclosure:
      'DOSANA is strictly advisory-only and provides reference drafts. Figures shown on this overview are illustrative examples.',
    navHeading: 'On this page',
    accessHeading: 'Workspace access',
  },
}

export function getLandingCopy(locale: Locale): LandingCopy {
  return locale === 'en' ? EN_COPY : VI_COPY
}
