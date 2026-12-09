import { useState } from 'react'
import { Plus, Search } from 'lucide-react'
import PageHeader from '../components/PageHeader'
import StatusBadge from '../components/StatusBadge'
import { clients as initialClients } from '../data/mockData'

export default function Clients() {
  const [query, setQuery] = useState('')
  const filtered = initialClients.filter(c => `${c.name} ${c.email} ${c.id}`.toLowerCase().includes(query.toLowerCase()))
  return <div><PageHeader title="Client management" description="View and organise your client directory." action={<button onClick={() => alert('Connect this action to your client creation API.')} className="inline-flex items-center gap-2 rounded-xl bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-blue-700"><Plus size={17}/> Add client</button>}/><div className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm"><div className="border-b border-slate-100 p-4"><div className="flex max-w-sm items-center gap-2 rounded-xl border border-slate-200 px-3 py-2"><Search size={16} className="text-slate-400"/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search clients..." className="w-full text-sm outline-none"/></div></div><div className="overflow-x-auto"><table className="w-full min-w-[600px] text-left text-sm"><thead className="bg-slate-50 text-xs uppercase text-slate-500"><tr>{['Client ID','Client name','Email','Type','Status'].map(h=><th key={h} className="px-5 py-3 font-semibold">{h}</th>)}</tr></thead><tbody className="divide-y divide-slate-100">{filtered.map(c=><tr key={c.id}><td className="px-5 py-4 font-semibold text-blue-700">{c.id}</td><td className="px-5 py-4 font-semibold text-slate-800">{c.name}</td><td className="px-5 py-4 text-slate-500">{c.email}</td><td className="px-5 py-4 text-slate-600">{c.category}</td><td className="px-5 py-4"><StatusBadge status={c.status}/></td></tr>)}</tbody></table></div></div></div>
}