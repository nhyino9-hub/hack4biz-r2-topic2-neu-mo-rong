import { Alert, AlertDescription } from '@/components/ui/alert'
import { Badge } from '@/components/ui/badge'

export function AiBanner() {
  return (
    <Alert
      role="note"
      aria-label="Thông báo giới hạn AI"
      className="border-primary/20 bg-primary/5 px-3.5 py-2.5"
    >
      <AlertDescription className="flex items-center gap-2.5 text-foreground">
        <Badge className="font-mono text-xs font-bold">AI</Badge>
        <p className="text-sm font-semibold text-foreground">
          AI chỉ đề xuất — không tự thực thi
        </p>
      </AlertDescription>
    </Alert>
  )
}
