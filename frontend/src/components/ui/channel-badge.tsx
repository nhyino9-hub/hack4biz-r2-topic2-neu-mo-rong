import { Globe, LayoutGrid, ShoppingBag, Store, Truck } from 'lucide-react'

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
