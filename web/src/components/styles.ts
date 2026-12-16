export const HEALTH_STYLE: Record<string, string> = {
  'On Track': 'bg-green-50 text-green-800 ring-green-600/20',
  'At Risk': 'bg-amber-50 text-amber-800 ring-amber-600/30',
  Delayed: 'bg-orange-50 text-orange-800 ring-orange-600/30',
  Critical: 'bg-red-50 text-red-800 ring-red-600/30',
  'Not applicable': 'bg-slate-100 text-slate-600 ring-slate-500/20',
}

export const RATING_STYLE: Record<string, string> = {
  Low: 'bg-green-50 text-green-800 ring-green-600/20',
  Medium: 'bg-yellow-50 text-yellow-800 ring-yellow-600/30',
  High: 'bg-orange-50 text-orange-800 ring-orange-600/30',
  Critical: 'bg-red-50 text-red-800 ring-red-600/30',
}

export const RATING_FILL: Record<string, string> = { Low: '#DCFCE7', Medium: '#FEF3C7', High: '#FFEDD5', Critical: '#FEE2E2' }
