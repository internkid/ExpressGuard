import type { AnalysisDetail, RuleItem, AuditEventItem, User } from './types'

const API_BASE = 'http://127.0.0.1:8000'

export class ApiError extends Error {}

function getToken(): string {
  return localStorage.getItem('express_guard_token') || ''
}

async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {},
): Promise<T> {
  const headers = new Headers(options.headers)
  const token = getToken()

  if (token) {
    headers.set('Authorization', `Bearer ${token}`)
  }

  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers,
  })

  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    throw new ApiError(data.detail || 'Request failed')
  }

  return data as T
}

export async function login(
  email: string,
  password: string,
): Promise<{ access_token: string; token_type: string; user: User }> {
  const response = await fetch(`${API_BASE}/api/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  })

  const data = await response.json()

  if (!response.ok) {
    throw new ApiError(data.detail || 'Login failed')
  }

  return data
}

export function getMe(): Promise<User> {
  return apiRequest('/api/auth/me')
}

export function listAnalyses(): Promise<{
  analyses: (AnalysisDetail extends never ? never : {
    id: number
    sha256: string
    score: number
    risk_band: string
    rule_version: string
    created_at: string
  })[]
  requested_by: number
}> {
  return apiRequest('/api/analyses')
}

export function getAnalysis(id: number): Promise<AnalysisDetail> {
  return apiRequest(`/api/analyses/${id}`)
}

export function getRules(): Promise<{ rules: RuleItem[] }> {
  return apiRequest('/api/rules')
}

export function getAudit(
  id: number,
): Promise<{ analysis_id: number; audit_events: AuditEventItem[] }> {
  return apiRequest(`/api/analyses/${id}/audit`)
}

export async function downloadAnalysisReport(
  id: number,
  format: 'pdf' | 'txt',
): Promise<Blob> {
  const token = getToken()
  const headers = token ? { Authorization: `Bearer ${token}` } : undefined
  const response = await fetch(
    `${API_BASE}/api/analyses/${id}/report?format=${format}`,
    { headers },
  )
  if (!response.ok) {
    const data = await response.json().catch(() => ({}))
    throw new ApiError(data.detail || 'Report download failed')
  }
  return response.blob()
}

export function uploadEml(file: File): Promise<{
  analysis_id: number
  sha256: string
  score: number
  risk_band: string
  rule_version: string
}> {
  const formData = new FormData()
  formData.append('file', file)

  return apiRequest('/api/ingestion/eml', {
    method: 'POST',
    body: formData,
  })
}