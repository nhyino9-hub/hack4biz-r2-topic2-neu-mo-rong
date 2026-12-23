import { Component, type ErrorInfo, type ReactNode } from 'react'
import { errorText } from '@/application/errors'
import { LOCALE_STORAGE_KEY } from '@/domain/auth'
import { normalizeLocale } from '@/domain/i18n'
import type { Locale } from '@/domain/types'

const COPY = {
  vi: {
    heading: 'Không thể hiển thị giao diện',
    fallbackMessage: 'Đã xảy ra lỗi hiển thị không mong muốn.',
    reload: 'Tải lại trang',
  },
  en: {
    heading: 'Unable to display this page',
    fallbackMessage: 'An unexpected display error occurred.',
    reload: 'Reload page',
  },
} as const

function readStoredLocale(): Locale {
  try {
    const raw = window.localStorage.getItem(LOCALE_STORAGE_KEY)
    return normalizeLocale(raw)
  } catch {
    return 'vi'
  }
}

interface ErrorBoundaryProps {
  children: ReactNode
  locale?: Locale
}

interface ErrorBoundaryState {
  hasError: boolean
  message: string | null
}

export class ErrorBoundary extends Component<
  ErrorBoundaryProps,
  ErrorBoundaryState
> {
  state: ErrorBoundaryState = { hasError: false, message: null }

  static getDerivedStateFromError(error: unknown): ErrorBoundaryState {
    return {
      hasError: true,
      message: error instanceof Error ? error.message : null,
    }
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error('Unhandled UI error:', error, info)
  }

  render() {
    if (this.state.hasError) {
      const locale = this.props.locale ?? readStoredLocale()
      const c = COPY[locale]
      const displayMessage =
        this.state.message !== null
          ? errorText(this.state.message, locale)
          : c.fallbackMessage
      return (
        <div
          role="alert"
          className="mx-auto my-10 max-w-lg rounded-2xl border border-destructive/40 bg-white p-6 text-foreground shadow-sm"
        >
          <h1 className="text-lg font-semibold text-destructive">
            {c.heading}
          </h1>
          <p className="mt-2 text-sm text-muted-foreground">{displayMessage}</p>
          <button
            type="button"
            onClick={() => window.location.reload()}
            className="mt-4 inline-flex items-center rounded-lg bg-[#0e7a5a] px-4 py-2 text-sm font-semibold text-white hover:bg-[#0a5a43]"
          >
            {c.reload}
          </button>
        </div>
      )
    }

    return this.props.children
  }
}
