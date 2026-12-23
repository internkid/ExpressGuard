import type { RiskBand } from '../types'

const RISK_STYLES: Record<RiskBand, string> = {
  Low: 'bg-emerald-50 text-emerald-700 ring-emerald-600/20',
  Guarded: 'bg-sky-50 text-sky-700 ring-sky-600/20',
  Medium: 'bg-amber-50 text-amber-700 ring-amber-600/20',
  High: 'bg-orange-50 text-orange-700 ring-orange-600/20',
  Critical: 'bg-red-50 text-red-700 ring-red-600/20',
}

export function RiskBadge({ band }: { band: string }) {
  const styles =
    RISK_STYLES[band as RiskBand] ??
    'bg-slate-100 text-slate-600 ring-slate-500/20'

  return (
    <span
      className={`inline-flex items-center rounded-full px-2.5 py-1 text-xs font-semibold ring-1 ring-inset ${styles}`}
    >
      {band}
    </span>
  )
}