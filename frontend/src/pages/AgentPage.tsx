import { useParams } from 'react-router-dom'
import AgentWorkspace from '../components/AgentWorkspace'
import { autonomousAgents, copilots } from '../data/mockData'

export default function AgentPage({ type }: { type: 'autonomous' | 'copilot' }) {
  const { slug = '' } = useParams()
  const modules = type === 'autonomous' ? autonomousAgents : copilots
  const module = modules.find(item => item.slug === slug)
  if (!module) return <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center"><h2 className="text-xl font-bold">Module not found</h2><p className="mt-2 text-sm text-slate-500">Check the selected module and try again.</p></div>
  return <AgentWorkspace title={module.name} description={module.description} modulePath={module.slug}/>
}