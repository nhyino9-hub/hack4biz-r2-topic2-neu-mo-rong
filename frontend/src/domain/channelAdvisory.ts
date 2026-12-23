import { formatIsoDateToVn } from './approval.ts'
import { channelDisplayName } from './overviewMetrics.ts'
import { formatVnd } from './rootCauses.ts'
import type {
  ChannelAdvisoryCriterionKey,
  ChannelAdvisoryFlow,
  ChannelAdvisoryVerdict,
  ChannelFeeChange,
  ChannelTerminalRule,
  Locale,
  MerchantChannelAdvisory,
  VpbankFlowAlternative,
} from './types.ts'

export const ADVISORY_CRITERION_ORDER: readonly ChannelAdvisoryCriterionKey[] = [
  'fee_vs_contract',
  'effective_fee',
  'settlement_speed',
  'match_rate',
  'money_at_risk',
  'ageing',
  'concentration',
]

export function providerDisplayName(code: string, locale: Locale = 'vi'): string {
  switch (code.trim().toUpperCase()) {
    case 'MOMO':
      return 'MoMo'
    case 'ZALOPAY':
      return 'ZaloPay'
    case 'VNPAY':
      return 'VNPAY'
    case 'ONEPAY':
      return 'OnePay'
    case 'VIETQR':
      return 'VietQR'
    case 'BANK_TRANSFER':
      return locale === 'en' ? 'Bank transfer' : 'Chuyển khoản NH'
    case 'GHN':
      return 'GHN'
    case 'GHTK':
      return 'GHTK'
    case 'JNT':
      return 'J&T Express'
    case 'SHOPEE':
      return 'Shopee'
    case 'TIKTOK':
      return 'TikTok Shop'
    case 'LAZADA':
      return 'Lazada'
    case 'GRABFOOD':
      return 'GrabFood'
    case 'SHOPEEFOOD':
      return 'ShopeeFood'
    default:
      return code
  }
}

export function methodDisplayName(code: string, locale: Locale = 'vi'): string {
  switch (code.trim().toUpperCase()) {
    case 'EWALLET':
      return locale === 'en' ? 'E-wallet' : 'Ví điện tử'
    case 'QR_GATEWAY':
      return locale === 'en' ? 'QR gateway' : 'Cổng QR'
    case 'VIETQR':
      return 'VietQR'
    case 'TRANSFER':
      return locale === 'en' ? 'Transfer' : 'Chuyển khoản'
    case 'CARD':
      return locale === 'en' ? 'Card' : 'Thẻ'
    case 'COD':
      return 'COD'
    case 'ESCROW':
      return locale === 'en' ? 'Marketplace' : 'Sàn TMĐT'
    default:
      return code
  }
}

export function formatBpsPercent(bps: number, locale: Locale = 'vi'): string {
  const pct = bps / 100
  const maxFraction = bps % 100 === 0 ? 0 : bps % 10 === 0 ? 1 : 2
  const formatted = new Intl.NumberFormat(locale === 'en' ? 'en-US' : 'vi-VN', {
    minimumFractionDigits: 0,
    maximumFractionDigits: maxFraction,
  }).format(pct)
  return `${formatted}%`
}

export function isPriorityFlow(flow: ChannelAdvisoryFlow): boolean {
  return (
    flow.verdict !== 'keep' ||
    flow.fee_change !== null ||
    Boolean(flow.terminal_rule?.advise_against_rental)
  )
}

export function sortAdvisoryFlows(
  flows: readonly ChannelAdvisoryFlow[],
): ChannelAdvisoryFlow[] {
  return [...flows].sort((a, b) => {
    const aPri = isPriorityFlow(a) ? 0 : 1
    const bPri = isPriorityFlow(b) ? 0 : 1
    if (aPri !== bPri) return aPri - bPri

    const aNonKeep = a.verdict !== 'keep' ? 0 : 1
    const bNonKeep = b.verdict !== 'keep' ? 0 : 1
    if (aNonKeep !== bNonKeep) return aNonKeep - bNonKeep

    const aFee = a.fee_change !== null ? 0 : 1
    const bFee = b.fee_change !== null ? 0 : 1
    if (aFee !== bFee) return aFee - bFee

    const aTerm = a.terminal_rule?.advise_against_rental ? 0 : 1
    const bTerm = b.terminal_rule?.advise_against_rental ? 0 : 1
    if (aTerm !== bTerm) return aTerm - bTerm

    if (b.customer_payable_vnd !== a.customer_payable_vnd) {
      return b.customer_payable_vnd - a.customer_payable_vnd
    }
    return (
      a.channel_code.localeCompare(b.channel_code) ||
      a.provider_code.localeCompare(b.provider_code) ||
      a.method_code.localeCompare(b.method_code)
    )
  })
}

