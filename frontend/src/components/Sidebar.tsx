import { NavLink } from 'react-router-dom'
import { Activity, Bot, BriefcaseBusiness, ChartNoAxesCombined, ClipboardList, FileBarChart, LayoutDashboard, Settings, ShieldCheck, Users, X } from 'lucide-react'

const groups = [
  { label: 'WORKSPACE', items: [
    { to: '/', label: 'Dashboard', icon: LayoutDashboard },
    { to: '/autonomous-agents', label: 'Autonomous Agents', icon: Bot },
    { to: '/copilots', label: 'CA Co-Pilots', icon: ShieldCheck },
  ]},
  { label: 'MANAGEMENT', items: [
    { to: '/clients', label: 'Client Management', icon: Users },
    { to: '/history', label: 'Processing History', icon: Activity },
    { to: '/reports', label: 'Reports', icon: FileBarChart },
  ]},
]

export default function Sidebar({ open, onClose }: { open: boolean; onClose: () => void }) {
  return <>
    {open && <button aria-label="Close menu" onClick={onClose} className="fixed inset-0 z-30 bg-slate-950/40 lg:hidden"/>}
    <aside className={`fixed inset-y-0 left-0 z-40 flex w-[260px] flex-col bg-[#111c31] text-white transition-transform lg:translate-x-0 ${open ? 'translate-x-0' : '-translate-x-full'}`} style={{width:260}}>
      <div className="flex h-20 items-center justify-between border-b border-white/10 px-6">
        <div className="flex items-center gap-3"><div className="grid h-10 w-10 place-items-center rounded-xl bg-blue-500 font-black tracking-tight">CA</div><div><p className="text-lg font-bold tracking-wide">CA SPHERE</p><p className="text-[10px] tracking-[.22em] text-slate-400">INTELLIGENCE PLATFORM</p></div></div>
        <button onClick={onClose} className="lg:hidden"><X size={20}/></button>
      </div>
      <nav className="flex-1 space-y-7 overflow-y-auto px-4 py-7">
        {groups.map(group => <div key={group.label}><p className="mb-3 px-3 text-[10px] font-bold tracking-[.18em] text-slate-500">{group.label}</p><div className="space-y-1">{group.items.map(item => {
          const Icon = item.icon
          return <NavLink key={item.to} to={item.to} end={item.to === '/'} onClick={onClose} className={({isActive}) => `flex items-center gap-3 rounded-xl px-3 py-3 text-sm font-medium transition ${isActive ? 'bg-blue-600 text-white shadow-lg shadow-blue-950/30' : 'text-slate-300 hover:bg-white/5 hover:text-white'}`}><Icon size={18}/>{item.label}</NavLink>
        })}</div></div>)}
      </nav>
      <div className="m-4 rounded-2xl border border-white/10 bg-white/5 p-4"><div className="flex items-center gap-2 text-sm font-semibold"><Settings size={16}/> Workspace settings</div><p className="mt-2 text-xs leading-5 text-slate-400">Configure your platform integrations and preferences.</p></div>
      <div className="border-t border-white/10 p-4 text-xs text-slate-500">CA SPHERE · v1.0</div>
    </aside>
  </>
}