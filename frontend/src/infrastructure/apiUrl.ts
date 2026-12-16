export function apiUrl(path: string, base?: string): string {
  const cleanPath = path.replace(/^\/+/, '')
  const trimmedBase = base?.trim() ?? ''

  if (!trimmedBase) {
    const mockPath = cleanPath.split(/[?#]/)[0].replace(/\/+$/, '')
    return `/mock/${mockPath}.json`
  }

  const cleanBase = trimmedBase.replace(/\/+$/, '')
  return `${cleanBase}/${cleanPath}`
}