export function verdictLabel(
  verdict: ChannelAdvisoryVerdict,
  locale: Locale = 'vi',
): string {
  if (locale === 'en') {
    switch (verdict) {
      case 'keep':
        return 'Keep'
      case 'switch_provider':
        return 'Switch provider'
      case 'add_channel':
        return 'Add channel'
      case 'drop_channel':
        return 'Drop channel'
    }
  }
  switch (verdict) {
    case 'keep':
      return 'Giữ kênh'
    case 'switch_provider':
      return 'Đổi nhà cung cấp'
    case 'add_channel':
      return 'Thêm kênh'
    case 'drop_channel':
      return 'Bỏ kênh'
  }
}

export function criterionLabel(
  key: ChannelAdvisoryCriterionKey,
  locale: Locale = 'vi',
): string {
  if (locale === 'en') {
    switch (key) {
      case 'fee_vs_contract':
        return 'Fee vs contract'
      case 'effective_fee':
        return 'Effective fee'
      case 'settlement_speed':
        return 'Settlement speed'
      case 'match_rate':
        return 'Match rate'
      case 'money_at_risk':
        return 'Money at risk'
      case 'ageing':
        return 'Ageing'
      case 'concentration':
        return 'Concentration'
    }
  }
  switch (key) {
    case 'fee_vs_contract':
      return 'Phí so với hợp đồng'
    case 'effective_fee':
      return 'Phí hiệu dụng'
    case 'settlement_speed':
      return 'Tốc độ tiền về'
    case 'match_rate':
      return 'Tỷ lệ khớp'
    case 'money_at_risk':
      return 'Tiền đang rủi ro'
    case 'ageing':
      return 'Tuổi nợ'
    case 'concentration':
      return 'Mức tập trung'
  }
}

export function formatFeeChangeNote(
  feeChange: ChannelFeeChange,
  locale: Locale = 'vi',
): string {
  const oldPct = formatBpsPercent(feeChange.old_bps, locale)
  const newPct = formatBpsPercent(feeChange.new_bps, locale)
  const dateVn = formatIsoDateToVn(feeChange.effective_date)
  const rose = feeChange.new_bps > feeChange.old_bps
  if (locale === 'en') {
    return rose
      ? `Fee rose from ${oldPct} to ${newPct} on ${dateVn}`
      : `Fee dropped from ${oldPct} to ${newPct} on ${dateVn}`
  }
  return rose
    ? `Phí tăng từ ${oldPct} lên ${newPct} từ ${dateVn}`
    : `Phí giảm từ ${oldPct} xuống ${newPct} từ ${dateVn}`
}

export function formatCurrentFee(
  flow: ChannelAdvisoryFlow,
  locale: Locale = 'vi',
): string {
  if (flow.current_contract_bps !== null) {
    const low = formatBpsPercent(flow.current_contract_bps, locale)
    const base =
      flow.current_contract_max_bps !== null &&
      flow.current_contract_max_bps > flow.current_contract_bps
        ? locale === 'en'
          ? `${low} domestic, ${formatBpsPercent(flow.current_contract_max_bps, locale)} international`
          : `${low} nội địa, ${formatBpsPercent(flow.current_contract_max_bps, locale)} quốc tế`
        : low
    if (
      flow.current_contract_fixed_fee_vnd !== null &&
      flow.current_contract_fixed_fee_vnd > 0
    ) {
      const unit = locale === 'en' ? '/txn' : '/GD'
      return `${base} + ${formatVnd(flow.current_contract_fixed_fee_vnd)}${unit}`
    }
    return base
  }
  if (flow.effective_fee_bps !== null) {
    return formatBpsPercent(flow.effective_fee_bps, locale)
  }
  return locale === 'en' ? 'Missing evidence' : 'Chưa đủ bằng chứng'
}

