import type { DashboardChannelSummary } from './types.ts'

// SC-5: chấm kênh thu tiền theo BRD mục 11.1 (P-13, P-14) và phương án VPBank (P-11, mục 11.2–11.3).
// Luật chấm; AI chỉ giải thích. Tiêu chí thiếu bằng chứng không được điền số.

export type CriterionKey =
  | 'contract_fee'
  | 'effective_fee'
  | 'settlement_speed'
  | 'match_rate'
  | 'exposure'
  | 'ageing'
  | 'dependency'

export interface ChannelScoringConfig {
  version: string
  weights: Record<CriterionKey, number>
  minSwitchGap: number
  /** Ngưỡng quy đổi về thang 0–100 (phương pháp nhóm, GA-17). */
  scale: {
    feeRateAtZero: number
    settlementDaysAtZero: number
    matchRateAtZero: number
    exposureRatioAtZero: number
  }
}

export const CHANNEL_SCORING_CONFIG: ChannelScoringConfig = {
  version: 'P-13/P-14 · 15/12/2026',
  weights: {
    contract_fee: 15,
    effective_fee: 15,
    settlement_speed: 20,
    match_rate: 20,
    exposure: 15,
    ageing: 5,
    dependency: 10,
  },
  minSwitchGap: 10,
  scale: {
    feeRateAtZero: 0.04,
    settlementDaysAtZero: 7,
    matchRateAtZero: 0.8,
    exposureRatioAtZero: 0.05,
  },
}

export const CRITERION_LABEL: Record<CriterionKey, string> = {
  contract_fee: 'Phí so với hợp đồng',
  effective_fee: 'Phí hiệu dụng',
  settlement_speed: 'Tốc độ tiền về',
  match_rate: 'Tỷ lệ khớp',
  exposure: 'Tiền đang rủi ro',
  ageing: 'Tuổi nợ',
  dependency: 'Phụ thuộc bên thứ ba',
}

export interface CriterionScore {
  key: CriterionKey
  weight: number
  /** null = chưa đủ bằng chứng */
  score: number | null
  evidence: string
}

export type ChannelVerdict = 'keep' | 'switch' | 'add' | 'drop'

export const VERDICT_LABEL: Record<ChannelVerdict, string> = {
  keep: 'Giữ',
  switch: 'Đổi nhà cung cấp',
  add: 'Thêm kênh',
  drop: 'Bỏ kênh',
}

export interface VpbankFeeQuote {
  service: 'EcomPay' | 'MerchantQR' | 'POS/SmartPOS'
  feeText: string
  /** Phí hiệu dụng ước tính trên giá trị đơn bình quân; null nếu không quy đổi được. */
  effectiveRate: number | null
  settlementText: string
  condition: string
  benefit: string
  source: string
}

export interface VpbankAlternative {
  quote: VpbankFeeQuote
  /** Điểm phí hiệu dụng của VPBank trên cùng thang; so được vì cả hai phía có bằng chứng. */
  feeScore: number | null
  comparableCriteria: CriterionKey[]
  comparisonText: string
}

export interface ChannelAdvice {
  channelCode: string
  flow: 'gateway' | 'counter' | 'transfer' | 'marketplace'
  criteria: CriterionScore[]
  totalScore: number
  evidenceWeight: number
  verdict: ChannelVerdict
  reason: string
  vpbank: VpbankAlternative | null
  orderLevelNote: string | null
}

export const VPBANK_FEE_SOURCE =
  'Biểu phí VPBank công bố, hiệu lực 01/08/2026, chưa VAT (S-20)'

const MARKETPLACE = new Set(['SHOPEE', 'TIKTOK', 'LAZADA', 'GRAB', 'SFOOD', 'COD'])
const TRANSFER = new Set(['QR', 'VIETQR', 'BANK', 'TRANSFER'])

export function channelFlow(code: string): ChannelAdvice['flow'] {
  const c = code.toUpperCase()
  if (MARKETPLACE.has(c)) return 'marketplace'
  if (TRANSFER.has(c)) return 'transfer'
  if (c === 'POS') return 'counter'
  return 'gateway'
}

const clamp100 = (n: number) => Math.round(Math.max(0, Math.min(100, n)))
const pct = (n: number) =>
  `${(n * 100).toLocaleString('vi-VN', { maximumFractionDigits: 2 })}%`

