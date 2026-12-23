import { useEffect, useState } from 'react'
import type { AnalysisDetail as AnalysisDetailType, AnalysisSummary, User } from './types'
import { getAnalysis, getMe, listAnalyses, login as apiLogin, uploadEml } from './api'
import { LoginPage } from './components/LoginPage'
import { Sidebar } from './components/Sidebar'
import { Dashboard } from './components/Dashboard'
import { AnalysisDetail } from './components/AnalysisDetail'
import { RulesView } from './components/RulesView'

type View = 'dashboard' | 'rules'

function App() {
  const [token, setToken] = useState(
    () => localStorage.getItem('express_guard_token') || '',
  )
  const [user, setUser] = useState<User | null>(null)
  const [analyses, setAnalyses] = useState<AnalysisSummary[]>([])
  const [selectedAnalysis, setSelectedAnalysis] =
    useState<AnalysisDetailType | null>(null)
  const [activeView, setActiveView] = useState<View>('dashboard')

  const [loading, setLoading] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [message, setMessage] = useState('')

  async function loadDashboard() {
    if (!token) return

    try {
      setLoading(true)
      const [me, result] = await Promise.all([getMe(), listAnalyses()])
      setUser(me)
      setAnalyses(result.analyses as unknown as AnalysisSummary[])
    } catch {
      logout()
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (token) loadDashboard()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token])

  async function handleLogin(email: string, password: string) {
    const data = await apiLogin(email, password)
    localStorage.setItem('express_guard_token', data.access_token)
    setToken(data.access_token)
    setUser(data.user)
  }

  function logout() {
    localStorage.removeItem('express_guard_token')
    setToken('')
    setUser(null)
    setAnalyses([])
    setSelectedAnalysis(null)
    setMessage('')
  }

  async function handleSelectAnalysis(id: number) {
    try {
      setLoading(true)
      const detail = await getAnalysis(id)
      setSelectedAnalysis(detail)
    } catch (err) {
      setMessage(err instanceof Error ? err.message : 'Unable to load analysis')
    } finally {
      setLoading(false)
    }
  }

  async function handleUpload(file: File) {
    setUploading(true)
    setMessage('Analyzing EML file…')

    try {
      const response = await uploadEml(file)
      setMessage(
        `Analysis #${response.analysis_id} completed — ${response.risk_band} risk (${response.score}/100).`,
      )
      await loadDashboard()
      await handleSelectAnalysis(response.analysis_id)
    } catch (err) {
      setMessage(err instanceof Error ? err.message : 'Upload failed')
    } finally {
      setUploading(false)
    }
  }

  function handleNavigate(view: View) {
    setActiveView(view)
    setSelectedAnalysis(null)
  }

  if (!token) {
    return <LoginPage onLogin={handleLogin} />
  }

  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar
        user={user}
        activeView={activeView}
        onNavigate={handleNavigate}
        onLogout={logout}
      />

      <main className="min-w-0 flex-1 px-6 py-8 sm:px-9">
        <header className="mb-7 flex items-start justify-between">
          <div>
            <p className="text-[10px] font-extrabold tracking-wide text-indigo-500">
              SECURITY OPERATIONS
            </p>
            <h1 className="mt-1 text-2xl font-semibold text-slate-900">
              {selectedAnalysis
                ? `Analysis #${selectedAnalysis.id}`
                : activeView === 'rules'
                ? 'Rule Catalog'
                : 'Dashboard'}
            </h1>
          </div>

          <div className="flex items-center gap-1.5 rounded-full border border-emerald-200 bg-emerald-50 px-3 py-1.5 text-[11px] font-semibold text-emerald-700">
            <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" />
            API Connected
          </div>
        </header>

        {selectedAnalysis ? (
          <AnalysisDetail
            detail={selectedAnalysis}
            onBack={() => setSelectedAnalysis(null)}
          />
        ) : activeView === 'rules' ? (
          <RulesView />
        ) : (
          <Dashboard
            analyses={analyses}
            loading={loading}
            uploading={uploading}
            message={message}
            onRefresh={loadDashboard}
            onUpload={handleUpload}
            onSelect={handleSelectAnalysis}
          />
        )}
      </main>
    </div>
  )
}

export default App