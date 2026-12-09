import { ArrowUpRight, AlertTriangle, BookOpen, Calculator, ChartNoAxesCombined, FileText, Landmark, Receipt, Scale, ShieldCheck, Tags, Wallet } from 'lucide-react'
import { Link } from 'react-router-dom'

const icons: Record<string, typeof Landmark> = {
  landmark: Landmark, chart: ChartNoAxesCombined, receipt: Receipt, file: FileText, wallet: Wallet, scale: Scale,
  book: BookOpen, tags: Tags, shield: ShieldCheck, calculator: Calculator, alert: AlertTriangle, trending: ChartNoAxesCombined,
}
export default function ModuleCard({ module, basePath }: { module: { slug: string; name: string; description: string; icon: string; tag: string }; basePath: string }) {
  const Icon = icons[module.icon] || FileText
  return <Link to={`${basePath}/${module.slug}`} aria-label={`Open ${module.name} workspace`} className="group rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:-translate-y-0.5 hover:border-blue-200 hover:shadow-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2">
    <div className="flex items-start justify-between"><span className="rounded-xl bg-blue-50 p-3 text-blue-700"><Icon size={22}/></span><ArrowUpRight size={18} className="text-slate-300 transition group-hover:text-blue-600"/></div>
    <p className="mt-5 text-base font-bold text-slate-900">{module.name}</p><p className="mt-2 min-h-[42px] text-sm leading-6 text-slate-500">{module.description}</p>
    <div className="mt-4"><span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-600">{module.tag}</span></div>
  </Link>
}