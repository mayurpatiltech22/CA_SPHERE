import { useEffect, useState } from 'react'
import { Activity, Bot, BriefcaseBusiness, CheckCircle2, Clock3, FileCheck2, ShieldAlert, Sparkles } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import PageHeader from '../components/PageHeader'
import StatCard from '../components/StatCard'
import ActivityTable from '../components/ActivityTable'
import { api } from '../services/api'

const chartData = [{day:'Mon',jobs:34},{day:'Tue',jobs:48},{day:'Wed',jobs:41},{day:'Thu',jobs:62},{day:'Fri',jobs:55},{day:'Sat',jobs:28},{day:'Sun',jobs:39}]
export default function Dashboard() {
  const [stats, setStats] = useState({clients:128,jobs:542,completed:486,review:56,agents:5,copilots:6})
  useEffect(() => { api.get('/api/dashboard/stats').then(({data}) => setStats(s => ({...s,...data}))).catch(() => undefined) }, [])
  return <div className="space-y-7">
    <PageHeader title="Dashboard overview" description="Monitor your CA practice operations and AI-powered workflows." action={<span className="inline-flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 px-3 py-2 text-xs font-semibold text-emerald-700"><span className="h-2 w-2 rounded-full bg-emerald-500"/> Workspace overview</span>}/>
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <StatCard title="Total clients" value={stats.clients} note="Registered client accounts" icon={BriefcaseBusiness} tone="blue"/>
      <StatCard title="Processing jobs" value={stats.jobs} note="All-time submitted jobs" icon={Activity} tone="violet"/>
      <StatCard title="Completed jobs" value={stats.completed} note="Successfully completed" icon={CheckCircle2} tone="green"/>
      <StatCard title="Requires review" value={stats.review} note="Needs attention" icon={ShieldAlert} tone="amber"/>
    </div>
    <div className="grid gap-4 md:grid-cols-2">
      <div className="flex items-center justify-between rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"><div><p className="text-sm text-slate-500">Autonomous agents</p><p className="mt-1 text-2xl font-bold text-slate-900">{stats.agents} <span className="text-sm font-medium text-slate-400">modules</span></p><p className="mt-2 text-xs text-slate-500">Automated accounting workflows</p></div><span className="rounded-xl bg-blue-50 p-3 text-blue-700"><Bot size={24}/></span></div>
      <div className="flex items-center justify-between rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"><div><p className="text-sm text-slate-500">Available co-pilots</p><p className="mt-1 text-2xl font-bold text-slate-900">{stats.copilots} <span className="text-sm font-medium text-slate-400">modules</span></p><p className="mt-2 text-xs text-slate-500">AI-assisted financial insights</p></div><span className="rounded-xl bg-violet-50 p-3 text-violet-700"><Sparkles size={24}/></span></div>
    </div>
    <div className="grid gap-6 xl:grid-cols-[1.4fr_1fr]">
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"><div className="mb-5"><h3 className="font-bold text-slate-900">Processing activity</h3><p className="mt-1 text-xs text-slate-500">Jobs processed over the last seven days · sample data</p></div><div className="h-64"><ResponsiveContainer width="100%" height="100%"><BarChart data={chartData}><CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e9edf4"/><XAxis dataKey="day" axisLine={false} tickLine={false} tick={{fill:'#94a3b8',fontSize:12}}/><YAxis axisLine={false} tickLine={false} tick={{fill:'#94a3b8',fontSize:12}}/><Tooltip cursor={{fill:'#f1f5f9'}}/><Bar dataKey="jobs" fill="#3977e8" radius={[6,6,0,0]} maxBarSize={36}/></BarChart></ResponsiveContainer></div></section>
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"><h3 className="font-bold text-slate-900">Workspace health</h3><p className="mt-1 text-xs text-slate-500">Illustrative job distribution</p><div className="mt-7 space-y-5">{[{label:'Completed',value:89,color:'bg-emerald-500',count:'486'},{label:'Review required',value:10,color:'bg-amber-500',count:'56'},{label:'Other / pending',value:1,color:'bg-slate-400',count:'6'}].map(x=><div key={x.label}><div className="mb-2 flex justify-between text-sm"><span className="text-slate-600">{x.label}</span><span className="font-semibold text-slate-800">{x.count}</span></div><div className="h-2 rounded-full bg-slate-100"><div className={`h-2 rounded-full ${x.color}`} style={{width:`${x.value}%`}}/></div></div>)}</div><div className="mt-8 rounded-xl bg-blue-50 p-4"><div className="flex items-center gap-2 text-sm font-semibold text-blue-800"><Clock3 size={17}/> Keep your queue moving</div><p className="mt-1 text-xs leading-5 text-blue-700">Review flagged items and confirm results before sharing reports with clients.</p></div></section>
    </div>
    <ActivityTable/>
    <p className="text-xs text-slate-400">Dashboard values are sample/demo values unless returned by a connected backend endpoint.</p>
  </div>
}