function vpbankQuote(flow: ChannelAdvice['flow'], avgOrderVnd: number | null): VpbankFeeQuote | null {
  switch (flow) {
    case 'gateway':
      return {
        service: 'EcomPay',
        feeText: 'Thẻ ghi nợ nội địa 0,7% + 1.500đ/giao dịch',
        effectiveRate: avgOrderVnd ? 0.007 + 1500 / avgOrderVnd : null,
        settlementText: 'Cần VPBank xác nhận',
        condition: 'Áp dụng cho thẻ nội địa; phí ví và thẻ quốc tế khác mức này',
        benefit: 'Tiền về tài khoản VPBank: đọc sao kê trực tiếp và tự khớp từng đơn',
        source: VPBANK_FEE_SOURCE,
      }
    case 'counter':
      return {
        service: 'POS/SmartPOS',
        feeText: 'Thẻ ghi nợ nội địa 0,7%; thuê SmartPOS 200.000đ/tháng (miễn từ 60 triệu đồng/tháng)',
        effectiveRate: 0.007,
        settlementText: 'Cần VPBank xác nhận',
        condition: 'Chưa gồm phí thuê máy khi doanh số dưới ngưỡng miễn',
        benefit: 'VPBank là bên chấp nhận thẻ, tự xử lý tranh chấp thẻ',
        source: VPBANK_FEE_SOURCE,
      }
    case 'transfer':
      return {
        service: 'MerchantQR',
        feeText: 'VietQR Pay 0,3%; VietQR Global 0,6%',
        effectiveRate: 0.003,
        settlementText: 'Cần VPBank xác nhận',
        condition: 'Ưu đãi 0% đã hết hạn 26/11/2026, không dùng',
        benefit: 'QR động theo đơn giúp tự đối soát, không phải dò sao kê',
        source: VPBANK_FEE_SOURCE,
      }
    case 'marketplace':
      return null
  }
}

