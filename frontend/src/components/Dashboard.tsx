import { useEffect, useState } from 'react'
import type { AnalysisSummary } from '../types'
import { RiskBadge } from './RiskBadge'
import { formatUtc } from '../utils'

const MAX_EML_BYTES = 10 * 1024 * 1024

export function Dashboard({
  analyses,
  loading,
  uploading,
  message,
  onRefresh,
  onUpload,
  onSelect,
}: {
  analyses: AnalysisSummary[]
  loading: boolean
  uploading: boolean
  message: string
  onRefresh: () => void
  onUpload: (file: File) => void
  onSelect: (id: number) => void
}) {
  const [dragActive, setDragActive] = useState(false)
  const [localError, setLocalError] = useState('')

  useEffect(() => {
    const preventNavigation = (event: DragEvent) => event.preventDefault()

    window.addEventListener('dragover', preventNavigation)
    window.addEventListener('drop', preventNavigation)

    return () => {
      window.removeEventListener('dragover', preventNavigation)
      window.removeEventListener('drop', preventNavigation)
    }
  }, [])

  const totalAnalyses = analyses.length
  const highRisk = analyses.filter(
    (a) => a.risk_band === 'High' || a.risk_band === 'Critical',
  ).length
  const mediumRisk = analyses.filter((a) => a.risk_band === 'Medium').length
  const latestRuleVersion = analyses[0]?.rule_version ?? '—'

  function validateAndUpload(files: FileList | null) {
    setLocalError('')

    if (!files || files.length === 0) return

    if (files.length > 1) {
      setLocalError('Drop one .eml file at a time.')
      return
    }

    const file = files[0]

    if (!file.name.toLowerCase().endsWith('.eml')) {
      setLocalError('Only .eml files are accepted.')
      return
    }

    if (file.size === 0) {
      setLocalError('The selected file is empty.')
      return
    }

    if (file.size > MAX_EML_BYTES) {
      setLocalError('File exceeds the 10 MB limit.')
      return
    }

    onUpload(file)
  }

  function handleInputChange(event: React.ChangeEvent<HTMLInputElement>) {
    validateAndUpload(event.target.files)
    event.target.value = ''
  }

  function handleDragOver(event: React.DragEvent<HTMLLabelElement>) {
    event.preventDefault()
    if (!uploading) setDragActive(true)
  }

  function handleDragLeave(event: React.DragEvent<HTMLLabelElement>) {
    if (!event.currentTarget.contains(event.relatedTarget as Node | null)) {
      setDragActive(false)
    }
  }

  function handleDrop(event: React.DragEvent<HTMLLabelElement>) {
    event.preventDefault()
    setDragActive(false)

    if (uploading) return

    validateAndUpload(event.dataTransfer.files)
  }

  return (
    <div className="grid gap-6">
      <section className="flex flex-col gap-6 rounded-2xl bg-slate-900 p-7 text-white lg:flex-row lg:items-center lg:justify-between">
        <div>
          <p className="text-[10px] font-extrabold tracking-wide text-indigo-400">
            EMAIL FORENSICS
          </p>
          <h2 className="mt-1.5 text-xl font-semibold">
            Analyze suspicious email safely.
          </h2>
          <p className="mt-2 max-w-xl text-[13px] leading-relaxed text-slate-400">
            Upload an EML file for local parsing, deterministic rule
            analysis, and metadata inspection. Nothing is executed or
            fetched externally.
          </p>
        </div>

        <label
          onDragOver={handleDragOver}
          onDragEnter={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          className={`flex min-h-[132px] w-full cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed px-6 py-5 text-center transition focus-within:ring-2 focus-within:ring-indigo-400 lg:w-72 lg:flex-none ${
            dragActive
              ? 'border-indigo-400 bg-white/10'
              : 'border-slate-600 hover:border-slate-400'
          } ${uploading ? 'cursor-not-allowed opacity-60' : ''}`}
        >
          <span className="text-sm font-semibold">
            {uploading
              ? 'Analyzing…'
              : dragActive
                ? 'Release to analyze'
                : 'Drop .eml file here'}
          </span>
          <span className="mt-1 text-[11px] text-slate-400">
            or click to browse · max 10 MB
          </span>
          <input
            type="file"
            accept=".eml,message/rfc822"
            onChange={handleInputChange}
            disabled={uploading}
            className="sr-only"
          />
        </label>
      </section>

      {localError && (
        <div className="rounded-lg bg-rose-50 px-4 py-3 text-sm text-rose-700">
          {localError}
        </div>
      )}

      {message && (
        <div className="rounded-lg bg-indigo-50 px-4 py-3 text-sm text-indigo-800">
          {message}
        </div>
      )}

      <section className="grid grid-cols-2 gap-4 md:grid-cols-4">
        <StatCard
          label="Total analyses"
          value={totalAnalyses}
          hint="Processed EML files"
        />
        <StatCard
          label="High / Critical"
          value={highRisk}
          hint="Requires attention"
        />
        <StatCard
          label="Medium risk"
          value={mediumRisk}
          hint="Potentially suspicious"
        />
        <StatCard
          label="Rule version"
          value={latestRuleVersion}
          hint="Most recent engine run"
        />
      </section>

      <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white">
        <div className="flex items-center justify-between border-b border-slate-100 px-6 py-5">
          <div>
            <p className="text-[10px] font-extrabold tracking-wide text-indigo-500">
              RECENT ACTIVITY
            </p>
            <h2 className="mt-1 text-base font-semibold text-slate-900">
              Recent analyses
            </h2>
          </div>

          <button
            onClick={onRefresh}
            disabled={loading}
            className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-medium text-slate-600 transition hover:bg-slate-50 disabled:opacity-50"
          >
            Refresh
          </button>
        </div>

        {analyses.length === 0 ? (
          <div className="px-6 py-16 text-center">
            <div className="text-3xl text-slate-300">◎</div>
            <h3 className="mt-3 text-sm font-semibold text-slate-700">
              No analyses yet
            </h3>
            <p className="mt-1 text-xs text-slate-400">
              Upload an EML file to begin your first security analysis.
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <div className="min-w-[720px]">
              <div className="grid grid-cols-[70px_1.7fr_100px_110px_1.4fr] gap-4 border-b border-slate-100 px-6 py-3 text-[10px] font-bold uppercase tracking-wide text-slate-400">
                <span>ID</span>
                <span>SHA-256</span>
                <span>Score</span>
                <span>Risk</span>
                <span>Created (UTC)</span>
              </div>

              {analyses.map((analysis) => (
                <button
                  key={analysis.id}
                  onClick={() => onSelect(analysis.id)}
                  className="grid w-full grid-cols-[70px_1.7fr_100px_110px_1.4fr] items-center gap-4 border-b border-slate-100 px-6 py-4 text-left text-[13px] transition last:border-0 hover:bg-slate-50"
                >
                  <span className="font-medium text-slate-500">
                    #{analysis.id}
                  </span>
                  <span className="truncate font-mono text-xs text-slate-500">
                    {analysis.sha256.slice(0, 16)}…
                  </span>
                  <span className="font-semibold text-slate-900">
                    {analysis.score}/100
                  </span>
                  <span>
                    <RiskBadge band={analysis.risk_band} />
                  </span>
                  <span className="text-slate-500">
                    {formatUtc(analysis.created_at)}
                  </span>
                </button>
              ))}
            </div>
          </div>
        )}
      </section>
    </div>
  )
}

function StatCard({
  label,
  value,
  hint,
}: {
  label: string
  value: string | number
  hint: string
}) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5">
      <span className="block text-[11px] text-slate-500">{label}</span>
      <strong className="mt-1.5 block text-2xl font-semibold text-slate-900">
        {value}
      </strong>
      <small className="block text-[10px] text-slate-400">{hint}</small>
    </div>
  )
}