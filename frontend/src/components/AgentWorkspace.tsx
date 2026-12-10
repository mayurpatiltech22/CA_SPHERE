import { useState } from 'react'
import axios from 'axios'
import { Link } from 'react-router-dom'
import {
  AlertCircle,
  CheckCircle2,
  Download,
  Play,
  ShieldCheck,
} from 'lucide-react'

import { clients } from '../data/mockData'
import FileUpload from './FileUpload'
import ProcessingSteps from './ProcessingSteps'
import ResultTable from './ResultTable'

import {
  processBankReconciliation,
  downloadBankReconciliationReport,
  downloadCopilotReport,
  analyzeLedger,
  classifyExpenses,
  reconcileGSTExceptions,
  computeTax,
  analyzeAuditRisk,
  analyzeFinancialRatios,
  type TaxComputationPayload,
} from '../services/api'

const copilotModules = [
  'ledger-analysis',
  'expense-classification',
  'gst-exception',
  'tax-computation',
  'audit-risk',
  'financial-analysis',
]

const financialFields = [
  'current_assets',
  'current_liabilities',
  'inventory',
  'total_debt',
  'equity',
  'revenue',
  'gross_profit',
  'net_profit',
  'total_assets',
]

const initialFinancialValues: Record<string, string> = {
  current_assets: '100000',
  current_liabilities: '50000',
  inventory: '20000',
  total_debt: '40000',
  equity: '60000',
  revenue: '200000',
  gross_profit: '80000',
  net_profit: '30000',
  total_assets: '150000',
}

