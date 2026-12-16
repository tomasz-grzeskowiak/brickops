const nf = (digits: number) => new Intl.NumberFormat('en-GB', { maximumFractionDigits: digits, minimumFractionDigits: digits })

export const num = (x: number, digits = 1) => nf(digits).format(x)
export const int = (x: number) => nf(0).format(x)
export const pct = (x: number, digits = 1) => `${nf(digits).format(x * 100)}%`

/** €1.92M, €620k, €950 */
export function eur(x: number, digits = 2): string {
  const sign = x < 0 ? '−' : ''
  const a = Math.abs(x)
  if (a >= 1_000_000) return `${sign}€${nf(digits).format(a / 1_000_000)}M`
  if (a >= 10_000) return `${sign}€${nf(0).format(a / 1000)}k`
  return `${sign}€${nf(0).format(a)}`
}

export const eurFull = (x: number) => `${x < 0 ? '−' : ''}€${nf(0).format(Math.abs(x))}`

export function date(iso: string | null | undefined, style: 'short' | 'long' = 'short'): string {
  if (!iso) return '—'
  const d = new Date(`${iso}T00:00:00Z`)
  return d.toLocaleDateString('en-GB', style === 'short' ? { day: '2-digit', month: 'short', timeZone: 'UTC' } : { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' })
}

export const monthLabel = (iso: string) => new Date(`${iso.slice(0, 7)}-01T00:00:00Z`).toLocaleDateString('en-GB', { month: 'short', year: '2-digit', timeZone: 'UTC' })