export function formatTerminalRuleNote(
  rule: ChannelTerminalRule,
  locale: Locale = 'vi',
): string {
  const avg = formatVnd(rule.avg_monthly_volume_vnd)
  const threshold = formatVnd(rule.waiver_threshold_vnd)
  if (rule.advise_against_rental) {
    return locale === 'en'
      ? `Hold off renting a POS terminal: average counter card volume is ${avg}/month, below the ${threshold}/month fee-waiver threshold.`
      : `Chưa nên thuê máy POS lúc này: doanh số thẻ tại quầy bình quân ${avg}/tháng, dưới ngưỡng miễn phí thuê ${threshold}/tháng.`
  }
  return locale === 'en'
    ? `Counter card volume averages ${avg}/month (meets the ${threshold}/month terminal waiver threshold).`
    : `Doanh số thẻ tại quầy bình quân ${avg}/tháng (đạt ngưỡng miễn phí thuê máy ${threshold}/tháng).`
}

function switchFeeNote(
  flow: ChannelAdvisoryFlow,
  altName: string,
  locale: Locale,
): string {
  const now = flow.current_contract_bps
  const next = flow.suggested_provider_bps
  if (now === null || next === null || now === next) return ''
  const [nextPct, nowPct] = [next, now].map((b) => formatBpsPercent(b, locale))
  if (locale === 'en') {
    return ` ${altName}'s fee is ${next > now ? 'higher' : 'lower'}: ${nextPct} vs ${nowPct}.`
  }
  return ` Phí ${altName} ${next > now ? 'cao' : 'thấp'} hơn: ${nextPct} so với ${nowPct}.`
}

export function formatFlowReason(
  flow: ChannelAdvisoryFlow,
  locale: Locale = 'vi',
): string {
  const altName = flow.suggested_provider_code
    ? providerDisplayName(flow.suggested_provider_code, locale)
    : flow.comparison_provider_code
      ? providerDisplayName(flow.comparison_provider_code, locale)
      : ''
  const gap = flow.score_gap ?? 0

  if (locale === 'en') {
    switch (flow.reason_code) {
      case 'SWITCH_HIGHER_SCORING_PROVIDER':
        return `${altName} scores ${gap} points higher on the same channel and method.${switchFeeNote(flow, altName, locale)}`
      case 'DROP_HIGH_RISK_LOW_SCORE':
        return `Low score (${flow.score ?? 0}/100) with ${formatVnd(flow.at_risk_exposure_vnd)} at risk relative to volume.`
      case 'ADD_DYNAMIC_QR_FOR_UNMATCHED_TRANSFERS':
        return 'Unmatched bank transfers detected; add order-linked dynamic QR to reconcile incoming credits automatically.'
      case 'KEEP_MISSING_CONTRACT_EVIDENCE':
        return 'Keep for now because contract fee terms are unavailable (missing evidence).'
      case 'KEEP_ALL_IN_TRANSIT':
        return 'Keep for now: every order is still in transit, so there is nothing to judge yet.'
      case 'KEEP_THIN_EVIDENCE':
        return `Keep for now: evidence is too thin (${flow.orders} ${flow.orders === 1 ? 'order' : 'orders'}, fewer than 3 needed for comparison).`
      case 'KEEP_ALT_EVIDENCE_THIN':
        return 'Keep for now: the contracted peer provider has fewer than 3 orders, so evidence is too thin to switch.'
      case 'KEEP_BEST_OR_WITHIN_THRESHOLD':
        return altName && gap > 0
          ? `Keep current provider: ${altName} leads by only ${gap} points (below the 10-point switch threshold).`
          : 'Keep current provider: top-scoring contracted option on this channel and method.'
      default:
        return 'Keep current flow: no other active contracted provider on this channel and method.'
    }
  }

  switch (flow.reason_code) {
    case 'SWITCH_HIGHER_SCORING_PROVIDER':
      return `${altName} cao hơn ${gap} điểm trên cùng kênh và phương thức.${switchFeeNote(flow, altName, locale)}`
    case 'DROP_HIGH_RISK_LOW_SCORE':
      return `Điểm thấp (${flow.score ?? 0}/100) với ${formatVnd(flow.at_risk_exposure_vnd)} tiền đang rủi ro cao so với doanh số.`
    case 'ADD_DYNAMIC_QR_FOR_UNMATCHED_TRANSFERS':
      return 'Có chuyển khoản thiếu mã đơn; nên bổ sung QR động gắn mã đơn để tự động khớp báo có.'
    case 'KEEP_MISSING_CONTRACT_EVIDENCE':
      return 'Tạm giữ kênh do chưa nạp được bảng hợp đồng phí (chưa đủ bằng chứng).'
    case 'KEEP_ALL_IN_TRANSIT':
      return 'Tạm giữ kênh: mọi đơn vẫn đang chờ tiền về trong hạn nên chưa đủ căn cứ đánh giá.'
    case 'KEEP_THIN_EVIDENCE':
      return `Tạm giữ kênh do bằng chứng còn mỏng (${flow.orders} đơn, cần tối thiểu 3 đơn mỗi phía để so sánh).`
    case 'KEEP_ALT_EVIDENCE_THIN':
      return 'Tạm giữ kênh do nhà cung cấp cùng hợp đồng chưa đủ 3 đơn để so sánh đổi kênh.'
    case 'KEEP_BEST_OR_WITHIN_THRESHOLD':
      return altName && gap > 0
        ? `Giữ nhà cung cấp hiện tại: ${altName} chỉ cao hơn ${gap} điểm (chưa đạt ngưỡng 10 điểm để đổi).`
        : 'Giữ nhà cung cấp hiện tại: đang đạt điểm cao nhất trong các hợp đồng cùng kênh và phương thức.'
    default:
      return 'Giữ luồng hiện tại: chưa có nhà cung cấp khác cùng hợp đồng đang hiệu lực trên kênh và phương thức này.'
  }
}

