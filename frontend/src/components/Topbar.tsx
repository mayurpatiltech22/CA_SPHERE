import { useEffect, useMemo, useRef, useState } from 'react'
import {
  Bell,
  Menu,
  Search,
  LogOut,
  X,
  LayoutDashboard,
  Users,
  History,
  FileText,
  Bot,
  ChevronDown,
  Command,
} from 'lucide-react'

import { useLocation, useNavigate } from 'react-router-dom'
import { autonomousAgents, copilots } from '../data/mockData'
import { supabase } from '../services/supabase'

const names: Record<string, string> = {
  '/': 'Dashboard',
  '/autonomous-agents': 'Autonomous Agents',
  '/copilots': 'CA Co-Pilots',
  '/clients': 'Client Management',
  '/history': 'Processing History',
  '/reports': 'Reports',
  '/login': 'Sign in',
}

const pages = [
  { name: 'Dashboard', path: '/', category: 'Pages', icon: LayoutDashboard },
  { name: 'Autonomous Agents', path: '/autonomous-agents', category: 'Pages', icon: Bot },
  { name: 'CA Co-Pilots', path: '/copilots', category: 'Pages', icon: Bot },
  { name: 'Client Management', path: '/clients', category: 'Pages', icon: Users },
  { name: 'Processing History', path: '/history', category: 'Pages', icon: History },
  { name: 'Reports', path: '/reports', category: 'Pages', icon: FileText },
]

