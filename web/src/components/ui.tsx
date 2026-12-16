import type { ReactNode } from 'react'
import { HEALTH_STYLE, RATING_STYLE } from './styles'

export function Badge({ children, tone }: { children: ReactNode; tone?: string }) {
  return (
    <span className={`inline-flex items-center whitespace-nowrap rounded-full px-2 py-0.5 text-xs font-medium ring-1 ring-inset ${tone ?? 'bg-slate-100 text-slate-700 ring-slate-500/20'}`}>
      {children}
    </span>
  )
}

export function HealthBadge({ health }: { health: string }) {
  return <Badge tone={HEALTH_STYLE[health]}>{health}</Badge>
}

export function RatingBadge({ rating }: { rating: string }) {
  return <Badge tone={RATING_STYLE[rating]}>{rating}</Badge>
}

export function Card({ children, className = '' }: { children: ReactNode; className?: string }) {
  return <div className={`rounded-xl border border-line bg-white p-5 shadow-sm ${className}`}>{children}</div>
}

export function Stat({ label, value, note, accent = false }: { label: string; value: ReactNode; note?: ReactNode; accent?: boolean }) {
  return (
    <div className={`rounded-xl border bg-white p-4 shadow-sm ${accent ? 'border-brick' : 'border-line'}`}>
      <div className="text-xs font-medium uppercase tracking-wide text-muted">{label}</div>
      <div className="mt-1 font-display text-2xl font-bold text-midnight tabular-nums">{value}</div>
      {note && <div className="mt-1 text-xs text-steel">{note}</div>}
    </div>
  )
}

export function Eyebrow({ children }: { children: ReactNode }) {
  return <div className="mb-2 font-mono text-xs uppercase tracking-[0.18em] text-steel">{children}</div>
}

export function SectionHeading({ eyebrow, title, children }: { eyebrow?: string; title: string; children?: ReactNode }) {
  return (
    <div className="mb-6 max-w-3xl">
      {eyebrow && <Eyebrow>{eyebrow}</Eyebrow>}
      <h2 className="text-2xl font-bold sm:text-3xl">{title}</h2>
      {children && <p className="mt-2 text-steel">{children}</p>}
    </div>
  )
}

/** Generic construction-block mark (rectangle + two studs). Not a trademarked shape or logo. */
export function BrickMark({ className = 'h-6 w-8', color = '#FFCE32' }: { className?: string; color?: string }) {
  return (
    <svg viewBox="0 0 40 28" className={className} aria-hidden="true">
      <rect x="0" y="9" width="40" height="19" rx="2" fill={color} />
      <rect x="6" y="2" width="10" height="8" rx="1.5" fill={color} />
      <rect x="24" y="2" width="10" height="8" rx="1.5" fill={color} />
    </svg>
  )
}

export function Table({ head, children, className = '' }: { head: ReactNode[]; children: ReactNode; className?: string }) {
  return (
    <div className={`overflow-x-auto rounded-xl border border-line bg-white shadow-sm ${className}`}>
      <table className="min-w-full text-left text-sm">
        <thead className="bg-midnight text-white">
          <tr>
            {head.map((h, i) => (
              <th key={i} scope="col" className="whitespace-nowrap px-3 py-2 font-medium">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-line">{children}</tbody>
      </table>
    </div>
  )
}

export function Callout({ children, tone = 'info' }: { children: ReactNode; tone?: 'info' | 'warn' | 'note' }) {
  const styles = { info: 'border-eng bg-blue-50', warn: 'border-warn bg-amber-50', note: 'border-brick bg-brick-soft' }[tone]
  return <div className={`rounded-lg border-l-4 px-4 py-3 text-sm text-ink ${styles}`}>{children}</div>
}