export default function AgentWorkspace({
  title,
  description,
  modulePath,
}: {
  title: string
  description: string
  modulePath: string
}) {
  const [clientId, setClientId] = useState(clients[0]?.id || '')
  const [files, setFiles] = useState<File[]>([])

  const [status, setStatus] = useState<
    'idle' | 'validating' | 'processing' | 'done' | 'error'
  >('idle')

  const [message, setMessage] = useState('')
  const [result, setResult] = useState<Record<string, unknown> | null>(null)
  const [busy, setBusy] = useState(false)
  const [downloading, setDownloading] = useState(false)

  const [grossIncome, setGrossIncome] = useState('1000000')
  const [deduction80C, setDeduction80C] = useState('100000')
  const [deduction80D, setDeduction80D] = useState('25000')
  const [otherDeductions, setOtherDeductions] = useState('0')
  const [allowedLimits, setAllowedLimits] = useState('')
  const [taxSlabs, setTaxSlabs] = useState('')

  const [financialValues, setFinancialValues] = useState(
    initialFinancialValues
  )

  const isBankReconciliation = modulePath === 'bank-reconciliation'

  const isCopilot = copilotModules.includes(modulePath)

  const isTaxComputation = modulePath === 'tax-computation'

  const isFinancialAnalysis = modulePath === 'financial-analysis'

  const isFileBasedCopilot =
    isCopilot && !isTaxComputation && !isFinancialAnalysis

  const step =
    status === 'idle'
      ? files.length ? 2 : 0
      : status === 'validating'
        ? 3
        : status === 'processing'
          ? 4
          : status === 'done'
            ? 7
            : 3

  const directoryPath = isCopilot
    ? '/copilots'
    : '/autonomous-agents'

  const getErrorMessage = (error: unknown): string => {
    if (axios.isAxiosError(error)) {
      const detail = error.response?.data?.detail

      if (typeof detail === 'string') return detail

      if (detail) return JSON.stringify(detail)

      if (error.response?.status === 401) {
        return 'Authentication failed. Please log in again.'
      }

      if (error.response?.status === 404) {
        return 'Backend endpoint not found. Check the FastAPI route.'
      }

      if (error.response?.status === 422) {
        return 'Invalid request. Check the input fields and uploaded files.'
      }

      return error.message
    }

    return error instanceof Error
      ? error.message
      : 'An unexpected error occurred.'
  }

  const updateFinancialValue = (field: string, value: string) => {
    setFinancialValues(previous => ({
      ...previous,
      [field]: value,
    }))
  }

  const start = async () => {
    setMessage('')
    setResult(null)

    if (
      isBankReconciliation ||
      isFileBasedCopilot
    ) {
      const expectedFiles = modulePath === 'gst-exception' ? 2 : 1

      if (isBankReconciliation && files.length !== 2) {
        setStatus('error')
        setMessage(
          'Upload exactly two files: bank statement first and ledger second.'
        )
        return
      }

      if (isFileBasedCopilot && files.length !== expectedFiles) {
        setStatus('error')
        setMessage(
          `Please upload exactly ${expectedFiles} file(s) for this module.`
        )
        return
      }

      const invalid = files.filter(
        file => file.size > 20 * 1024 * 1024
      )

      if (invalid.length) {
        setStatus('error')
        setMessage('Each file must be smaller than 20 MB.')
        return
      }

      const unsupported = files.filter(
        file =>
          !['csv', 'xlsx', 'xls'].includes(
            file.name.split('.').pop()?.toLowerCase() || ''
          )
      )

      if (unsupported.length) {
        setStatus('error')
        setMessage('Only CSV and Excel files are supported.')
        return
      }
    }

    setBusy(true)
    setStatus('validating')
    setMessage('Validating your inputs...')

    try {
      setStatus('processing')
      setMessage('Processing through the CA_SPHERE backend...')

      let response

      if (isBankReconciliation) {
        response = await processBankReconciliation(
          files[0],
          files[1]
        )
      }

      else if (modulePath === 'ledger-analysis') {
        response = await analyzeLedger(files[0])
      }

      else if (modulePath === 'expense-classification') {
        response = await classifyExpenses(files[0])
      }

      else if (modulePath === 'gst-exception') {
        response = await reconcileGSTExceptions(
          files[0],
          files[1]
        )
      }

      else if (modulePath === 'audit-risk') {
        response = await analyzeAuditRisk(files[0])
      }

      else if (isTaxComputation) {
        const income = Number(grossIncome)

        if (!Number.isFinite(income) || income < 0) {
          throw new Error('Enter a valid non-negative gross income.')
        }

        const deductions: Record<string, number> = {
          '80C': Number(deduction80C),
          '80D': Number(deduction80D),
          Other: Number(otherDeductions),
        }

        if (Object.values(deductions).some(
          value => !Number.isFinite(value) || value < 0
        )) {
          throw new Error('Enter valid non-negative deduction amounts.')
        }

        let limits: Record<string, number> = {}

        if (allowedLimits.trim()) {
          limits = JSON.parse(allowedLimits)

          if (
            typeof limits !== 'object' ||
            limits === null ||
            Array.isArray(limits)
          ) {
            throw new Error('Allowed limits must be a JSON object.')
          }
        }

        let slabs: TaxComputationPayload['slabs']

        if (taxSlabs.trim()) {
          slabs = JSON.parse(taxSlabs)

          if (!Array.isArray(slabs)) {
            throw new Error('Tax slabs must be a JSON array.')
          }
        }

        response = await computeTax({
          gross_income: income,
          deductions,
          allowed_limits: limits,
          ...(slabs ? { slabs } : {}),
        })
      }

      else if (isFinancialAnalysis) {
        const values: Record<string, number> = {}

        for (const field of financialFields) {
          const value = Number(financialValues[field])

          if (!Number.isFinite(value) || value < 0) {
            throw new Error(`Enter a valid non-negative value for ${field}.`)
          }

          values[field] = value
        }

        response = await analyzeFinancialRatios({ values })
      }

      else {
        throw new Error('This module is not connected to the backend yet.')
      }

      const data = response?.data

      setResult(
        data && typeof data === 'object' && !Array.isArray(data)
          ? data
          : { response: data }
      )

      setStatus('done')
      setMessage(
        `${title} completed successfully. The backend returned the processing results.`
      )

    } catch (error: unknown) {
      setResult(null)
      setStatus('error')
      setMessage(getErrorMessage(error))

    } finally {
      setBusy(false)
    }
  }

  // DOWNLOAD REPORT FOR BANK RECONCILIATION AND ALL SIX CA COPILOTS

  const download = async () => {
    if (!result) {
      setMessage('No processing results available to download.')
      return
    }

    setDownloading(true)
    setMessage('Generating your Excel report...')

    try {
      if (isBankReconciliation) {
        if (files.length !== 2) {
          throw new Error(
            'Both bank statement and ledger files are required.'
          )
        }

        const response = await downloadBankReconciliationReport(
          files[0],
          files[1]
        )

        const blob = new Blob([response.data], {
          type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        })

        const url = URL.createObjectURL(blob)
        const link = document.createElement('a')

        link.href = url
        link.download = 'bank-reconciliation-report.xlsx'

        document.body.appendChild(link)
        link.click()
        link.remove()

        setTimeout(() => URL.revokeObjectURL(url), 1000)

      } else if (isCopilot) {

        await downloadCopilotReport(
          modulePath,
          result as Record<string, any>
        )

      } else {
        throw new Error(
          'Report download is not available for this module yet.'
        )
      }

      setMessage('Excel report downloaded successfully.')

    } catch (error: unknown) {
      setMessage(getErrorMessage(error))

    } finally {
      setDownloading(false)
    }
  }

  const formatValue = (value: unknown): string => {
    if (value === null || value === undefined) return 'N/A'

    if (typeof value === 'object') {
      return JSON.stringify(value, null, 2)
    }

    return String(value)
  }

  return (
    <div className="space-y-6">

      {/* NAVIGATION */}

      <div className="flex flex-wrap items-center justify-between gap-3">

        <div className="flex flex-wrap items-center gap-2 text-xs font-medium text-slate-500">

          <Link to="/" className="hover:text-blue-700">
            Dashboard
          </Link>

          <span>/</span>

          <Link to={directoryPath} className="hover:text-blue-700">
            {isCopilot ? 'CA Co-Pilots' : 'Autonomous Agents'}
          </Link>

          <span>/</span>

          <span className="text-slate-800">{title}</span>

        </div>

        <div className="flex gap-2">

          <Link
            to={directoryPath}
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
          >
            ← All modules
          </Link>

          <Link
            to="/"
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
          >
            Dashboard
          </Link>

        </div>

      </div>

      {/* HEADER */}

      <div>

        <h2 className="text-2xl font-bold text-slate-900">
          {title}
        </h2>

        <p className="mt-1 text-sm text-slate-500">
          {description}
        </p>

      </div>

      {/* CONNECTION STATUS */}

      <div className={`rounded-xl border px-4 py-3 text-xs leading-5 ${
        isBankReconciliation || isCopilot
          ? 'border-emerald-200 bg-emerald-50 text-emerald-800'
          : 'border-amber-200 bg-amber-50 text-amber-800'
      }`}>

        {isBankReconciliation || isCopilot ? (
          <>
            <strong>Backend connected:</strong> This module uses the authenticated CA_SPHERE FastAPI backend.
          </>
        ) : (
          <>
            <strong>Integration pending:</strong> This module's frontend connection is not completed yet.
          </>
        )}

      </div>

      <ProcessingSteps active={step} />

      <div className="grid gap-6 xl:grid-cols-[minmax(0,1.5fr)_minmax(280px,.8fr)]">

        <div className="space-y-6">

          {/* CLIENT SELECTOR FOR OTHER AUTONOMOUS MODULES */}

          {!isBankReconciliation && !isCopilot && (
            <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">

              <div className="mb-4 flex items-center gap-2">

                <span className="rounded-lg bg-blue-50 p-2 text-blue-700">
                  <ShieldCheck size={18} />
                </span>

                <div>
                  <h3 className="font-bold text-slate-900">
                    Select client
                  </h3>
                  <p className="text-xs text-slate-500">
                    Choose the client associated with this task
                  </p>
                </div>

              </div>

              <select
                value={clientId}
                onChange={e => setClientId(e.target.value)}
                className="w-full rounded-xl border border-slate-300 bg-white px-3 py-3 text-sm"
              >

                {clients.map(c => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}

              </select>

            </section>
          )}

          {/* TAX COMPUTATION FORM */}

          {isTaxComputation && (
            <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">

              <h3 className="font-bold text-slate-900">
                Income and deduction details
              </h3>

              <p className="mt-1 text-xs text-slate-500">
                Enter income and claimed deductions. Configure verified limits and tax slabs where applicable.
              </p>

              <div className="mt-5 grid gap-4 sm:grid-cols-2">

                <label className="text-sm font-medium text-slate-700">
                  Gross annual income (₹)

                  <input
                    type="number"
                    min="0"
                    value={grossIncome}
                    onChange={e => setGrossIncome(e.target.value)}
                    className="mt-2 w-full rounded-xl border border-slate-300 px-3 py-3"
                  />

                </label>

                <label className="text-sm font-medium text-slate-700">
                  Section 80C claimed (₹)

                  <input
                    type="number"
                    min="0"
                    value={deduction80C}
                    onChange={e => setDeduction80C(e.target.value)}
                    className="mt-2 w-full rounded-xl border border-slate-300 px-3 py-3"
                  />

                </label>

                <label className="text-sm font-medium text-slate-700">
                  Section 80D claimed (₹)

                  <input
                    type="number"
                    min="0"
                    value={deduction80D}
                    onChange={e => setDeduction80D(e.target.value)}
                    className="mt-2 w-full rounded-xl border border-slate-300 px-3 py-3"
                  />

                </label>

                <label className="text-sm font-medium text-slate-700">
                  Other deductions (₹)

                  <input
                    type="number"
                    min="0"
                    value={otherDeductions}
                    onChange={e => setOtherDeductions(e.target.value)}
                    className="mt-2 w-full rounded-xl border border-slate-300 px-3 py-3"
                  />

                </label>

              </div>

              <div className="mt-5 space-y-4">

                <label className="block text-sm font-medium text-slate-700">
                  Allowed deduction limits (optional JSON)

                  <textarea
                    value={allowedLimits}
                    onChange={e => setAllowedLimits(e.target.value)}
                    placeholder={'{"80C": 150000, "80D": 25000}'}
                    rows={3}
                    className="mt-2 w-full rounded-xl border border-slate-300 p-3 font-mono text-xs"
                  />

                </label>

                <label className="block text-sm font-medium text-slate-700">
                  Tax slabs (optional JSON)

                  <textarea
                    value={taxSlabs}
                    onChange={e => setTaxSlabs(e.target.value)}
                    placeholder={'[{"upto": 500000, "rate": 0.05}, {"upto": null, "rate": 0.30}]'}
                    rows={3}
                    className="mt-2 w-full rounded-xl border border-slate-300 p-3 font-mono text-xs"
                  />

                </label>

                <div className="rounded-xl bg-amber-50 p-3 text-xs leading-5 text-amber-800">
                  Tax slabs and deduction limits must be verified for the relevant assessment year and regime. Without tax slabs, the backend calculates taxable income but does not estimate tax payable.
                </div>

              </div>

            </section>
          )}

          {/* FINANCIAL ANALYSIS FORM */}

          {isFinancialAnalysis && (
            <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">

              <h3 className="font-bold text-slate-900">
                Financial statement figures
              </h3>

              <p className="mt-1 text-xs text-slate-500">
                Enter the figures required to calculate financial ratios.
              </p>

              <div className="mt-5 grid gap-4 sm:grid-cols-2">

                {financialFields.map(field => (
                  <label
                    key={field}
                    className="text-sm font-medium capitalize text-slate-700"
                  >

                    {field.replace(/_/g, ' ')} (₹)

                    <input
                      type="number"
                      min="0"
                      value={financialValues[field]}
                      onChange={e =>
                        updateFinancialValue(field, e.target.value)
                      }
                      className="mt-2 w-full rounded-xl border border-slate-300 px-3 py-3"
                    />

                  </label>
                ))}

              </div>

            </section>
          )}

          {/* FILE UPLOAD */}

          {(isBankReconciliation || isFileBasedCopilot) && (
            <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">

              <div className="mb-4">

                <h3 className="font-bold text-slate-900">
                  Upload documents
                </h3>

                <p className="mt-1 text-xs text-slate-500">

                  {modulePath === 'gst-exception'
                    ? 'Upload purchase register first and GSTR-2B second.'
                    : isBankReconciliation
                      ? 'Upload bank statement first and ledger second.'
                      : 'Upload one CSV or Excel document.'}

                </p>

              </div>

              <FileUpload
                files={files}
                onChange={setFiles}
              />

            </section>
          )}

          {/* PROCESSING BUTTON */}

          <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">

            <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">

              <div>

                <h3 className="font-bold text-slate-900">
                  Validate & start processing
                </h3>

                <p className="mt-1 text-xs text-slate-500">
                  Maximum file size: 20 MB per file
                </p>

              </div>

              <button
                disabled={busy || downloading}
                onClick={start}
                className="inline-flex items-center justify-center gap-2 rounded-xl bg-blue-600 px-5 py-3 text-sm font-semibold text-white shadow-sm hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
              >

                <Play size={16} />

                {busy ? 'Processing...' : 'Start Processing'}

              </button>

            </div>

            {message && (
              <div className={`mt-4 flex items-start gap-2 rounded-xl p-3 text-sm ${
                status === 'error'
                  ? 'bg-rose-50 text-rose-700'
                  : status === 'done'
                    ? 'bg-emerald-50 text-emerald-700'
                    : 'bg-blue-50 text-blue-700'
              }`}>

                {status === 'done'
                  ? <CheckCircle2 size={18} />
                  : <AlertCircle size={18} />
                }

                <span>{message}</span>

              </div>
            )}

          </section>

        </div>

        {/* RIGHT PANEL */}

        <div className="space-y-6">

          <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">

            <h3 className="font-bold text-slate-900">
              Processing status
            </h3>

            <div className="mt-5 flex items-center gap-3">

              <span className={`h-3 w-3 rounded-full ${
                status === 'done'
                  ? 'bg-emerald-500'
                  : status === 'error'
                    ? 'bg-rose-500'
                    : status === 'processing'
                      ? 'animate-pulse bg-blue-500'
                      : 'bg-slate-300'
              }`} />

              <span className="text-sm font-medium text-slate-700">

                {status === 'idle'
                  ? 'Waiting for input'
                  : status === 'validating'
                    ? 'Validating inputs'
                    : status === 'processing'
                      ? 'Processing'
                      : status === 'done'
                        ? 'Completed'
                        : 'Needs attention'}

              </span>

            </div>

            <div className="mt-4 h-2 overflow-hidden rounded-full bg-slate-100">

              <div className={`h-full rounded-full transition-all ${
                status === 'done'
                  ? 'w-full bg-emerald-500'
                  : status === 'processing'
                    ? 'w-2/3 bg-blue-500'
                    : status === 'validating'
                      ? 'w-1/3 bg-blue-500'
                      : 'w-0'
              }`} />

            </div>

            <p className="mt-3 text-xs text-slate-500">
              Status is updated based on the backend API response.
            </p>

          </section>

          <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">

            <h3 className="font-bold text-slate-900">
              Exceptions
            </h3>

            <div className="mt-4 rounded-xl bg-amber-50 p-3 text-sm text-amber-800">
              Exceptions returned by the backend will be included in the processing results.
            </div>

          </section>

        </div>

      </div>

      {/* RESULTS */}

      {result && (
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">

          <div className="mb-4 flex items-center justify-between gap-3">

            <div>

              <h3 className="font-bold text-slate-900">
                Results
              </h3>

              <p className="mt-1 text-xs text-slate-500">
                Actual response returned by the CA_SPHERE backend
              </p>

            </div>

            {/* DOWNLOAD REPORT FOR BANK RECONCILIATION AND ALL SIX COPILOTS */}

            {(isBankReconciliation || isCopilot) && (
              <button
                onClick={download}
                disabled={downloading || busy || status !== 'done'}
                className="inline-flex items-center gap-2 rounded-lg border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
              >

                <Download size={16} />

                {downloading
                  ? 'Generating...'
                  : 'Download Excel report'}

              </button>
            )}

          </div>

          <ResultTable
            title="Processing response"
            rows={Object.entries(result).map(([key, value]) => ({
              label: key.replace(/_/g, ' '),
              value: formatValue(value),
            }))}
          />

        </section>
      )}

    </div>
  )
}