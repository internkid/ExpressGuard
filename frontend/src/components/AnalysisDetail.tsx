import { useEffect, useState } from 'react'
import type { AnalysisDetail as AnalysisDetailType, AuditEventItem } from '../types'
import { RiskBadge } from './RiskBadge'
import { downloadAnalysisReport, getAudit } from '../api'
import { formatUtc } from '../utils'

type Tab =
  | 'findings'
  | 'timeline'
  | 'urls'
  | 'attachments'
  | 'headers'
  | 'audit'

const TABS: { key: Tab; label: string }[] = [
  { key: 'findings', label: 'Findings' },
  { key: 'timeline', label: 'Timeline' },
  { key: 'urls', label: 'URL Inspection' },
  { key: 'attachments', label: 'Attachment Inspection' },
  { key: 'headers', label: 'Header Forensics' },
  { key: 'audit', label: 'Audit Log' },
]

export function AnalysisDetail({
  detail,
  onBack,
}: {
  detail: AnalysisDetailType
  onBack: () => void
}) {
  const displayNumber = detail.display_number ?? detail.id
  const [activeTab, setActiveTab] = useState<Tab>('findings')
  const [auditEvents, setAuditEvents] = useState<AuditEventItem[]>([])
  const [auditLoaded, setAuditLoaded] = useState(false)

  useEffect(() => {
    setActiveTab('findings')
    setAuditEvents([])
    setAuditLoaded(false)
  }, [detail.id])

  useEffect(() => {
    if (activeTab !== 'audit' || auditLoaded) return

    getAudit(detail.id)
      .then((result) => {
        setAuditEvents(result.audit_events)
        setAuditLoaded(true)
      })
      .catch(() => setAuditLoaded(true))
  }, [activeTab, auditLoaded, detail.id])

  const rawContributionTotal = detail.findings.reduce(
    (sum, finding) => sum + finding.contribution,
    0,
  )

  const downloadReport = async (format: 'pdf' | 'txt') => {
    const responseBlob = await downloadAnalysisReport(detail.id, format)
    const blob = new Blob([responseBlob], {
      type: format === 'pdf' ? 'application/pdf' : 'text/plain',
    })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `express-guard-analysis-${detail.id}.${format}`
    document.body.appendChild(link)
    link.click()
    link.remove()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="grid gap-5">
      <button
        onClick={onBack}
        className="w-fit rounded-lg border border-slate-300 px-3 py-2 text-xs font-medium text-slate-600 transition hover:bg-slate-50"
      >
        ← Back to dashboard
      </button>

      <section className="flex flex-col gap-5 rounded-2xl border border-slate-200 bg-white p-6 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 className="text-xl font-semibold text-slate-900">
            Analysis #{displayNumber}
          </h2>
          <p className="mt-1.5 break-all font-mono text-[11px] text-slate-500">
            {detail.sha256}
          </p>
        </div>

        <div className="min-w-[145px] text-center">
          <span className="block text-[10px] text-slate-500">
            Risk score
          </span>
          <strong className="mt-0.5 block text-4xl font-semibold text-slate-900">
            {detail.score}
            <small className="ml-1 text-sm font-normal text-slate-400">
              /100
            </small>
          </strong>
          <div className="mt-1.5">
            <RiskBadge band={detail.risk_band} />
          </div>
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => void downloadReport('pdf')}
            className="rounded-lg bg-indigo-600 px-3 py-2 text-xs font-medium text-white transition hover:bg-indigo-700"
          >
            Export PDF
          </button>
          <button
            onClick={() => void downloadReport('txt')}
            className="rounded-lg border border-slate-300 px-3 py-2 text-xs font-medium text-slate-700 transition hover:bg-slate-50"
          >
            Export TXT
          </button>
        </div>
      </section>

      <section className="grid gap-5 md:grid-cols-2">
        <DetailCard title="Message metadata">
          <MetadataRow label="From" value={detail.metadata?.from_addr} />
          <MetadataRow label="Reply-To" value={detail.metadata?.reply_to} />
          <MetadataRow
            label="Return-Path"
            value={detail.metadata?.return_path}
          />
          <MetadataRow label="Subject" value={detail.metadata?.subject} />
          <MetadataRow
            label="Date"
            value={formatUtc(detail.metadata?.date)}
          />
        </DetailCard>

        <DetailCard title="Engine information">
          <MetadataRow
            label="Analysis number"
            value={`#${displayNumber}`}
          />
          <MetadataRow
            label="Reference ID"
            value={`#${detail.id}`}
          />
          <MetadataRow label="Rule version" value={detail.rule_version} />
          <MetadataRow label="Risk band" value={detail.risk_band} />
          <MetadataRow label="Created" value={formatUtc(detail.created_at)} />
        </DetailCard>
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white">
        <div className="flex gap-1 overflow-x-auto border-b border-slate-100 px-3 pt-3">
          {TABS.map((tab) => (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key)}
              className={`whitespace-nowrap rounded-t-lg px-4 py-2.5 text-[13px] font-medium transition ${
                activeTab === tab.key
                  ? 'border-b-2 border-indigo-600 text-indigo-700'
                  : 'text-slate-500 hover:text-slate-800'
              }`}
            >
              {tab.label}
              {tab.key === 'findings' && ` (${detail.findings.length})`}
              {tab.key === 'urls' && ` (${detail.urls.length})`}
              {tab.key === 'attachments' && ` (${detail.attachments.length})`}
            </button>
          ))}
        </div>

        <div className="p-6">
          {activeTab === 'findings' && (
            <FindingsTab
              findings={detail.findings}
              rawTotal={rawContributionTotal}
              score={detail.score}
            />
          )}
          {activeTab === 'timeline' && (
            <TimelineTab timeline={detail.timeline} />
          )}
          {activeTab === 'urls' && <UrlsTab urls={detail.urls} />}
          {activeTab === 'attachments' && (
            <AttachmentsTab attachments={detail.attachments} />
          )}
          {activeTab === 'headers' && (
            <HeadersTab
              metadata={detail.metadata}
              receivedHops={detail.received_hops}
            />
          )}
          {activeTab === 'audit' && (
            <AuditTab events={auditEvents} loaded={auditLoaded} />
          )}
        </div>
      </section>
    </div>
  )
}