export interface FormattedVpbankAlternative {
  serviceLabel: string
  publishedFeeText: string
  settlementSlaText: string
  comparisonText: string
  betterChoiceText: string
  costsMore: boolean
}

export function formatVpbankAlternative(
  alt: VpbankFlowAlternative,
  locale: Locale = 'vi',
): FormattedVpbankAlternative {
  const isEn = locale === 'en'
  const confirmText = isEn ? 'Needs VPBank confirmation' : 'Cần VPBank xác nhận'

  let publishedFeeText = confirmText
  switch (alt.published_fee_code) {
    case 'MERCHANTQR_VIETQR_PAY':
      publishedFeeText = isEn
        ? 'VietQR Pay 0.3% (no POS rental)'
        : 'VietQR Pay 0,3% (không phí thuê máy)'
      break
    case 'MERCHANTQR_VIETQR_PAY_EWALLET_UNPUBLISHED':
      publishedFeeText = isEn
        ? 'VietQR Pay 0.3%; e-wallet fee: Needs VPBank confirmation'
        : 'VietQR Pay 0,3%; phí ví: Cần VPBank xác nhận'
      break
    case 'ECOMPAY_DOM_CARD':
      publishedFeeText = isEn
        ? 'Domestic card 0.7% + 1,500 ₫/txn (excl. VAT); e-wallet/QR: Needs VPBank confirmation'
        : 'Thẻ nội địa 0,7% + 1.500 ₫/GD (chưa VAT); ví/QR: Cần VPBank xác nhận'
      break
    case 'MERCHANTQR_OR_ECOMPAY':
      publishedFeeText = isEn
        ? 'MerchantQR 0.3% / EcomPay domestic card 0.7% + 1,500 ₫/txn'
        : 'MerchantQR 0,3% / EcomPay thẻ nội địa 0,7% + 1.500 ₫/GD'
      break
    case 'POS_DOM_DEBIT_AND_TERMINAL':
      publishedFeeText = isEn
        ? 'Domestic debit 0.7%; SmartPOS 200,000 ₫/mo (waived >= 60M) or SoftPOS 50,000 ₫/mo (waived >= 100M)'
        : 'Thẻ ghi nợ nội địa 0,7%; SmartPOS 200.000 ₫/tháng (miễn >= 60tr) hoặc SoftPOS 50.000 ₫/tháng (miễn >= 100tr)'
      break
    default:
      publishedFeeText = confirmText
  }

  let comparisonText = confirmText
  const estPct =
    alt.vpbank_estimated_bps !== null
      ? formatBpsPercent(alt.vpbank_estimated_bps, locale)
      : null

  switch (alt.fee_comparison_code) {
    case 'VPBANK_COSTS_MORE':
      comparisonText = isEn
        ? `VPBank costs more${estPct ? ` (est. ${estPct})` : ''} than your current contracted fee.`
        : `VPBank có phí cao hơn${estPct ? ` (ước tính ${estPct})` : ''} so với mức phí hợp đồng hiện tại.`
      break
    case 'VPBANK_LOWER_ESTIMATED_FEE':
      comparisonText = isEn
        ? `Published VPBank fee${estPct ? ` (est. ${estPct})` : ''} is lower than your current rate; settlement SLA still needs confirmation.`
        : `Phí niêm yết VPBank${estPct ? ` (ước tính ${estPct})` : ''} thấp hơn mức hiện tại; thời gian tiền về cần VPBank xác nhận.`
      break
    case 'VPBANK_SIMILAR_FEE':
      comparisonText = isEn
        ? `Published VPBank fee${estPct ? ` (${estPct})` : ''} is similar to your current rate; settlement SLA needs confirmation.`
        : `Phí niêm yết VPBank${estPct ? ` (${estPct})` : ''} tương đương mức hiện tại; thời gian tiền về cần xác nhận.`
      break
    case 'NO_DIRECT_REPLACEMENT_COD':
      comparisonText = isEn
        ? 'No direct VPBank replacement for carrier COD; use for web prepayment to reduce COD share.'
        : 'VPBank không có dịch vụ thay thế trực tiếp thu hộ COD; chỉ gợi ý thu trước cho đơn web để giảm tỷ trọng COD.'
      break
    case 'NO_DIRECT_REPLACEMENT_MARKETPLACE':
      comparisonText = isEn
        ? 'Marketplace collects directly (no direct replacement); EcomPay applies only to your own web/social orders and does not replace marketplace traffic.'
        : 'Sàn tự thu tiền (không có dịch vụ thay thế trực tiếp); EcomPay chỉ áp dụng cho đơn tự bán trên web/MXH, không thay vai trò kéo khách của sàn.'
      break
    default:
      comparisonText = isEn
        ? 'Published fee or SLA for this method is not listed — Needs VPBank confirmation.'
        : 'Biểu phí 01/08/2026 chưa công bố phí phương thức này hoặc SLA — Cần VPBank xác nhận.'
  }

  if (alt.domestic_cards_only) {
    comparisonText += isEn
      ? ' Domestic cards only; international card fees are higher and need VPBank confirmation.'
      : ' Chỉ so thẻ nội địa; phí thẻ quốc tế cao hơn và cần VPBank xác nhận.'
  }

  let betterChoiceText = ''
  switch (alt.better_choice_code) {
    case 'BETTER_IF_DYNAMIC_QR_SAVES_RECON_TIME':
      betterChoiceText = isEn
        ? 'Better choice if order-linked dynamic QR eliminates manual statement matching and VPBank SLA is confirmed.'
        : 'Tốt hơn nếu QR động gắn mã đơn giúp bỏ công dò sao kê thủ công và VPBank xác nhận thời gian tiền về.'
      break
    case 'BETTER_IF_CARD_VOLUME_MEETS_WAIVER_AND_SLA':
      betterChoiceText = isEn
        ? 'Better choice if monthly counter card volume reaches the waiver threshold (>= 60M ₫ SmartPOS / >= 100M ₫ SoftPOS) and acquiring dispute support + SLA are confirmed.'
        : 'Tốt hơn nếu doanh số thẻ tại quầy đạt ngưỡng miễn phí thuê (>= 60 triệu SmartPOS / >= 100 triệu SoftPOS) và cần ngân hàng hỗ trợ tranh chấp thẻ.'
      break
    case 'BETTER_IF_SHIFT_COD_TO_PREPAY':
      betterChoiceText = isEn
        ? 'Better choice if web customers prepay via MerchantQR or EcomPay, cutting carrier COD fees and 7-day remittance delays.'
        : 'Tốt hơn nếu chuyển được đơn web sang thu trước qua MerchantQR/EcomPay để giảm phí COD và rủi ro chờ hãng nộp tiền.'
      break
    case 'BETTER_IF_OWN_WEB_ORDERS_LOWER_FEE':
      betterChoiceText = isEn
        ? 'Better choice if you grow self-sold web/social orders where EcomPay costs less than marketplace commission + payment fees.'
        : 'Tốt hơn nếu cửa hàng có lượng đơn tự bán ngoài sàn với phí EcomPay thấp hơn tổng hoa hồng và phí sàn.'
      break
    case 'BETTER_IF_SHIFT_COUNTER_TO_VIETQR':
      betterChoiceText = isEn
        ? 'Better choice if counter buyers pay via VietQR (0.3%) instead of higher-fee wallets and VPBank SLA is confirmed.'
        : 'Tốt hơn nếu khách tại quầy chuyển sang quét VietQR (0,3%) thay cho ví phí cao và VPBank xác nhận SLA.'
      break
    default:
      betterChoiceText = isEn
        ? 'Better choice if VPBank confirms total gateway fee and settlement SLA beat your current provider with direct VPBank statement sync.'
        : 'Tốt hơn nếu tổng chi phí và thời gian tiền về do VPBank xác nhận tốt hơn cổng hiện tại kèm đồng bộ sao kê trực tiếp.'
  }

  return {
    serviceLabel: alt.service,
    publishedFeeText,
    settlementSlaText: confirmText,
    comparisonText,
    betterChoiceText,
    costsMore: alt.vpbank_costs_more === true,
  }
}