export default function Topbar({ onMenu }: { onMenu: () => void }) {
  const location = useLocation()
  const navigate = useNavigate()

  const [busy, setBusy] = useState(false)
  const [search, setSearch] = useState('')
  const [searchOpen, setSearchOpen] = useState(false)
  const [notificationsOpen, setNotificationsOpen] = useState(false)
  const [profileOpen, setProfileOpen] = useState(false)

  const searchRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLInputElement>(null)

  const pathParts = location.pathname.split('/').filter(Boolean)
  const slug = pathParts[1]

  const module = [...autonomousAgents, ...copilots].find(
    item => item.slug === slug
  )

  const title = names[location.pathname] || module?.name || 'Workspace'

  const searchResults = useMemo(() => {
    const query = search.trim().toLowerCase()

    const moduleResults = [
      ...autonomousAgents.map(item => ({
        name: item.name,
        path: `/autonomous-agents/${item.slug}`,
        category: 'Autonomous Agent',
      })),
      ...copilots.map(item => ({
        name: item.name,
        path: `/copilots/${item.slug}`,
        category: 'CA Co-Pilot',
      })),
    ]

    const allResults = [
      ...pages.map(item => ({
        name: item.name,
        path: item.path,
        category: item.category,
      })),
      ...moduleResults,
    ]

    if (!query) return allResults.slice(0, 6)

    return allResults
      .filter(item =>
        item.name.toLowerCase().includes(query) ||
        item.category.toLowerCase().includes(query)
      )
      .slice(0, 8)
  }, [search])

  useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault()
        setSearchOpen(true)
        setNotificationsOpen(false)
        setProfileOpen(false)
        setTimeout(() => inputRef.current?.focus(), 0)
      }

      if (event.key === 'Escape') {
        setSearchOpen(false)
        setNotificationsOpen(false)
        setProfileOpen(false)
      }
    }

    window.addEventListener('keydown', handleKeyDown)

    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [])

  useEffect(() => {
    const handleOutsideClick = (event: MouseEvent) => {
      if (
        searchRef.current &&
        !searchRef.current.contains(event.target as Node)
      ) {
        setSearchOpen(false)
      }
    }

    document.addEventListener('mousedown', handleOutsideClick)

    return () => document.removeEventListener('mousedown', handleOutsideClick)
  }, [])

  const openPage = (path: string) => {
    navigate(path)
    setSearch('')
    setSearchOpen(false)
    setNotificationsOpen(false)
    setProfileOpen(false)
  }

  const logout = async () => {
    if (!supabase || busy) return

    setBusy(true)

    try {
      const { error } = await supabase.auth.signOut()

      if (error) throw error

      navigate('/login', { replace: true })
    } catch (error) {
      window.alert(
        error instanceof Error ? error.message : 'Unable to sign out.'
      )
    } finally {
      setBusy(false)
    }
  }

  return (
    <header className="sticky top-0 z-30 flex h-20 items-center justify-between border-b border-slate-200 bg-white/95 px-4 backdrop-blur-md md:px-8">

      {/* LEFT SECTION */}

      <div className="flex min-w-0 items-center gap-3">

        <button
          type="button"
          onClick={onMenu}
          aria-label="Open navigation menu"
          className="rounded-lg p-2 text-slate-600 transition hover:bg-slate-100 lg:hidden"
        >
          <Menu size={21} />
        </button>

        <div className="min-w-0">
          <p className="hidden text-xs text-slate-400 sm:block">
            CA SPHERE / Workspace
          </p>

          <h1 className="truncate text-lg font-bold text-slate-900">
            {title}
          </h1>
        </div>

      </div>

      {/* RIGHT SECTION */}

      <div className="flex items-center gap-2 sm:gap-3">

        {/* SEARCH */}

        <div ref={searchRef} className="relative">

          <div
            onClick={() => {
              setSearchOpen(true)
              setNotificationsOpen(false)
              setProfileOpen(false)
            }}
            className="flex cursor-text items-center gap-2 rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 transition hover:border-blue-300 hover:bg-white sm:w-64"
          >

            <Search size={17} className="shrink-0 text-slate-400" />

            <input
              ref={inputRef}
              type="text"
              value={search}
              placeholder="Search workspace..."
              onFocus={() => {
                setSearchOpen(true)
                setNotificationsOpen(false)
                setProfileOpen(false)
              }}
              onChange={event => setSearch(event.target.value)}
              onKeyDown={event => {
                if (event.key === 'Enter' && searchResults.length > 0) {
                  openPage(searchResults[0].path)
                }
              }}
              className="w-28 bg-transparent text-sm text-slate-700 outline-none placeholder:text-slate-400 sm:w-full"
            />

            <kbd className="hidden items-center gap-1 rounded border border-slate-200 bg-white px-1.5 py-0.5 text-[10px] text-slate-400 md:flex">
              <Command size={10} /> K
            </kbd>

            {search && (
              <button
                type="button"
                aria-label="Clear search"
                onClick={event => {
                  event.stopPropagation()
                  setSearch('')
                  inputRef.current?.focus()
                }}
                className="text-slate-400 hover:text-slate-700"
              >
                <X size={15} />
              </button>
            )}

          </div>

          {searchOpen && (
            <div className="absolute right-0 top-14 z-50 w-[min(340px,90vw)] overflow-hidden rounded-xl border border-slate-200 bg-white shadow-xl">

              <div className="border-b border-slate-100 px-4 py-3">
                <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                  {search ? 'Search Results' : 'Quick Navigation'}
                </p>
              </div>

              <div className="max-h-80 overflow-y-auto p-2">

                {searchResults.length > 0 ? (
                  searchResults.map((item, index) => (
                    <button
                      key={`${item.path}-${index}`}
                      type="button"
                      onClick={() => openPage(item.path)}
                      className="flex w-full items-center justify-between rounded-lg px-3 py-3 text-left transition hover:bg-blue-50"
                    >

                      <div className="flex items-center gap-3">

                        <div className="grid h-9 w-9 place-items-center rounded-lg bg-slate-100 text-slate-600">
                          <Search size={16} />
                        </div>

                        <div>
                          <p className="text-sm font-semibold text-slate-800">
                            {item.name}
                          </p>

                          <p className="text-xs text-slate-400">
                            {item.category}
                          </p>
                        </div>

                      </div>

                      <span className="text-xs text-slate-300">
                        Open →
                      </span>

                    </button>
                  ))
                ) : (
                  <div className="py-8 text-center">
                    <Search className="mx-auto text-slate-300" size={25} />
                    <p className="mt-3 text-sm font-medium text-slate-600">
                      No results found
                    </p>
                    <p className="mt-1 text-xs text-slate-400">
                      Try another module or page name.
                    </p>
                  </div>
                )}

              </div>

              <div className="border-t border-slate-100 px-4 py-2">
                <p className="text-[11px] text-slate-400">
                  Press Enter to open the first result · Esc to close
                </p>
              </div>

            </div>
          )}

        </div>

        {/* NOTIFICATIONS */}

        <div className="relative">

          <button
            type="button"
            aria-label="Notifications"
            aria-expanded={notificationsOpen}
            onClick={() => {
              setNotificationsOpen(!notificationsOpen)
              setSearchOpen(false)
              setProfileOpen(false)
            }}
            className={`relative rounded-xl p-2.5 transition ${
              notificationsOpen
                ? 'bg-blue-50 text-blue-600'
                : 'text-slate-500 hover:bg-slate-100'
            }`}
          >
            <Bell size={19} />

          </button>

          {notificationsOpen && (
            <div className="absolute right-0 top-14 z-50 w-[min(320px,90vw)] overflow-hidden rounded-xl border border-slate-200 bg-white shadow-xl">

              <div className="flex items-center justify-between border-b border-slate-100 px-4 py-4">
                <h3 className="font-bold text-slate-800">
                  Notifications
                </h3>

                <button
                  type="button"
                  onClick={() => setNotificationsOpen(false)}
                  className="text-slate-400 hover:text-slate-700"
                >
                  <X size={17} />
                </button>
              </div>

              <div className="px-5 py-10 text-center">

                <div className="mx-auto grid h-12 w-12 place-items-center rounded-full bg-slate-100 text-slate-400">
                  <Bell size={22} />
                </div>

                <p className="mt-4 text-sm font-semibold text-slate-700">
                  No notifications yet
                </p>

                <p className="mt-1 text-xs leading-5 text-slate-400">
                  Processing updates and important alerts will appear here
                  when notification services are connected.
                </p>

              </div>

            </div>
          )}

        </div>

        {/* PROFILE */}

        <div className="relative">

          <button
            type="button"
            aria-label="Open profile menu"
            aria-expanded={profileOpen}
            onClick={() => {
              setProfileOpen(!profileOpen)
              setSearchOpen(false)
              setNotificationsOpen(false)
            }}
            className="flex items-center gap-2 rounded-xl p-1.5 transition hover:bg-slate-100"
          >

            <div className="grid h-9 w-9 place-items-center rounded-full bg-blue-100 text-sm font-bold text-blue-700">
              CA
            </div>

            <ChevronDown
              size={15}
              className="hidden text-slate-400 sm:block"
            />

          </button>

          {profileOpen && (
            <div className="absolute right-0 top-14 z-50 w-52 overflow-hidden rounded-xl border border-slate-200 bg-white py-2 shadow-xl">

              <div className="border-b border-slate-100 px-4 py-3">
                <p className="text-sm font-semibold text-slate-800">
                  CA SPHERE
                </p>
                <p className="text-xs text-slate-400">
                  Signed-in account
                </p>
              </div>

              <button
                type="button"
                onClick={logout}
                disabled={busy}
                className="flex w-full items-center gap-3 px-4 py-3 text-sm font-medium text-rose-600 transition hover:bg-rose-50 disabled:opacity-50"
              >
                <LogOut size={17} />
                {busy ? 'Signing out...' : 'Sign out'}
              </button>

            </div>
          )}

        </div>

      </div>

    </header>
  )
}