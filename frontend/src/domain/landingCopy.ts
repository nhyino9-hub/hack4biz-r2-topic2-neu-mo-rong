import { formatVnd } from './rootCauses.ts'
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

export type LandingSafetyIcon = 'advisory' | 'approval' | 'privacy' | 'consent'

export type LandingFeatureTone = 'mint' | 'danger' | 'warning'

export interface LandingFeatureTile {
  id: 'summary' | 'flow' | 'orders'
  span: 'full' | 'half'
  tone: LandingFeatureTone
  title: string
  body: string
  imageSrc: string
  imageAlt: string
  width: number
  height: number
}

export interface LandingNavLink {
  id: string
  label: string
}

export interface LandingChannelTile {
  code: string
  name: string
  painPoint: string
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
  sampleLabel: string
  orderCode: string
  channelCode: string
  channelName: string
  orderDate: string
  statusLabel: string
  grossLabel: string
  grossVnd: number
  totalDeductionsLabel: string
  totalDeductionsVnd: number
  expectedNetLabel: string
  expectedNetVnd: number
  actualReceivedLabel: string
  actualReceivedVnd: number
  discrepancyLabel: string
  discrepancyVnd: number
  causeSentence: string
  breakdownSummaryLabel: string
  deductions: readonly WorkedExampleDeduction[]
  formulaNote: string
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
  body: string
  permissions: readonly string[]
  restricted?: boolean
}

