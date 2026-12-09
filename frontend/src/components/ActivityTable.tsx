import { ArrowUpRight } from 'lucide-react'
import { activities } from '../data/mockData'
import StatusBadge from './StatusBadge'

export default function ActivityTable() {
  return <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm"><div className="flex items-center justify-between border-b border-slate-100 px-5 py-4"><div><h3 className="font-bold text-slate-900">Recent processing activity</h3><p className="mt-1 text-xs text-slate-500">Latest jobs across your workspace</p></div><span className="rounded-lg p-2 text-slate-400"><ArrowUpRight size={18}/></span></div>
    <div className="overflow-x-auto"><table className="w-full min-w-[650px] text-left text-sm"><thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500"><tr><th className="px-5 py-3 font-semibold">Job ID</th><th className="px-5 py-3 font-semibold">Client</th><th className="px-5 py-3 font-semibold">Processing task</th><th className="px-5 py-3 font-semibold">Date</th><th className="px-5 py-3 font-semibold">Status</th></tr></thead><tbody className="divide-y divide-slate-100">{activities.map(a => <tr key={a.id} className="hover:bg-slate-50/70"><td className="px-5 py-4 font-semibold text-blue-700">{a.id}</td><td className="px-5 py-4 font-medium text-slate-800">{a.client}</td><td className="px-5 py-4 text-slate-600">{a.task}</td><td className="px-5 py-4 text-slate-500">{a.date}</td><td className="px-5 py-4"><StatusBadge status={a.status}/></td></tr>)}</tbody></table></div>
  </div>
}