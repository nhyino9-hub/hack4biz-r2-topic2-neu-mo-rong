import { apiUrl } from './apiUrl.ts'

export type BusinessType = 'company' | 'household'

export interface Merchant {
  merchant_id: string
  trade_name: string
  business_type: BusinessType
  channels: string[]
}

const API_BASE: string | undefined = import.meta.env.VITE_API_URL

async function fetchJson<T>(path: string, signal?: AbortSignal): Promise<T> {
  const url = apiUrl(path, API_BASE)
  const response = await fetch(url, { signal })

  if (!response.ok) {
    throw new Error(`Lỗi tải dữ liệu (${response.status} ${response.statusText}): ${url}`)
  }

  return (await response.json()) as T
}

export function getMerchants(signal?: AbortSignal): Promise<Merchant[]> {
  return fetchJson<Merchant[]>('merchants', signal)
}
