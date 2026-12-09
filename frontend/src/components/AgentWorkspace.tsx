import { useState } from 'react'
import { Link } from 'react-router-dom'
import { AlertCircle, CheckCircle2, Download, Play, ShieldCheck } from 'lucide-react'
import { clients } from '../data/mockData'
import FileUpload from './FileUpload'
import ProcessingSteps from './ProcessingSteps'
import ResultTable from './ResultTable'
import { uploadForProcessing } from '../services/api'

export default function AgentWorkspace({ title, description, modulePath }: { title: string; description: string; modulePath: string }) {
  const [clientId, setClientId] = useState(clients[0]?.id || '')
  const [files, setFiles] = useState<File[]>([])
  const [status, setStatus] = useState<'idle'|'validating'|'processing'|'done'|'error'>('idle')
  const [message, setMessage] = useState('')
  const [result, setResult] = useState<Record<string, unknown> | null>(null)
  const [busy, setBusy] = useState(false)
  const step = status === 'idle' ? (files.length ? 2 : 0) : status === 'validating' ? 3 : status === 'processing' ? 4 : status === 'done' ? 7 : 3

  const start = async () => {
    if (!clientId) { setMessage('Please select a client.'); return }
    if (!files.length) { setMessage('Please upload at least one document.'); return }
    setBusy(true); setStatus('validating'); setMessage('Checking selected files...')
    const invalid = files.filter(f => f.size > 20 * 1024 * 1024)
    if (invalid.length) { setStatus('error'); setMessage('Each file must be smaller than 20 MB.'); setBusy(false); return }
    setStatus('processing'); setMessage('Sending documents to the backend. If the API is not connected, demo mode will be used.')
    try {
      const response = await uploadForProcessing(modulePath, clientId, files)
      setResult(response.data && typeof response.data === 'object' ? response.data : { status: 'Accepted' })
      setStatus('done'); setMessage('Processing request completed successfully.')
    } catch {
      setResult({ mode: 'Demo preview', files_received: files.length, client: clients.find(c => c.id === clientId)?.name, note: 'Backend endpoint was unavailable. Connect the matching FastAPI route to process real documents.' })
      setStatus('done'); setMessage('Demo preview generated. No documents were processed by the backend.')
    } finally { setBusy(false) }
  }

  const download = () => {
    const content = JSON.stringify(result || { title, status }, null, 2)
    const blob = new Blob([content], { type: 'application/json' })
    const url = URL.createObjectURL(blob); const a = document.createElement('a')
    a.href = url; a.download = `${modulePath}-report.json`; a.click(); URL.revokeObjectURL(url)
  }

  const directoryPath = ['ledger-analysis','expense-classification','gst-exception','tax-computation','audit-risk','financial-analysis'].includes(modulePath) ? '/copilots' : '/autonomous-agents'

  return <div className="space-y-6">
    <div className="flex flex-wrap items-center justify-between gap-3">
      <div className="flex flex-wrap items-center gap-2 text-xs font-medium text-slate-500">
        <Link to="/" className="hover:text-blue-700">Dashboard</Link><span>/</span>
        <Link to={directoryPath} className="hover:text-blue-700">{directoryPath === '/copilots' ? 'CA Co-Pilots' : 'Autonomous Agents'}</Link><span>/</span>
        <span className="text-slate-800">{title}</span>
      </div>
      <div className="flex gap-2">
        <Link to={directoryPath} className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50">← All modules</Link>
        <Link to="/" className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50">Dashboard</Link>
      </div>
    </div>
    <div><h2 className="text-2xl font-bold text-slate-900">{title}</h2><p className="mt-1 text-sm text-slate-500">{description}</p></div>
    <div className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-xs leading-5 text-amber-800">
      <strong>Demo workspace:</strong> This screen demonstrates the workflow UI. Real document processing requires the matching backend endpoint to be connected and verified.
    </div>
    <ProcessingSteps active={step}/>
    <div className="grid gap-6 xl:grid-cols-[minmax(0,1.5fr)_minmax(280px,.8fr)]">
      <div className="space-y-6">
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"><div className="mb-4 flex items-center gap-2"><span className="rounded-lg bg-blue-50 p-2 text-blue-700"><ShieldCheck size={18}/></span><div><h3 className="font-bold text-slate-900">Select client</h3><p className="text-xs text-slate-500">Choose the client associated with this task</p></div></div>
          <select value={clientId} onChange={e => setClientId(e.target.value)} className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100">{clients.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}</select>
        </section>
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"><div className="mb-4"><h3 className="font-bold text-slate-900">Upload documents</h3><p className="mt-1 text-xs text-slate-500">Select source documents for this workflow</p></div><FileUpload files={files} onChange={setFiles}/></section>
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"><div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center"><div><h3 className="font-bold text-slate-900">Validate & start processing</h3><p className="mt-1 text-xs text-slate-500">Maximum file size: 20 MB per file</p></div><button disabled={busy} onClick={start} className="inline-flex items-center justify-center gap-2 rounded-xl bg-blue-600 px-5 py-3 text-sm font-semibold text-white shadow-sm hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"><Play size={16}/>{busy ? 'Processing...' : 'Start Processing'}</button></div>
          {message && <div className={`mt-4 flex items-start gap-2 rounded-xl p-3 text-sm ${status === 'error' ? 'bg-rose-50 text-rose-700' : status === 'done' ? 'bg-emerald-50 text-emerald-700' : 'bg-blue-50 text-blue-700'}`}>{status === 'done' ? <CheckCircle2 size={18}/> : <AlertCircle size={18}/>}<span>{message}</span></div>}
        </section>
      </div>
      <div className="space-y-6">
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"><h3 className="font-bold text-slate-900">Processing status</h3><div className="mt-5 flex items-center gap-3"><span className={`h-3 w-3 rounded-full ${status === 'done' ? 'bg-emerald-500' : status === 'error' ? 'bg-rose-500' : status === 'processing' ? 'animate-pulse bg-blue-500' : 'bg-slate-300'}`}/><span className="text-sm font-medium text-slate-700">{status === 'idle' ? 'Waiting for documents' : status === 'validating' ? 'Validating files' : status === 'processing' ? 'Processing' : status === 'done' ? 'Completed / Demo preview' : 'Needs attention'}</span></div><div className="mt-4 h-2 overflow-hidden rounded-full bg-slate-100"><div className={`h-full rounded-full transition-all ${status === 'done' ? 'w-full bg-emerald-500' : status === 'processing' ? 'w-2/3 bg-blue-500' : status === 'validating' ? 'w-1/3 bg-blue-500' : 'w-0'}`}/></div><p className="mt-3 text-xs text-slate-500">Status updates are local to this page unless your API returns job tracking data.</p></section>
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"><h3 className="font-bold text-slate-900">Exceptions</h3><div className="mt-4 rounded-xl bg-amber-50 p-3 text-sm text-amber-800">Exceptions from the backend will appear here for review.</div></section>
      </div>
    </div>
    {result && <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"><div className="mb-4 flex items-center justify-between gap-3"><div><h3 className="font-bold text-slate-900">Results</h3><p className="mt-1 text-xs text-slate-500">Response returned by the processing request</p></div><button onClick={download} className="inline-flex items-center gap-2 rounded-lg border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"><Download size={16}/> Download report</button></div><ResultTable title="Processing response" rows={Object.entries(result).map(([key, value]) => ({ label: key.replaceAll('_', ' '), value: typeof value === 'string' ? value : JSON.stringify(value) }))}/></section>}
  </div>
}