export interface LandingSafetyPoint {
  icon: LandingSafetyIcon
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
  features: {
    title: string
    sampleNote: string
    tiles: readonly LandingFeatureTile[]
  }
  problem: {
    title: string
    hubSubtitle: string
    channels: readonly LandingChannelTile[]
    statuses: readonly LandingStatusNote[]
  }
  workedExample: WorkedExampleData
  howItWorks: {
    title: string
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
  actualProcessingFeeVnd: 36_250,
  commissionVnd: 39_000,
  shippingVnd: 18_500,
  withholdingVnd: 9_750,
  totalDeductionsVnd: 83_500,
  expectedNetVnd: 566_500,
  actualReceivedVnd: 546_500,
  discrepancyVnd: 20_000,
} as const

const WORKED_FORMULA_NOTE = `${formatVnd(WORKED_EXAMPLE_NUMBERS.grossVnd)} − ${formatVnd(WORKED_EXAMPLE_NUMBERS.totalDeductionsVnd)} = ${formatVnd(WORKED_EXAMPLE_NUMBERS.expectedNetVnd)} · ${formatVnd(WORKED_EXAMPLE_NUMBERS.expectedNetVnd)} − ${formatVnd(WORKED_EXAMPLE_NUMBERS.actualReceivedVnd)} = ${formatVnd(WORKED_EXAMPLE_NUMBERS.discrepancyVnd)}`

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
  features: {
    title: 'Mở lên là thấy việc cần làm',
    sampleNote: 'Ảnh chụp từ ứng dụng với dữ liệu mẫu.',
    tiles: [
      {
        id: 'summary',
        span: 'full',
        tone: 'mint',
        title: 'Tóm tắt việc cần xử lý',
        body: 'Nguyên nhân, số tiền và nút vào thẳng đơn.',
        imageSrc: '/brand/feature-summary-vi.webp',
        imageAlt:
          'Ảnh chụp màn hình tóm tắt việc cần xử lý trên DOSANA hiển thị nguyên nhân lệch, số tiền và nút vào thẳng đơn',
        width: 1840,
        height: 860,
      },
      {
        id: 'flow',
        span: 'half',
        tone: 'danger',
        title: 'Nhìn là hiểu đường đi của tiền',
        body: 'Mỗi đơn lệch có một sơ đồ vẽ từ số liệu thật của đơn.',
        imageSrc: '/brand/feature-flow-vi.webp',
        imageAlt:
          'Ảnh chụp sơ đồ dòng tiền của một đơn lệch trên DOSANA vẽ từ số liệu thật của đơn',
        width: 1400,
        height: 1000,
      },
      {
        id: 'orders',
        span: 'half',
        tone: 'warning',
        title: 'Màu nào, việc đó',
        body: 'Đỏ: hoàn khách. Cam: truy thu. Xanh: đang về hoặc sửa sổ.',
        imageSrc: '/brand/feature-orders-vi.webp',
        imageAlt:
          'Màn Việc cần làm: tổng tiền hoàn khách màu đỏ, truy thu màu cam, đang về màu xanh dương, bên dưới là từng đơn cần xử lý',
        width: 1400,
        height: 1000,
      },
    ],
  },
  problem: {
    title: 'Tiền từ nhiều kênh về khác nhau',
    hubSubtitle: 'Đối soát theo hợp đồng',
    channels: [
      {
        code: 'SHOPEE',
        name: 'Shopee & ShopeeFood',
        painPoint: 'Phí khác hợp đồng, thiếu phí ship',
      },
      {
        code: 'TIKTOK',
        name: 'TikTok Shop',
        painPoint: 'Phí đổi theo kỳ, lệch khoản hoàn',
      },
      {
        code: 'LAZADA',
        name: 'Lazada',
        painPoint: 'Phí nhiều dòng, khoản hoàn khó khớp',
      },
      {
        code: 'GRAB',
        name: 'Grab',
        painPoint: 'Phí dịch vụ, đơn hoàn lệch sổ',
      },
      {
        code: 'WEB',
        name: 'Website',
        painPoint: 'Trừ hai lần, báo có thiếu mã',
      },
      {
        code: 'POS',
        name: 'POS tại quầy',
        painPoint: 'POS báo xong nhưng tiền chưa về',
      },
      {
        code: 'COD',
        name: 'Thu hộ COD',
        painPoint: 'Thu hộ xong nhưng quá hạn nộp',
      },
    ],
    statuses: [
      {
        kind: 'overpaid',
        label: 'Thu thừa của khách',
        detail: 'Ưu tiên cao nhất để kiểm tra và hoàn kịp thời.',
      },
      {
        kind: 'underpaid',
        label: 'Chưa nhận đủ / Quá hạn',
        detail: 'Chỉ rõ nguyên nhân và số tiền lệch theo hợp đồng.',
      },
      {
        kind: 'in_transit',
        label: 'Đang về đúng hạn',
        detail: 'Không tính thất thoát và khóa tạo khiếu nại sớm.',
      },
    ],
  },
  workedExample: {
    sectionTitle: 'Một đơn hàng đối soát ra sao',
    sampleLabel: 'Ví dụ minh họa',
    orderCode: 'ORD-M-1042',
    channelCode: 'SHOPEE',
    channelName: 'Shopee',
    orderDate: '18/11/2026',
    statusLabel: 'Chưa nhận đủ',
    grossLabel: 'Khách trả',
    grossVnd: WORKED_EXAMPLE_NUMBERS.grossVnd,
    totalDeductionsLabel: 'Trừ phí theo hợp đồng',
    totalDeductionsVnd: WORKED_EXAMPLE_NUMBERS.totalDeductionsVnd,
    expectedNetLabel: 'Đáng lẽ nhận',
    expectedNetVnd: WORKED_EXAMPLE_NUMBERS.expectedNetVnd,
    actualReceivedLabel: 'Thực nhận',
    actualReceivedVnd: WORKED_EXAMPLE_NUMBERS.actualReceivedVnd,
    discrepancyLabel: 'Thiếu',
    discrepancyVnd: WORKED_EXAMPLE_NUMBERS.discrepancyVnd,
    causeSentence: `Nguyên nhân: sàn trừ phí thanh toán ${formatVnd(WORKED_EXAMPLE_NUMBERS.actualProcessingFeeVnd)} thay vì ${formatVnd(WORKED_EXAMPLE_NUMBERS.processingFeeVnd)} theo hợp đồng.`,
    breakdownSummaryLabel: 'Xem chi tiết khấu trừ theo hợp đồng',
    deductions: [
      {
        label: 'Phí thanh toán (2,5%)',
        amountVnd: WORKED_EXAMPLE_NUMBERS.processingFeeVnd,
      },
      {
        label: 'Hoa hồng sàn (6%)',
        amountVnd: WORKED_EXAMPLE_NUMBERS.commissionVnd,
      },
      {
        label: 'Phí vận chuyển người bán chịu',
        amountVnd: WORKED_EXAMPLE_NUMBERS.shippingVnd,
      },
      {
        label: 'Thuế khấu trừ tại nguồn (1,5%)',
        amountVnd: WORKED_EXAMPLE_NUMBERS.withholdingVnd,
      },
    ],
    formulaNote: WORKED_FORMULA_NOTE,
  },
  howItWorks: {
    title: 'Đối soát gọn trong bốn bước',
    steps: [
      {
        mood: 'greet',
        title: 'Kiểm tra tệp CSV',
        body: 'Kiểm tra cột và định dạng CSV đơn hàng ngay trên trình duyệt.',
      },
      {
        mood: 'analyze',
        title: 'Đối soát số nguyên đồng',
        body: 'Khớp hợp đồng ngày đơn, gom 20 nguyên nhân, tách tiền đang về.',
      },
      {
        mood: 'suggest',
        title: 'Giải thích và tạo nháp',
        body: 'Ưu tiên thu thừa, đính mã chứng từ, soạn sẵn nháp tra soát.',
      },
      {
        mood: 'done',
        title: 'Duyệt và lưu nhật ký',
        body: 'Trên 1.000.000 ₫ hoặc đổi sổ cần duyệt 2 cấp, lưu nhật ký.',
      },
    ],
  },
  assistant: {
    title: 'Hỏi trợ lý về từng đơn lệch',
    lead: 'Hỏi song ngữ về đơn lệch đã che dữ liệu cá nhân, kèm mã chứng từ.',
    sampleLabel: 'Câu hỏi & trả lời mẫu',
    promptGroupLabel: 'Chọn một câu hỏi mẫu để xem cách trả lời',
    userLabel: 'Câu hỏi mẫu',
    assistantLabel: 'Trả lời mẫu từ DOSANA AI',
    advisoryDisclaimer:
      'Chỉ đề xuất tham khảo — AI không tự hoàn tiền, ghi sổ hay gửi khiếu nại; không nhập dữ liệu cá nhân vào chat.',
    samples: [
      {
        id: 'fee-gap',
        buttonLabel: 'Vì sao đơn lệch phí?',
        question: `Vì sao đơn mẫu ORD-M-1042 bị lệch ${formatVnd(WORKED_EXAMPLE_NUMBERS.discrepancyVnd)}?`,
        answer: `Đơn ORD-M-1042 đáng lẽ nhận ${formatVnd(WORKED_EXAMPLE_NUMBERS.expectedNetVnd)} nhưng chỉ về ${formatVnd(WORKED_EXAMPLE_NUMBERS.actualReceivedVnd)}. Sàn trừ phí thanh toán ${formatVnd(WORKED_EXAMPLE_NUMBERS.actualProcessingFeeVnd)} thay vì ${formatVnd(WORKED_EXAMPLE_NUMBERS.processingFeeVnd)} theo hợp đồng.`,
        evidenceLabel: 'Chứng từ tham chiếu mẫu',
        evidenceIds: ['OMS-M-1042', 'SET-M-1042', 'BNK-M-1042'],
        nextStep:
          'Đề xuất: kiểm tra bản nháp tra soát phí và xác nhận duyệt 1 cấp.',
      },
      {
        id: 'in-transit',
        buttonLabel: 'Đơn đang về có đòi không?',
        question:
          'Đơn mới giao xong nhưng chưa thấy tiền về tài khoản có cần gửi khiếu nại không?',
        answer:
          'Chưa cần khiếu nại nếu còn hạn tiền về theo hợp đồng. DOSANA xếp nhóm Đang về, không tính thất thoát và tạm khóa nháp khiếu nại.',
        evidenceLabel: 'Căn cứ kiểm soát',
        evidenceIds: [
          'Hạn tiền về theo hợp đồng',
          'Khóa khiếu nại khi đang về',
        ],
        nextStep:
          'Đề xuất: theo dõi đến ngày hẹn về; quá hạn mới chuyển nhóm cần xử lý.',
      },
      {
        id: 'approval-rule',
        buttonLabel: 'Khi nào cần duyệt 2 cấp?',
        question:
          'Khoản thu thừa của khách hoặc đơn lệch trên 1.000.000 ₫ cần duyệt thế nào?',
        answer:
          'Lệch trên 1.000.000 ₫ hoặc đổi sổ cần duyệt 2 cấp. Hộ kinh doanh: chủ hộ xác nhận 2 bước; SME: cần hai tên người duyệt khác nhau.',
        evidenceLabel: 'Quy tắc áp dụng',
        evidenceIds: ['Ngưỡng 1.000.000 ₫', 'Duyệt 2 cấp'],
        nextStep:
          'Đề xuất: kiểm tra số tiền hoàn gộp so với chênh lệch ròng trước bước 2.',
      },
    ],
  },
  audiences: {
    title: 'Bốn vai trò, quyền hạn rõ ràng',
    roles: [
      {
        icon: 'store',
        title: 'Chủ hộ kinh doanh (HKD)',
        body: 'Quản lý toàn bộ đối soát; tự xác nhận 2 bước khi cần.',
        permissions: ['Xem mọi màn hình', 'Xác nhận 2 bước', 'Đóng hồ sơ'],
      },
      {
        icon: 'building',
        title: 'Giám đốc doanh nghiệp SME',
        body: 'Cần hai người duyệt khác tên khi lệch trên 1.000.000 ₫ hoặc đổi sổ.',
        permissions: ['Xem mọi màn hình', 'Duyệt hai tên', 'Đóng hồ sơ'],
      },
      {
        icon: 'calculator',
        title: 'Kế toán viên / Kế toán trưởng',
        body: 'Kiểm tra CSV, rà soát nháp bút toán và tham gia duyệt tại SME.',
        permissions: [
          'Xem mọi màn hình',
          'Kiểm tra CSV',
          'Tham gia duyệt SME',
        ],
      },
      {
        icon: 'landmark',
        title: 'Chuyên viên QHKH VPBank (RM)',
        body: 'Chỉ xem dòng tiền tổng hợp khi cửa hàng bật chia sẻ.',
        permissions: ['Chỉ số tổng hợp', 'Không xem từng đơn'],
        restricted: true,
      },
    ],
  },
  safety: {
    title: 'Kiểm soát rủi ro ngay từ đầu',
    lead: 'DOSANA không tự chuyển tiền hay sửa sổ; quyền duyệt và chia sẻ khóa ở máy chủ.',
    mascotAlt: 'Linh vật Dosa cầm khiên bảo vệ dữ liệu',
    points: [
      {
        icon: 'advisory',
        title: 'Chỉ đề xuất, không tự thực thi',
        body: 'AI chỉ giải thích và tạo nháp; không tự hoàn tiền hay ghi sổ.',
      },
      {
        icon: 'approval',
        title: 'Người duyệt mọi quyết định',
        body: 'Trên 1.000.000 ₫, đổi sổ: chủ hộ 2 bước; SME 2 tên khác nhau.',
      },
      {
        icon: 'privacy',
        title: 'Che dữ liệu cá nhân trong đơn',
        body: 'Tên, số điện thoại và số tài khoản được che trước API và AI.',
      },
      {
        icon: 'consent',
        title: 'Ba công tắc đồng ý tách biệt',
        body: 'Bật tắt riêng kiểm tra CSV, AI giải thích và chia sẻ VPBank.',
      },
    ],
  },
  faq: {
    title: 'Câu hỏi thường gặp',
    items: [
      {
        question:
          'DOSANA có tự động hoàn tiền cho khách hoặc tự ghi sổ kế toán không?',
        answer:
          'Không. DOSANA chỉ đối soát dữ liệu, chỉ ra nguyên nhân chênh lệch và soạn sẵn bản nháp tham khảo. Mọi quyết định hoàn tiền, tra soát hay ghi sổ đều do người có quyền trong cửa hàng tự thực hiện. Ở SME, hệ thống đối chiếu hai tên người duyệt khác nhau, chưa xác minh hai tài khoản đăng nhập riêng.',
      },
      {
        question:
          'Đơn hàng mới giao xong chưa thấy tiền về có bị báo là thất thoát không?',
        answer:
          'Không. Các đơn còn trong thời hạn tiền về theo hợp đồng được xếp riêng vào nhóm Đang về. Hệ thống không tính vào thất thoát và khóa tạo khiếu nại để tránh đòi nhầm đối tác.',
      },
      {
        question: 'Thông tin cá nhân của khách mua hàng có bị gửi cho AI không?',
        answer:
          'Tên khách hàng, số điện thoại và số tài khoản ngân hàng trong dữ liệu đơn hàng được loại bỏ hoặc che trước khi đưa vào ngữ cảnh AI, trả API hay ghi nhật ký. Tuy nhiên, bạn không nên tự nhập thông tin cá nhân vào khung chat.',
      },
      {
        question:
          'Chuyên viên VPBank có xem được chi tiết từng đơn hàng của cửa hàng không?',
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
  features: {
    title: 'Open it and see what needs doing',
    sampleNote: 'Screenshots from the app with sample data.',
    tiles: [
      {
        id: 'summary',
        span: 'full',
        tone: 'mint',
        title: 'A summary of what needs action',
        body: 'Cause, amount and a button straight to the order.',
        imageSrc: '/brand/feature-summary-en.webp',
        imageAlt:
          'Screenshot of the DOSANA action summary showing discrepancy causes, amounts, and buttons to open each order',
        width: 1840,
        height: 860,
      },
      {
        id: 'flow',
        span: 'half',
        tone: 'danger',
        title: 'See where the money went',
        body: 'Every mismatched order gets a diagram drawn from its own figures.',
        imageSrc: '/brand/feature-flow-en.webp',
        imageAlt:
          'Screenshot of a mismatched order money-flow diagram in DOSANA drawn from the order figures',
        width: 1400,
        height: 1000,
      },
      {
        id: 'orders',
        span: 'half',
        tone: 'warning',
        title: 'Colour tells you what to do',
        body: 'Red: refund. Amber: to recover. Blue: incoming or a book fix.',
        imageSrc: '/brand/feature-orders-en.webp',
        imageAlt:
          'Action queue: customer refunds in red, money to recover in amber, payouts in transit in blue, with each order to handle below',
        width: 1400,
        height: 1000,
      },
    ],
  },
  problem: {
    title: 'Sales revenue arrives differently across channels',
    hubSubtitle: 'Contract reconciliation',
    channels: [
      {
        code: 'SHOPEE',
        name: 'Shopee & ShopeeFood',
        painPoint: 'Fees differ from contract or shipping omitted',
      },
      {
        code: 'TIKTOK',
        name: 'TikTok Shop',
        painPoint: 'Period fee shifts and return deductions',
      },
      {
        code: 'LAZADA',
        name: 'Lazada',
        painPoint: 'Multi-line period fees and return deductions',
      },
      {
        code: 'GRAB',
        name: 'Grab',
        painPoint: 'Service fees and refunds miss store books',
      },
      {
        code: 'WEB',
        name: 'Website',
        painPoint: 'Double charges or credits missing order ID',
      },
      {
        code: 'POS',
        name: 'In-store POS',
        painPoint: 'Terminal shows paid but no bank credit',
      },
      {
        code: 'COD',
        name: 'Cash on delivery (COD)',
        painPoint: 'Cash collected but not remitted by due date',
      },
    ],
    statuses: [
      {
        kind: 'overpaid',
        label: 'Customer overpaid',
        detail: 'Ranked top priority so your team can prepare refunds quickly.',
      },
      {
        kind: 'underpaid',
        label: 'Shortpaid / Overdue',
        detail:
          'Shows the exact root cause and shortfall under the active contract.',
      },
      {
        kind: 'in_transit',
        label: 'In transit on time',
        detail: 'Excluded from losses with claims locked until overdue.',
      },
    ],
  },
  workedExample: {
    sectionTitle: 'How one order reconciles in whole đồng',
    sampleLabel: 'Illustrative example',
    orderCode: 'ORD-M-1042',
    channelCode: 'SHOPEE',
    channelName: 'Shopee',
    orderDate: '18/11/2026',
    statusLabel: 'Shortpaid',
    grossLabel: 'Customer paid',
    grossVnd: WORKED_EXAMPLE_NUMBERS.grossVnd,
    totalDeductionsLabel: 'Contractual fees',
    totalDeductionsVnd: WORKED_EXAMPLE_NUMBERS.totalDeductionsVnd,
    expectedNetLabel: 'Expected net',
    expectedNetVnd: WORKED_EXAMPLE_NUMBERS.expectedNetVnd,
    actualReceivedLabel: 'Actual received',
    actualReceivedVnd: WORKED_EXAMPLE_NUMBERS.actualReceivedVnd,
    discrepancyLabel: 'Short by',
    discrepancyVnd: WORKED_EXAMPLE_NUMBERS.discrepancyVnd,
    causeSentence: `Cause: the platform charged ${formatVnd(WORKED_EXAMPLE_NUMBERS.actualProcessingFeeVnd)} in processing fees instead of ${formatVnd(WORKED_EXAMPLE_NUMBERS.processingFeeVnd)} under contract.`,
    breakdownSummaryLabel: 'View full contractual fee breakdown',
    deductions: [
      {
        label: 'Processing fee (2.5%)',
        amountVnd: WORKED_EXAMPLE_NUMBERS.processingFeeVnd,
      },
      {
        label: 'Platform commission (6%)',
        amountVnd: WORKED_EXAMPLE_NUMBERS.commissionVnd,
      },
      {
        label: 'Merchant-borne shipping',
        amountVnd: WORKED_EXAMPLE_NUMBERS.shippingVnd,
      },
      {
        label: 'Withholding tax (1.5%)',
        amountVnd: WORKED_EXAMPLE_NUMBERS.withholdingVnd,
      },
    ],
    formulaNote: WORKED_FORMULA_NOTE,
  },
  howItWorks: {
    title: 'From CSV to approval in four steps',
    steps: [
      {
        mood: 'greet',
        title: 'Check CSV files',
        body: 'Validate order, marketplace, COD, and bank CSV files directly in the browser.',
      },
      {
        mood: 'analyze',
        title: 'Reconcile in whole đồng',
        body: 'Match active contracts, classify 20 root causes, and separate on-time incoming funds.',
      },
      {
        mood: 'suggest',
        title: 'Explain and draft actions',
        body: 'Flag customer overpayments first, attach evidence IDs, and draft reference claims.',
      },
      {
        mood: 'done',
        title: 'Approve and log',
        body: 'Discrepancies over 1.000.000 ₫ or book changes need 2-level approval and logging.',
      },
    ],
  },
  assistant: {
    title: 'Ask the assistant about any discrepancy',
    lead: 'Ask in Vietnamese or English about masked order discrepancies with linked evidence IDs.',
    sampleLabel: 'Sample question & answer',
    promptGroupLabel: 'Pick a sample question to preview the answer',
    userLabel: 'Sample question',
    assistantLabel: 'Sample reply from DOSANA AI',
    advisoryDisclaimer:
      'Advisory-only — AI never executes refunds, postings, or claims; do not enter personal data in chat.',
    samples: [
      {
        id: 'fee-gap',
        buttonLabel: 'Why is the fee off?',
        question: `Why does sample order ORD-M-1042 have a ${formatVnd(WORKED_EXAMPLE_NUMBERS.discrepancyVnd)} discrepancy?`,
        answer: `Order ORD-M-1042 expected ${formatVnd(WORKED_EXAMPLE_NUMBERS.expectedNetVnd)} net but received ${formatVnd(WORKED_EXAMPLE_NUMBERS.actualReceivedVnd)}. The platform charged ${formatVnd(WORKED_EXAMPLE_NUMBERS.actualProcessingFeeVnd)} for processing instead of ${formatVnd(WORKED_EXAMPLE_NUMBERS.processingFeeVnd)} under contract.`,
        evidenceLabel: 'Sample evidence IDs',
        evidenceIds: ['OMS-M-1042', 'SET-M-1042', 'BNK-M-1042'],
        nextStep:
          'Suggested next step: review the fee claim draft and confirm Level-1 approval.',
      },
      {
        id: 'in-transit',
        buttonLabel: 'Should I claim in-transit?',
        question:
          'An order was delivered recently and has not hit the bank yet. Should I file a claim?',
        answer:
          'Not while inside the contractual settlement window. DOSANA marks it In transit, excludes it from losses, and keeps claim drafts locked until overdue.',
        evidenceLabel: 'Control references',
        evidenceIds: [
          'Contractual settlement window',
          'Claim locked while in transit',
        ],
        nextStep:
          'Suggested next step: wait for the due date; overdue orders move to the overdue group at the next reconciliation run.',
      },
      {
        id: 'approval-rule',
        buttonLabel: 'When is 2-level needed?',
        question:
          'How are customer overpayments or exposures above 1.000.000 ₫ approved?',
        answer:
          'Exposure over 1.000.000 ₫ or book changes need 2-level approval. Sole owners confirm in 2 steps; SMEs require two different approver names.',
        evidenceLabel: 'Governance rules',
        evidenceIds: ['Threshold 1.000.000 ₫', '2-level approval'],
        nextStep:
          'Suggested next step: verify gross refund against net exposure before Step-2 confirmation.',
      },
    ],
  },
  audiences: {
    title: 'Four roles with clear permissions',
    roles: [
      {
        icon: 'store',
        title: 'Household business owner',
        body: 'Manages all reconciliation screens and confirms high-risk cases in 2 steps.',
        permissions: ['All screens', '2-step confirm', 'Manual close'],
      },
      {
        icon: 'building',
        title: 'SME business director',
        body: 'Cases over 1.000.000 ₫ or book changes need two differently named approvers.',
        permissions: ['All screens', 'Two-name approval', 'Manual close'],
      },
      {
        icon: 'calculator',
        title: 'Accountant / Finance Ops',
        body: 'Checks CSV files, reviews journal drafts, and joins two-name SME approvals.',
        permissions: ['All screens', 'CSV check', 'SME co-approval'],
      },
      {
        icon: 'landmark',
        title: 'VPBank RM (Bank view)',
        body: 'Sees aggregate cashflow totals only when sharing is enabled; no order details.',
        permissions: ['Aggregate totals only', 'No order details'],
        restricted: true,
      },
    ],
  },
  safety: {
    title: 'Built to control risk from the start',
    lead: 'DOSANA never moves money or edits books; approval and sharing limits are checked at the server.',
    mascotAlt: 'Dosa mascot holding a shield to protect data',
    points: [
      {
        icon: 'advisory',
        title: 'Advisory-only suggestions',
        body: 'AI only explains and drafts; it never executes refunds, postings, or claims.',
      },
      {
        icon: 'approval',
        title: 'A person always approves',
        body: 'Over 1.000.000 ₫, book changes: 2-step owner; SME needs two different approver names.',
      },
      {
        icon: 'privacy',
        title: 'Personal data masked in orders',
        body: 'Buyer names, phones, and bank numbers are masked before API, logs, or AI.',
      },
      {
        icon: 'consent',
        title: 'Three separate consent switches',
        body: 'Separate controls for CSV checks, AI explanations, and server-checked VPBank sharing.',
      },
    ],
  },
  faq: {
    title: 'Frequently asked questions',
    items: [
      {
        question:
          'Does DOSANA automatically issue customer refunds or post accounting entries?',
        answer:
          'No. DOSANA reconciles your records, explains root causes, and drafts reference actions. Authorized people in your business always review and execute the final action. For SMEs, the system compares two different approver names; it does not verify two separate logins.',
      },
      {
        question:
          'Are recently delivered orders counted as lost revenue before the money arrives?',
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