export function formatAdvisoryHeadline(
  advisory: MerchantChannelAdvisory,
  locale: Locale = 'vi',
): string {
  const { summary } = advisory
  const primaryFlow = advisory.flows[0] ?? null
  const primaryPair = primaryFlow
    ? `${channelDisplayName(primaryFlow.channel_code)} · ${providerDisplayName(primaryFlow.provider_code, locale)}`
    : ''

  if (locale === 'en') {
    switch (summary.headline_code) {
      case 'NO_NON_CASH_FLOWS':
        return 'No non-cash payment flows found for this merchant yet.'
      case 'MISSING_CONTRACT_EVIDENCE':
        return 'Keep current channels for now — contract fee files are missing, so fee and SLA comparisons degrade to missing evidence.'
      case 'ACTION_RECOMMENDED':
        return `Action advised on ${summary.non_keep_count} of ${summary.total_flows} payment flows (start with ${primaryPair}); verify VPBank alternatives before changing.`
      case 'KEEP_WATCH_FEE_CHANGE_AND_TERMINAL':
        return `Keep current channels, watch ${summary.fee_change_count} recent fee change(s), and hold off renting a POS terminal until counter card volume meets the waiver threshold.`
      case 'KEEP_WATCH_FEE_CHANGE':
        return `Keep current channels for now, but monitor ${summary.fee_change_count} recent fee increase(s) (starting with ${primaryPair}) and compare VPBank options.`
      case 'KEEP_WATCH_TERMINAL_RULE':
        return 'Keep current channels and hold off renting a POS terminal until monthly counter card volume reaches the fee-waiver threshold.'
      default:
        return `Keep your ${summary.total_flows} active non-cash payment flows — no contracted peer beats the 10-point switch threshold.`
    }
  }

  switch (summary.headline_code) {
    case 'NO_NON_CASH_FLOWS':
      return 'Cửa hàng này chưa có luồng thanh toán phi tiền mặt để đánh giá.'
    case 'MISSING_CONTRACT_EVIDENCE':
      return 'Tạm giữ các kênh hiện tại — chưa có dữ liệu hợp đồng phí nên tiêu chí phí và SLA được đánh dấu chưa đủ bằng chứng.'
    case 'ACTION_RECOMMENDED':
      return `Đề xuất điều chỉnh ${summary.non_keep_count}/${summary.total_flows} luồng thu tiền (ưu tiên ${primaryPair}); kiểm tra phương án VPBank trước khi quyết định.`
    case 'KEEP_WATCH_FEE_CHANGE_AND_TERMINAL':
      return `Giữ các kênh hiện tại, theo dõi ${summary.fee_change_count} luồng vừa đổi phí và chưa nên thuê máy POS cho đến khi doanh số thẻ đạt ngưỡng miễn phí.`
    case 'KEEP_WATCH_FEE_CHANGE':
      return `Giữ các kênh hiện tại nhưng cần theo dõi ${summary.fee_change_count} luồng vừa tăng phí (ưu tiên ${primaryPair}) và cân nhắc phương án VPBank.`
    case 'KEEP_WATCH_TERMINAL_RULE':
      return 'Giữ các kênh hiện tại và chưa nên thuê máy POS tại quầy cho đến khi doanh số thẻ bình quân đạt ngưỡng miễn phí thuê.'
    default:
      return `Giữ nguyên ${summary.total_flows} luồng thu tiền phi tiền mặt — chưa có nhà cung cấp cùng hợp đồng vượt ngưỡng chênh lệch 10 điểm.`
  }
}
