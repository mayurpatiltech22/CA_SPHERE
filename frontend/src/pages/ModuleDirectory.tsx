import PageHeader from '../components/PageHeader'
import ModuleCard from '../components/ModuleCard'

export default function ModuleDirectory({ title, description, modules, basePath }: { title: string; description: string; modules: {slug:string;name:string;description:string;icon:string;tag:string}[]; basePath: string }) {
  return <div className="space-y-5"><PageHeader title={title} description={description}/><div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-blue-100 bg-blue-50 px-4 py-3"><p className="text-sm text-blue-900"><strong>{modules.length} modules available.</strong> Select any card to open its dedicated workspace.</p><span className="text-xs font-semibold text-blue-700">Click a module to explore →</span></div><div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">{modules.map(module=><ModuleCard key={module.slug} module={module} basePath={basePath}/>)}</div></div>
}