function DetailCard({
  title,
  children,
}: {
  title: string
  children: React.ReactNode
}) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-6">
      <h3 className="mb-4 text-sm font-semibold text-slate-900">{title}</h3>
      {children}
    </div>
  )
}

function MetadataRow({
  label,
  value,
}: {
  label: string
  value: string | null | undefined
}) {
  return (
    <div className="grid grid-cols-[110px_1fr] gap-3 border-b border-slate-100 py-2.5 text-[11px] last:border-0">
      <span className="text-slate-400">{label}</span>
      <strong className="break-all font-medium text-slate-700">
        {value || 'Not present'}
      </strong>
    </div>
  )
}

function FindingsTab({
  findings,
  rawTotal,
  score,
}: {
  findings: AnalysisDetailType['findings']
  rawTotal: number
  score: number
}) {
  if (findings.length === 0) {
    return <EmptyInline text="No rule violations detected." />
  }

  return (
    <div className="grid gap-3">
      <p className="text-xs text-slate-400">
        Raw contribution total:{' '}
        <strong className="text-slate-600">{rawTotal.toFixed(1)}</strong> —
        compressed into the {score}/100 score shown above via the
        asymptotic scoring curve, not a direct sum.
      </p>

      {findings.map((finding) => (
        <div
          key={finding.id}
          className="flex flex-col gap-3 rounded-xl border border-slate-200 bg-slate-50 p-4 sm:flex-row sm:justify-between"
        >
          <div>
            <div className="font-mono text-[11px] font-bold text-indigo-700">
              {finding.code}
            </div>
            <div className="mt-1.5 text-[13px] text-slate-600">
              {finding.evidence_text}
            </div>
          </div>

          <div className="flex min-w-[190px] items-center justify-end gap-3 text-[10px] text-slate-500">
            <span>Severity {finding.severity}/5</span>
            <span>Confidence {Math.round(finding.confidence * 100)}%</span>
            <strong className="text-rose-700">
              +{finding.contribution}
            </strong>
          </div>
        </div>
      ))}
    </div>
  )
}

