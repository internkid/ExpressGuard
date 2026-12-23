export type User = {
  id: number
  email: string
}

export type RiskBand = 'Low' | 'Guarded' | 'Medium' | 'High' | 'Critical'

export type AnalysisSummary = {
  id: number
  display_number?: number
  sha256: string
  score: number
  risk_band: RiskBand
  rule_version: string
  created_at: string
}

export type EmailMetadata = {
  from_addr: string | null
  reply_to: string | null
  return_path: string | null
  subject: string | null
  date: string | null
}

export type Finding = {
  id: number
  code: string
  category: string
  severity: number
  confidence: number
  rule_weight: number
  contribution: number
  evidence_text: string
}

export type UrlItem = {
  id: number
  original_url: string
  normalized_domain: string | null
  is_obfuscated: boolean
  lookalike_score: number
}

export type AttachmentItem = {
  id: number
  filename: string | null
  content_type: string | null
  size: number | null
  sha256: string | null
  is_active_content: boolean
  double_ext: boolean
}

export type ReceivedHop = {
  id: number
  hop_index: number
  delay_seconds: number | null
  parsed_from: string | null
  parsed_by: string | null
  timestamp: string | null
}

export type TimelineEventItem = {
  id: number
  event_type: string
  title: string
  timestamp: string | null
  description: string
}

export type AnalysisDetail = {
  id: number
  display_number?: number
  user_id: number
  sha256: string
  score: number
  risk_band: RiskBand
  rule_version: string
  created_at: string
  metadata: EmailMetadata | null
  findings: Finding[]
  urls: UrlItem[]
  attachments: AttachmentItem[]
  received_hops: ReceivedHop[]
  timeline: TimelineEventItem[]
  requested_by: number
}

export type RuleItem = {
  id: number
  code: string
  name: string
  category: string
  description: string | null
  weight: number
  enabled: boolean
  version: string
}

export type AuditEventItem = {
  id: number
  action: string
  actor: string | null
  details: string | null
  created_at: string
}