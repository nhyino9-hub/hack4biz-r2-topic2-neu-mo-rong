import { cn } from '@/lib/utils'

export type BrandLogoVariant = 'light' | 'dark' | 'icon'

interface BrandLogoProps {
  variant?: BrandLogoVariant
  className?: string
  alt?: string
  decorative?: boolean
}

const BRAND_LOGO_ASSETS: Record<
  BrandLogoVariant,
  { src: string; width: number; height: number }
> = {
  light: { src: '/brand/logo-light.png', width: 935, height: 194 },
  dark: { src: '/brand/logo-dark.png', width: 731, height: 158 },
  icon: { src: '/brand/app-icon.png', width: 212, height: 213 },
}

export function BrandLogo({
  variant = 'light',
  className,
  alt = 'DOSANA',
  decorative = false,
}: BrandLogoProps) {
  const asset = BRAND_LOGO_ASSETS[variant]
  return (
    <img
      src={asset.src}
      width={asset.width}
      height={asset.height}
      alt={decorative ? '' : alt}
      aria-hidden={decorative || undefined}
      draggable={false}
      className={cn(
        'block shrink-0 select-none object-contain',
        variant === 'icon' ? 'aspect-square' : 'w-auto',
        className,
      )}
    />
  )
}