export function scoreChannels(
  channels: readonly DashboardChannelSummary[],
  config: ChannelScoringConfig = CHANNEL_SCORING_CONFIG,
): ChannelAdvice[] {
  const totalGross = channels.reduce((s, c) => s + c.gross_vnd, 0)
  const { weights, scale } = config
  const feeScore = (rate: number) => clamp100(100 * (1 - rate / scale.feeRateAtZero))

  return channels.map((ch) => {
    const flow = channelFlow(ch.channel_code)
    const exposureRatio = ch.gross_vnd > 0 ? ch.open_exposure_vnd / ch.gross_vnd : null
    const share = totalGross > 0 ? ch.gross_vnd / totalGross : null

    const criteria: CriterionScore[] = [
      { key: 'contract_fee', weight: weights.contract_fee, score: null, evidence: 'Chưa đủ bằng chứng: chưa có biểu phí hợp đồng của kênh trong dữ liệu' },
      ch.effective_fee_rate === null
        ? { key: 'effective_fee', weight: weights.effective_fee, score: null, evidence: 'Chưa đủ bằng chứng: thiếu phí thực tế' }
        : { key: 'effective_fee', weight: weights.effective_fee, score: feeScore(ch.effective_fee_rate), evidence: `Phí thực tế ${pct(ch.effective_fee_rate)} giá trị khách trả` },
      ch.avg_settlement_days === null
        ? { key: 'settlement_speed', weight: weights.settlement_speed, score: null, evidence: 'Chưa đủ bằng chứng: thiếu ngày tiền về' }
        : { key: 'settlement_speed', weight: weights.settlement_speed, score: clamp100(100 * (1 - ch.avg_settlement_days / scale.settlementDaysAtZero)), evidence: `Tiền về sau ${ch.avg_settlement_days.toLocaleString('vi-VN')} ngày bình quân` },
      { key: 'match_rate', weight: weights.match_rate, score: clamp100((100 * (ch.match_rate - scale.matchRateAtZero)) / (1 - scale.matchRateAtZero)), evidence: `Khớp đủ ${pct(ch.match_rate)} số đơn` },
      exposureRatio === null
        ? { key: 'exposure', weight: weights.exposure, score: null, evidence: 'Chưa đủ bằng chứng: kênh chưa có doanh thu' }
        : { key: 'exposure', weight: weights.exposure, score: clamp100(100 * (1 - exposureRatio / scale.exposureRatioAtZero)), evidence: `Đang rủi ro ${pct(exposureRatio)} doanh thu kênh (${ch.open_discrepancies} khoản)` },
      { key: 'ageing', weight: weights.ageing, score: null, evidence: 'Chưa đủ bằng chứng: tuổi nợ mới có ở cấp cửa hàng, chưa tách theo kênh' },
      share === null
        ? { key: 'dependency', weight: weights.dependency, score: null, evidence: 'Chưa đủ bằng chứng' }
        : { key: 'dependency', weight: weights.dependency, score: clamp100(100 * (1 - share)), evidence: `Chiếm ${pct(share)} doanh thu cửa hàng` },
    ]

    const scored = criteria.filter((c) => c.score !== null)
    const evidenceWeight = scored.reduce((s, c) => s + c.weight, 0)
    const totalScore = evidenceWeight
      ? Math.round(scored.reduce((s, c) => s + c.weight * (c.score as number), 0) / evidenceWeight)
      : 0

    const avgOrder = ch.orders > 0 ? ch.gross_vnd / ch.orders : null
    const quote = vpbankQuote(flow, avgOrder)
    let vpbank: VpbankAlternative | null = null
    if (quote) {
      const vpFee = quote.effectiveRate === null ? null : feeScore(quote.effectiveRate)
      const comparable: CriterionKey[] =
        vpFee !== null && ch.effective_fee_rate !== null ? ['effective_fee'] : []
      const cheaper = quote.effectiveRate !== null && ch.effective_fee_rate !== null
        ? quote.effectiveRate < ch.effective_fee_rate
        : null
      vpbank = {
        quote,
        feeScore: vpFee,
        comparableCriteria: comparable,
        comparisonText:
          cheaper === null
            ? 'Chưa đủ bằng chứng để so phí.'
            : `Phí hiệu dụng ước tính ${pct(quote.effectiveRate as number)} so với ${pct(ch.effective_fee_rate as number)} hiện tại — ${cheaper ? 'thấp hơn' : 'cao hơn'}. Chỉ so được tiêu chí phí; tốc độ tiền về của VPBank chưa công bố nên bị loại khỏi phép so.`,
      }
    }

    let verdict: ChannelVerdict = 'keep'
    let reason: string
    const comparableCount = vpbank?.comparableCriteria.length ?? 0
    const feeGap = vpbank?.feeScore != null && ch.effective_fee_rate !== null
      ? vpbank.feeScore - feeScore(ch.effective_fee_rate)
      : 0
    if (flow === 'marketplace') {
      reason = 'Giữ kênh bán. Khiếu nại cấp đơn với sàn/hãng vận chuyển: ngân hàng chỉ hỗ trợ bằng chứng.'
    } else if (totalScore < 40 && exposureRatio !== null && exposureRatio > scale.exposureRatioAtZero) {
      verdict = 'drop'
      reason = `Điểm thấp (${totalScore}/100) và tiền đang rủi ro vượt ${pct(scale.exposureRatioAtZero)} doanh thu kênh.`
    } else if (ch.match_rate < 0.95 && flow !== 'gateway') {
      verdict = 'add'
      reason = `Tỷ lệ khớp ${pct(ch.match_rate)} thấp; thêm QR động theo đơn để tự đối soát.`
    } else if (comparableCount >= 2 && feeGap >= config.minSwitchGap) {
      verdict = 'switch'
      reason = `Phương án thay thế hơn ${feeGap} điểm trên các tiêu chí so được (ngưỡng ${config.minSwitchGap}).`
    } else {
      reason = comparableCount < 2 && vpbank
        ? 'Giữ cấu hình hiện tại. Chưa đủ bằng chứng để đổi: mới so được phí, thời gian tiền về của phương án thay thế chưa xác nhận.'
        : `Giữ: chênh lệch với phương án thay thế nhỏ hơn ${config.minSwitchGap} điểm.`
    }

    return {
      channelCode: ch.channel_code,
      flow,
      criteria,
      totalScore,
      evidenceWeight,
      verdict,
      reason,
      vpbank,
      orderLevelNote: flow === 'marketplace' ? 'Ngân hàng chỉ hỗ trợ bằng chứng cho khiếu nại cấp đơn.' : null,
    }
  })
}
