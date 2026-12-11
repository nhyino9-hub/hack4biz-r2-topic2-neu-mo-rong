export function apiUrl(path: string, base?: string): string {
  const cleanPath = path.replace(/^\/+/, '')
  const trimmedBase = base?.trim() ?? ''

  if (!trimmedBase) {
    return `/mock/${cleanPath}.json`
  }

  const cleanBase = trimmedBase.replace(/\/+$/, '')
  return `${cleanBase}/${cleanPath}`
}
