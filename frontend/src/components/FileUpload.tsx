import { useRef, useState } from 'react'
import { FileUp, X, FileText } from 'lucide-react'

export default function FileUpload({ files, onChange }: { files: File[]; onChange: (files: File[]) => void }) {
  const inputRef = useRef<HTMLInputElement>(null)
  const [dragging, setDragging] = useState(false)
  const addFiles = (incoming: FileList | null) => { if (incoming) onChange([...files, ...Array.from(incoming)]) }
  return <div>
    <input ref={inputRef} type="file" multiple accept=".pdf,.xlsx,.xls,.csv,.doc,.docx" className="hidden" onChange={e => addFiles(e.target.files)}/>
    <div onDragOver={e => {e.preventDefault(); setDragging(true)}} onDragLeave={() => setDragging(false)} onDrop={e => {e.preventDefault(); setDragging(false); addFiles(e.dataTransfer.files)}} onClick={() => inputRef.current?.click()} className={`cursor-pointer rounded-2xl border-2 border-dashed p-8 text-center transition ${dragging ? 'border-blue-500 bg-blue-50' : 'border-slate-300 bg-slate-50 hover:border-blue-400 hover:bg-blue-50/40'}`}>
      <span className="mx-auto grid h-12 w-12 place-items-center rounded-xl bg-blue-100 text-blue-700"><FileUp size={23}/></span>
      <p className="mt-3 text-sm font-semibold text-slate-800">Drop files here or <span className="text-blue-700">browse</span></p>
      <p className="mt-1 text-xs text-slate-500">PDF, XLSX, XLS, CSV, DOC or DOCX</p>
    </div>
    {files.length > 0 && <div className="mt-3 space-y-2">{files.map((file, i) => <div key={`${file.name}-${i}`} className="flex items-center justify-between rounded-xl border border-slate-200 bg-white px-3 py-2"><div className="flex min-w-0 items-center gap-2"><FileText size={17} className="shrink-0 text-blue-600"/><span className="truncate text-sm text-slate-700">{file.name}</span><span className="shrink-0 text-xs text-slate-400">{(file.size / 1024).toFixed(0)} KB</span></div><button onClick={() => onChange(files.filter((_, index) => index !== i))} className="p-1 text-slate-400 hover:text-rose-600"><X size={16}/></button></div>)}</div>}
  </div>
}