function TimelineTab({
  timeline,
}: {
  timeline: AnalysisDetailType['timeline']
}) {
  if (timeline.length === 0) {
    return <EmptyInline text="No timeline events recorded." />
  }

  return (
    <div className="grid gap-0">
      {timeline.map((event, index) => (
        <div key={event.id} className="relative flex gap-4 pb-6 pl-1">
          {index !== timeline.length - 1 && (
            <div className="absolute left-[7px] top-3 bottom-0 w-px bg-slate-200" />
          )}
          <div className="z-10 mt-1.5 h-2 w-2 flex-none rounded-full bg-indigo-600" />

          <div>
            <strong className="text-[13px] text-slate-900">
              {event.title}
            </strong>
            <p className="mt-1 text-xs text-slate-500">
              {event.description}
            </p>
            {event.timestamp && (
              <small className="mt-1 block text-[10px] text-slate-400">
                {formatUtc(event.timestamp)}
              </small>
            )}
          </div>
        </div>
      ))}
    </div>
  )
}

function UrlsTab({ urls }: { urls: AnalysisDetailType['urls'] }) {
  if (urls.length === 0) {
    return <EmptyInline text="No URLs extracted from this email." />
  }

  return (
    <div className="grid gap-2.5">
      {urls.map((url) => (
        <div key={url.id} className="rounded-lg bg-slate-50 p-3.5">
          <strong className="block break-all font-mono text-[11px] text-slate-700">
            {url.original_url}
          </strong>
          <div className="mt-2 flex flex-wrap gap-x-5 gap-y-1 text-[10px] text-slate-500">
            <span>Domain: {url.normalized_domain || 'Unknown'}</span>
            <span>
              Obfuscated:{' '}
              <span
                className={
                  url.is_obfuscated
                    ? 'font-semibold text-rose-600'
                    : undefined
                }
              >
                {url.is_obfuscated ? 'Yes' : 'No'}
              </span>
            </span>
            <span>
              Lookalike score:{' '}
              <span
                className={
                  url.lookalike_score >= 0.7
                    ? 'font-semibold text-rose-600'
                    : undefined
                }
              >
                {url.lookalike_score.toFixed(2)}
              </span>
            </span>
          </div>
        </div>
      ))}
    </div>
  )
}

function AttachmentsTab({
  attachments,
}: {
  attachments: AnalysisDetailType['attachments']
}) {
  if (attachments.length === 0) {
    return <EmptyInline text="No attachments found." />
  }

  return (
    <div className="grid gap-2.5">
      {attachments.map((attachment) => (
        <div key={attachment.id} className="rounded-lg bg-slate-50 p-3.5">
          <strong className="block font-mono text-[11px] text-slate-700">
            {attachment.filename || 'Unnamed'}
          </strong>
          <div className="mt-2 flex flex-wrap gap-x-5 gap-y-1 text-[10px] text-slate-500">
            <span>Type: {attachment.content_type || 'Unknown'}</span>
            <span>Size: {attachment.size ?? 'Unknown'} bytes</span>
            <span>
              Active content:{' '}
              <span
                className={
                  attachment.is_active_content
                    ? 'font-semibold text-rose-600'
                    : undefined
                }
              >
                {attachment.is_active_content ? 'Yes' : 'No'}
              </span>
            </span>
            <span>
              Double extension:{' '}
              <span
                className={
                  attachment.double_ext
                    ? 'font-semibold text-rose-600'
                    : undefined
                }
              >
                {attachment.double_ext ? 'Yes' : 'No'}
              </span>
            </span>
          </div>
        </div>
      ))}
    </div>
  )
}

