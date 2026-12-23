import { Globe, LayoutGrid, ShoppingBag, Store, Truck } from 'lucide-react'
import { channelDisplayName } from '@/domain/overviewMetrics'

function channelTagClasses(channelCode: string): string {
  switch (channelCode.toUpperCase()) {
    case 'SHOPEE':
    case 'SFOOD':
      return 'border-channel-shopee/25 bg-channel-shopee/10 text-orange-900'
    case 'TIKTOK':
      return 'border-channel-tiktok/20 bg-channel-tiktok/10 text-channel-tiktok'
    case 'LAZADA':
      return 'border-channel-lazada/25 bg-channel-lazada/10 text-channel-lazada'
    case 'GRAB':
      return 'border-channel-grab/35 bg-channel-grab/12 text-emerald-950'
    case 'WEB':
      return 'border-sky-300/80 bg-sky-50 text-sky-900'
    case 'POS':
      return 'border-brand/25 bg-status-success-bg text-brand-dark'
    default:
      return 'border-surface-border bg-surface-subtle text-ink'
  }
}

export function ChannelBadge({ channelCode }: { channelCode: string }) {
  switch (channelCode.toUpperCase()) {
    case 'SHOPEE':
      return (
        <span
          className="inline-flex size-[1.125rem] shrink-0 items-center justify-center rounded-[0.3125rem] bg-channel-shopee text-white"
          aria-hidden="true"
        >
          <ShoppingBag className="size-3" strokeWidth={2.2} />
        </span>
      )
    case 'TIKTOK':
      return (
        <span
          className="inline-flex size-[1.125rem] shrink-0 items-center justify-center rounded-[0.3125rem] bg-channel-tiktok text-white"
          aria-hidden="true"
        >
          <svg viewBox="0 0 16 16" className="size-3 fill-current">
            <path d="M10.8 2.5c.3 1.4 1.3 2.4 2.7 2.6v1.9a4.7 4.7 0 0 1-2.7-.9v4.1a3.8 3.8 0 1 1-3.3-3.8v2a1.9 1.9 0 1 0 1.4 1.8V2.5h1.9Z" />
          </svg>
        </span>
      )
    case 'LAZADA':
      return (
        <span
          className="inline-flex size-[1.125rem] shrink-0 items-center justify-center rounded-[0.3125rem] bg-channel-lazada text-white"
          aria-hidden="true"
        >
          <ShoppingBag className="size-3" strokeWidth={2.2} />
        </span>
      )
    case 'GRAB':
      return (
        <span
          className="inline-flex size-[1.125rem] shrink-0 items-center justify-center rounded-[0.3125rem] bg-channel-grab text-white"
          aria-hidden="true"
        >
          <Truck className="size-3" strokeWidth={2} />
        </span>
      )
    case 'SFOOD':
      return (
        <span
          className="inline-flex size-[1.125rem] shrink-0 items-center justify-center rounded-[0.3125rem] bg-channel-shopee text-white"
          aria-hidden="true"
        >
          <Truck className="size-3" strokeWidth={2} />
        </span>
      )
    case 'WEB':
      return (
        <span
          className="inline-flex size-[1.125rem] shrink-0 items-center justify-center rounded-[0.3125rem] bg-status-success-bg text-status-success-fg"
          aria-hidden="true"
        >
          <Globe className="size-3" strokeWidth={2} />
        </span>
      )
    case 'POS':
      return (
        <span
          className="inline-flex size-[1.125rem] shrink-0 items-center justify-center rounded-[0.3125rem] bg-status-success-bg text-status-success-fg"
          aria-hidden="true"
        >
          <Store className="size-3" strokeWidth={2} />
        </span>
      )
    default:
      return (
        <span
          className="inline-flex size-[1.125rem] shrink-0 items-center justify-center rounded-[0.3125rem] bg-status-success-bg text-status-success-fg"
          aria-hidden="true"
        >
          <LayoutGrid className="size-3" strokeWidth={2} />
        </span>
      )
  }
}

export function ChannelTag({
  channelCode,
  className,
}: {
  channelCode: string
  className?: string
}) {
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border py-0.5 pr-2 pl-1 text-xs font-semibold whitespace-nowrap ${channelTagClasses(channelCode)}${className ? ` ${className}` : ''}`}
    >
      <ChannelBadge channelCode={channelCode} />
      <span>{channelDisplayName(channelCode)}</span>
    </span>
  )
}
