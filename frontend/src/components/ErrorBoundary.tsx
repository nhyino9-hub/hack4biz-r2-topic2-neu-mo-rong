import { Component, type ErrorInfo, type ReactNode } from 'react'

interface ErrorBoundaryProps {
  children: ReactNode
}

interface ErrorBoundaryState {
  hasError: boolean
  message: string
}

export class ErrorBoundary extends Component<
  ErrorBoundaryProps,
  ErrorBoundaryState
> {
  state: ErrorBoundaryState = { hasError: false, message: '' }

  static getDerivedStateFromError(error: unknown): ErrorBoundaryState {
    return {
      hasError: true,
      message:
        error instanceof Error
          ? error.message
          : 'Đã xảy ra lỗi hiển thị không mong muốn.',
    }
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error('Unhandled UI error:', error, info)
  }

  render() {
    if (this.state.hasError) {
      return (
        <div
          role="alert"
          className="mx-auto my-10 max-w-lg rounded-2xl border border-destructive/40 bg-white p-6 text-foreground shadow-sm"
        >
          <h1 className="text-lg font-semibold text-destructive">
            Không thể hiển thị giao diện
          </h1>
          <p className="mt-2 text-sm text-muted-foreground">
            {this.state.message}
          </p>
          <button
            type="button"
            onClick={() => window.location.reload()}
            className="mt-4 inline-flex items-center rounded-lg bg-[#0e7a5a] px-4 py-2 text-sm font-semibold text-white hover:bg-[#0a5a43]"
          >
            Tải lại trang
          </button>
        </div>
      )
    }

    return this.props.children
  }
}
