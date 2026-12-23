import { useEffect, useState } from 'react'
import type { RuleItem } from '../types'
import { getRules } from '../api'

export function RulesView() {
  const [rules, setRules] = useState<RuleItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    getRules()
      .then((result) => setRules(result.rules))
      .catch((err) =>
        setError(err instanceof Error ? err.message : 'Unable to load rules'),
      )
      .finally(() => setLoading(false))
  }, [])

  const grouped = rules.reduce<Record<string, RuleItem[]>>((acc, rule) => {
    acc[rule.category] = acc[rule.category] || []
    acc[rule.category].push(rule)
    return acc
  }, {})

  return (
    <div className="grid gap-6">
      <div>
        <p className="text-[10px] font-extrabold tracking-wide text-indigo-500">
          RULE CATALOG
        </p>
        <h2 className="mt-1 text-xl font-semibold text-slate-900">
          Detection rules
        </h2>
        <p className="mt-1.5 text-sm text-slate-500">
          Every rule this engine can fire, grouped by category, with its
          current weight and version.
        </p>
      </div>

      {loading && (
        <div className="text-sm text-slate-400">Loading rule catalog…</div>
      )}

      {error && (
        <div className="rounded-lg bg-rose-50 px-4 py-3 text-sm text-rose-700">
          {error}
        </div>
      )}

      {!loading &&
        !error &&
        Object.entries(grouped).map(([category, categoryRules]) => (
          <section
            key={category}
            className="overflow-hidden rounded-2xl border border-slate-200 bg-white"
          >
            <div className="border-b border-slate-100 px-6 py-4">
              <h3 className="text-sm font-semibold capitalize text-slate-900">
                {category.replace(/_/g, ' ')}
              </h3>
            </div>

            <div className="divide-y divide-slate-100">
              {categoryRules.map((rule) => (
                <div
                  key={rule.id}
                  className="flex flex-col gap-2 px-6 py-4 sm:flex-row sm:items-center sm:justify-between"
                >
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-[11px] font-bold text-indigo-700">
                        {rule.code}
                      </span>
                      {!rule.enabled && (
                        <span className="rounded-full bg-slate-100 px-2 py-0.5 text-[10px] font-medium text-slate-500">
                          Disabled
                        </span>
                      )}
                    </div>
                    <p className="mt-1 text-sm text-slate-700">
                      {rule.name}
                    </p>
                    {rule.description && (
                      <p className="mt-0.5 text-xs text-slate-400">
                        {rule.description}
                      </p>
                    )}
                  </div>

                  <div className="flex gap-4 text-xs text-slate-500 sm:flex-col sm:items-end sm:gap-1">
                    <span>Weight: {rule.weight}</span>
                    <span>v{rule.version}</span>
                  </div>
                </div>
              ))}
            </div>
          </section>
        ))}
    </div>
  )
}