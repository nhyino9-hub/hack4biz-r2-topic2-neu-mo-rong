export const MAKER_CHECKER_THRESHOLD_VND = 1_000_000

export function requiresSecondApprover(
  amount: number,
  changesBooks: boolean,
): boolean {
  if (!Number.isFinite(amount)) return true
  return Math.abs(amount) > MAKER_CHECKER_THRESHOLD_VND || changesBooks
}

function normalizeApproverName(name: string): string {
  return name
    .normalize('NFC')
    .replace(/\p{Cf}+/gu, '')
    .trim()
    .replace(/\s+/g, ' ')
    .toLocaleLowerCase('vi')
}

export function sameApprover(a: string, b: string): boolean {
  const normA = normalizeApproverName(a)
  const normB = normalizeApproverName(b)
  return normA.length > 0 && normA === normB
}
