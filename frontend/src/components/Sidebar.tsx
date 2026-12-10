import { NavLink } from 'react-router-dom'
import {
  Activity,
  Bot,
  FileBarChart,
  LayoutDashboard,
  ShieldCheck,
  Users,
  X,
  ChevronRight,
  Sparkles,
} from 'lucide-react'

const groups = [
  {
    label: 'WORKSPACE',
    items: [
      { to: '/', label: 'Dashboard', icon: LayoutDashboard },
      { to: '/autonomous-agents', label: 'Autonomous Agents', icon: Bot },
      { to: '/copilots', label: 'CA Co-Pilots', icon: ShieldCheck },
    ],
  },
  {
    label: 'MANAGEMENT',
    items: [
      { to: '/clients', label: 'Client Management', icon: Users },
      { to: '/history', label: 'Processing History', icon: Activity },
      { to: '/reports', label: 'Reports', icon: FileBarChart },
    ],
  },
]

interface SidebarProps {
  open: boolean
  onClose: () => void
}

export default function Sidebar({ open, onClose }: SidebarProps) {
  return (
    <>
      <button
        type="button"
        aria-label="Close navigation"
        onClick={onClose}
        className={`fixed inset-0 z-40 bg-slate-950/50 transition-opacity duration-300 lg:hidden ${
          open
            ? 'pointer-events-auto opacity-100'
            : 'pointer-events-none opacity-0'
        }`}
      />

      <aside
        id="main-sidebar"
        aria-label="Main navigation"
        className={`fixed inset-y-0 left-0 z-50 flex w-[260px] flex-col overflow-hidden bg-[#111c31] text-white shadow-xl transition-transform duration-300 ease-in-out lg:translate-x-0 lg:shadow-none ${
          open ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="flex h-20 shrink-0 items-center justify-between border-b border-white/10 px-5">
          <NavLink
            to="/"
            onClick={onClose}
            className="flex min-w-0 items-center gap-3"
          >
            <div className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-blue-500 font-black tracking-tight">
              CA
            </div>

            <div className="min-w-0">
              <p className="text-lg font-bold tracking-wide">CA SPHERE</p>
              <p className="whitespace-nowrap text-[9px] tracking-[.19em] text-slate-400">
                INTELLIGENCE PLATFORM
              </p>
            </div>
          </NavLink>

          <button
            type="button"
            onClick={onClose}
            aria-label="Close menu"
            className="rounded-lg p-2 text-slate-400 transition hover:bg-white/10 hover:text-white lg:hidden"
          >
            <X size={20} />
          </button>
        </div>

        <nav className="flex-1 space-y-8 overflow-y-auto overscroll-contain px-4 py-7">
          {groups.map(group => (
            <div key={group.label}>
              <p className="mb-3 px-3 text-[10px] font-bold tracking-[.18em] text-slate-500">
                {group.label}
              </p>

              <div className="space-y-1">
                {group.items.map(item => {
                  const Icon = item.icon

                  return (
                    <NavLink
                      key={item.to}
                      to={item.to}
                      end={item.to === '/'}
                      onClick={onClose}
                      className={({ isActive }) =>
                        `group flex items-center justify-between rounded-xl px-3 py-3 text-sm font-medium transition-all duration-200 ${
                          isActive
                            ? 'bg-blue-600 text-white shadow-lg shadow-blue-950/30'
                            : 'text-slate-300 hover:bg-white/5 hover:text-white'
                        }`
                      }
                    >
                      {({ isActive }) => (
                        <>
                          <span className="flex items-center gap-3">
                            <Icon size={18} />
                            {item.label}
                          </span>

                          <ChevronRight
                            size={15}
                            className={
                              isActive
                                ? 'opacity-100'
                                : 'opacity-0 group-hover:opacity-70'
                            }
                          />
                        </>
                      )}
                    </NavLink>
                  )
                })}
              </div>
            </div>
          ))}
        </nav>

        <div className="shrink-0 px-4 pb-4">
          <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
            <div className="flex items-center gap-2 text-sm font-semibold">
              <Sparkles size={16} className="text-blue-400" />
              AI Workspace
            </div>

            <p className="mt-2 text-xs leading-5 text-slate-400">
              Your accounting automation and financial intelligence workspace.
            </p>

            <div className="mt-3 flex items-center gap-2">
              <span className="h-2 w-2 rounded-full bg-emerald-400" />
              <span className="text-[11px] text-slate-400">
                Platform interface active
              </span>
            </div>
          </div>
        </div>

        <div className="shrink-0 border-t border-white/10 px-5 py-4 text-xs text-slate-500">
          CA SPHERE <span className="mx-1">·</span> v1.0
        </div>
      </aside>
    </>
  )
}