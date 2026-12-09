import type { LucideIcon } from 'lucide-react'

export default function StatCard({ title, value, note, icon: Icon, tone }: {
  title: string; value: string | number; note: string; icon: LucideIcon; tone: 'blue' | 'green' | 'amber' | 'violet'
}) {
  const tones = {
    blue: 'bg-blue-50 text-blue-700',
    green: 'bg-emerald-50 text-emerald-700',
    amber: 'bg-amber-50 text-amber-700',
    violet: 'bg-violet-50 text-violet-700',
  }
  return <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
    <div className="flex items-start justify-between">
      <div><p className="text-sm font-medium text-slate-500">{title}</p><p className="mt-3 text-3xl font-bold tracking-tight text-slate-900">{value}</p></div>
      <span className={`rounded-xl p-3 ${tones[tone]}`}><Icon size={21}/></span>
    </div>
    <p className="mt-3 text-xs text-slate-500">{note}</p>
  </div>
}