function HeadersTab({
  metadata,
  receivedHops,
}: {
  metadata: AnalysisDetailType['metadata']
  receivedHops: AnalysisDetailType['received_hops']
}) {
  const fromDomain = metadata?.from_addr?.split('@').pop()?.replace('>', '')
  const replyDomain = metadata?.reply_to?.split('@').pop()?.replace('>', '')
  const returnDomain = metadata?.return_path
    ?.split('@')
    .pop()
    ?.replace('>', '')

  const replyMismatch =
    !!replyDomain && !!fromDomain && replyDomain !== fromDomain
  const returnMismatch =
    !!returnDomain && !!fromDomain && returnDomain !== fromDomain

  return (
    <div className="grid gap-6">
      <div>
        <h4 className="mb-3 text-xs font-semibold text-slate-700">
          Sender header comparison
        </h4>
        <div className="grid gap-2">
          <HeaderRow label="From" value={metadata?.from_addr} flagged={false} />
          <HeaderRow
            label="Reply-To"
            value={metadata?.reply_to}
            flagged={replyMismatch}
          />
          <HeaderRow
            label="Return-Path"
            value={metadata?.return_path}
            flagged={returnMismatch}
          />
        </div>
        {(replyMismatch || returnMismatch) && (
          <p className="mt-3 text-xs text-rose-600">
            Domain mismatch detected between the From address and one or
            more routing headers — see Findings for details.
          </p>
        )}
      </div>

      <div>
        <h4 className="mb-3 text-xs font-semibold text-slate-700">
          Mail routing (Received hops)
        </h4>
        {receivedHops.length === 0 ? (
          <EmptyInline text="No Received headers found in this message." />
        ) : (
          <div className="grid gap-2">
            {receivedHops.map((hop) => (
              <div key={hop.id} className="rounded-lg bg-slate-50 p-3.5">
                <strong className="text-[11px] text-slate-700">
                  Hop #{hop.hop_index}
                </strong>
                <div className="mt-1.5 grid gap-0.5 text-[10px] text-slate-500">
                  <span>From: {hop.parsed_from || 'Unknown'}</span>
                  <span>By: {hop.parsed_by || 'Unknown'}</span>
                  <span>
                    Delay to next hop:{' '}
                    {hop.delay_seconds != null
                      ? `${Math.round(hop.delay_seconds)}s`
                      : '—'}
                  </span>
                  {hop.timestamp && (
                    <span>Time: {formatUtc(hop.timestamp)}</span>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

function HeaderRow({
  label,
  value,
  flagged,
}: {
  label: string
  value: string | null | undefined
  flagged: boolean
}) {
  return (
    <div className="grid grid-cols-[110px_1fr] gap-3 text-[11px]">
      <span className="text-slate-400">{label}</span>
      <strong
        className={`break-all font-medium ${
          flagged ? 'text-rose-600' : 'text-slate-700'
        }`}
      >
        {value || 'Not present'}
      </strong>
    </div>
  )
}

function AuditTab({
  events,
  loaded,
}: {
  events: AuditEventItem[]
  loaded: boolean
}) {
  if (!loaded) {
    return <EmptyInline text="Loading audit trail…" />
  }

  if (events.length === 0) {
    return (
      <EmptyInline text="No rule execution failures recorded for this analysis — every rule ran successfully." />
    )
  }

  return (
    <div className="grid gap-2.5">
      {events.map((event) => (
        <div key={event.id} className="rounded-lg bg-amber-50 p-3.5">
          <strong className="text-[11px] text-amber-800">
            {event.action}
          </strong>
          <div className="mt-1.5 text-[10px] text-amber-700">
            {event.actor && <span>Source: {event.actor} — </span>}
            {event.details}
          </div>
          <small className="mt-1.5 block text-[10px] text-amber-500">
            {formatUtc(event.created_at)}
          </small>
        </div>
      ))}
    </div>
  )
}

function EmptyInline({ text }: { text: string }) {
  return <div className="py-5 text-xs text-slate-400">{text}</div>
}