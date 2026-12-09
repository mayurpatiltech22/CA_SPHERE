import { Bell, Menu, Search } from 'lucide-react'
import { useLocation } from 'react-router-dom'
import { autonomousAgents, copilots } from '../data/mockData'

const names: Record<string,string> = {
  '/': 'Dashboard', '/autonomous-agents': 'Autonomous Agents', '/copilots': 'CA Co-Pilots',
  '/clients': 'Client Management', '/history': 'Processing History', '/reports': 'Reports', '/login': 'Sign in'
}
export default function Topbar({ onMenu }: { onMenu: () => void }) {
  const location = useLocation()
  const pathParts = location.pathname.split('/').filter(Boolean)
  const slug = pathParts[1]
  const module = [...autonomousAgents, ...copilots].find(item => item.slug === slug)
  const title = names[location.pathname] || module?.name || 'Workspace'
  return <header className="sticky top-0 z-20 flex h-20 items-center justify-between border-b border-slate-200 bg-white/90 px-4 backdrop-blur md:px-8">
    <div className="flex items-center gap-3"><button onClick={onMenu} className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 lg:hidden"><Menu size={21}/></button><div><p className="text-xs text-slate-400">CA SPHERE / Workspace</p><h1 className="text-lg font-bold text-slate-900">{title}</h1></div></div>
    <div className="flex items-center gap-3"><div className="hidden items-center gap-2 rounded-xl bg-slate-100 px-3 py-2 text-sm text-slate-400 sm:flex"><Search size={16}/><span>Search workspace</span><kbd className="ml-5 rounded bg-white px-1.5 py-0.5 text-[10px]">⌘ K</kbd></div><button className="relative rounded-xl p-2.5 text-slate-500 hover:bg-slate-100"><Bell size={19}/><span className="absolute right-2 top-2 h-2 w-2 rounded-full bg-rose-500 ring-2 ring-white"/></button><div className="grid h-9 w-9 place-items-center rounded-full bg-blue-100 text-sm font-bold text-blue-700">CA</div></div>
  </header>
}