import type { User } from '../types'

type View = 'dashboard' | 'rules'

export function Sidebar({
  user,
  activeView,
  onNavigate,
  onLogout,
}: {
  user: User | null
  activeView: View
  onNavigate: (view: View) => void
  onLogout: () => void
}) {
  return (
    <aside className="flex min-h-screen w-60 flex-col bg-slate-900 px-4 py-6 text-white">
      <div className="flex items-center gap-3 px-2 pb-8">
        <div className="grid h-11 w-11 place-items-center rounded-xl bg-white/10 font-extrabold">
          EG
        </div>
        <div>
          <strong className="block text-sm">Express-Guard</strong>
          <span className="mt-0.5 block text-[11px] text-slate-400">
            Security Console
          </span>
        </div>
      </div>

      <nav className="grid gap-1">
        <NavButton
          label="Dashboard"
          active={activeView === 'dashboard'}
          onClick={() => onNavigate('dashboard')}
        />
        <NavButton
          label="Rule Catalog"
          active={activeView === 'rules'}
          onClick={() => onNavigate('rules')}
        />
      </nav>

      <div className="mt-auto">
        <div className="flex items-center gap-3 border-t border-slate-800 px-2 py-3">
          <div className="grid h-8 w-8 place-items-center rounded-full bg-slate-700 text-xs font-bold">
            {user?.email.charAt(0).toUpperCase()}
          </div>
          <div className="min-w-0">
            <strong className="block truncate text-[11px]">
              {user?.email}
            </strong>
            <span className="block text-[10px] text-slate-500">
              Authenticated
            </span>
          </div>
        </div>

        <button
          onClick={onLogout}
          className="mt-3 w-full rounded-lg border border-slate-700 px-3 py-2 text-xs text-slate-300 transition hover:bg-slate-800"
        >
          Sign out
        </button>
      </div>
    </aside>
  )
}

function NavButton({
  label,
  active,
  onClick,
}: {
  label: string
  active: boolean
  onClick: () => void
}) {
  return (
    <button
      onClick={onClick}
      className={`rounded-lg px-3 py-2.5 text-left text-[13px] transition ${
        active
          ? 'bg-slate-800 text-white'
          : 'text-slate-400 hover:bg-slate-800 hover:text-white'
      }`}
    >
      {label}
    </button>
  )
}