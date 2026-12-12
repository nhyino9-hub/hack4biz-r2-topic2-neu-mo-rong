import {
  ArrowCounterClockwiseIcon, ArrowUUpLeftIcon, BankIcon, BookOpenTextIcon, CalculatorIcon,
  CalendarXIcon, CashRegisterIcon, ClockCountdownIcon, CoinVerticalIcon, CopyIcon, CreditCardIcon,
  GavelIcon, GiftIcon, HandCoinsIcon, HeadsetIcon, HourglassMediumIcon, InfoIcon, InvoiceIcon,
  LinkBreakIcon, LockKeyIcon, MoneyWavyIcon, PackageIcon, PercentIcon, ScalesIcon, SealCheckIcon,
  ShoppingBagIcon, ShuffleIcon, TagIcon, TruckIcon, WarningCircleIcon, WarningOctagonIcon,
  XCircleIcon, type Icon,
} from '@phosphor-icons/react'
import type { EvidenceSource } from './apiClient.ts'

export type Tone = 'rose' | 'orange' | 'violet' | 'blue' | 'cyan' | 'green'

export interface Look {
  icon: Icon
  tone: Tone
}

const look = (tone: Tone, icon: Icon): Look => ({ tone, icon })

const ISSUE: Record<string, Look> = {
  DUPLICATE_CAPTURE: look('rose', CopyIcon),
  CANCEL_NOT_REFUNDED: look('rose', XCircleIcon),
  REFUND_NOT_SYNCED: look('rose', ArrowCounterClockwiseIcon),
  CHARGEBACK: look('rose', GavelIcon),
  SETTLEMENT_LATE: look('orange', ClockCountdownIcon),
  PROVIDER_HOLD: look('orange', LockKeyIcon),
  COD_NOT_REMITTED: look('orange', PackageIcon),
  SHIPPING_OMITTED: look('orange', TruckIcon),
  PAYOUT_NETTING: look('orange', ScalesIcon),
  FEE_OVERCHARGE: look('violet', PercentIcon),
  STALE_FEE_SCHEDULE: look('violet', CalendarXIcon),
  FEE_NOT_ACCRUED: look('violet', CalculatorIcon),
  COMMISSION_NOT_ACCRUED: look('violet', TagIcon),
  WITHHOLDING_NOT_ACCRUED: look('violet', InvoiceIcon),
  PLATFORM_SUBSIDY_MISSING: look('violet', GiftIcon),
  TRANSFER_UNMATCHED: look('blue', LinkBreakIcon),
  PARTIAL_PAYMENT: look('blue', CoinVerticalIcon),
  ORDER_MAPPING_ERROR: look('blue', ShuffleIcon),
  FALSE_PAYMENT_SUCCESS: look('blue', WarningOctagonIcon),
  CASH_DRAWER_SHORT: look('blue', CashRegisterIcon),
  IN_TRANSIT: look('cyan', HourglassMediumIcon),
  NONE: look('green', SealCheckIcon),
}

export const issueLook = (code: string): Look => ISSUE[code] ?? look('blue', WarningCircleIcon)

export const SOURCE_LOOK: Record<EvidenceSource, Look> = {
  OMS: look('blue', ShoppingBagIcon),
  Payment: look('violet', CreditCardIcon),
  Refund: look('rose', ArrowUUpLeftIcon),
  COD: look('orange', MoneyWavyIcon),
  Settlement: look('green', HandCoinsIcon),
  BankStatement: look('cyan', BankIcon),
  GL: look('violet', BookOpenTextIcon),
  Ticket: look('orange', HeadsetIcon),
}

export function IconTile({ icon: IconCmp, tone, size = 'md' }: Look & { size?: 'sm' | 'md' | 'lg' }) {
  return (
    <span className={`tile tile-${tone} tile-${size}`} aria-hidden="true">
      <IconCmp weight="duotone" />
    </span>
  )
}

export function MockNotice() {
  return (
    <p className="inline-flex items-center gap-1.5 rounded-full bg-[#fff4e5] px-3 py-1 text-xs font-semibold text-[#b54708]">
      <InfoIcon weight="bold" className="size-4 shrink-0" aria-hidden="true" />
      Dữ liệu mock — chưa phải kết quả đối soát thật
    </p>
  )
}
