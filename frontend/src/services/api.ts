import axios from 'axios'
import { supabase } from './supabase'

const baseURL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export const api = axios.create({
  baseURL,
  timeout: 120000,
})

// Attach the authenticated Supabase access token to every request.
api.interceptors.request.use(async (config) => {
  if (!supabase) {
    throw new Error('Supabase is not configured. Please check frontend environment variables.')
  }

  const {
    data: { session },
    error,
  } = await supabase.auth.getSession()

  if (error) {
    throw error
  }

  if (!session?.access_token) {
    throw new Error('You are not logged in. Please sign in again.')
  }

  config.headers.Authorization = `Bearer ${session.access_token}`

  return config
})

// Bank Reconciliation: submit bank statement and ledger.
export async function processBankReconciliation(
  bankStatement: File,
  ledger: File
) {
  const form = new FormData()

  form.append('bank_statement', bankStatement)
  form.append('ledger', ledger)

  return api.post(
    '/api/autonomous/bank-reconciliation/process',
    form
  )
}

// Bank Reconciliation: generate and download Excel report.
export async function downloadBankReconciliationReport(
  bankStatement: File,
  ledger: File
) {
  const form = new FormData()

  form.append('bank_statement', bankStatement)
  form.append('ledger', ledger)

  return api.post(
    '/api/autonomous/bank-reconciliation/download-report',
    form,
    {
      responseType: 'blob',
    }
  )
}

// ==========================================
// CA CO-PILOT API INTEGRATIONS
// ==========================================

// 1. LEDGER ANALYSIS
export async function analyzeLedger(file: File) {
  const form = new FormData()
  form.append('file', file)

  return api.post(
    '/api/copilot/ledger-analysis/analyze',
    form
  )
}


// 2. EXPENSE CLASSIFICATION
export async function classifyExpenses(file: File) {
  const form = new FormData()
  form.append('file', file)

  return api.post(
    '/api/copilot/expense-classification/classify',
    form
  )
}


// 3. GST EXCEPTION DETECTION
export async function reconcileGSTExceptions(
  purchaseFile: File,
  gstr2bFile: File
) {
  const form = new FormData()

  form.append('purchase_file', purchaseFile)
  form.append('gstr2b_file', gstr2bFile)

  return api.post(
    '/api/copilot/gst-exception/reconcile',
    form
  )
}


// 4. TAX COMPUTATION
export interface TaxComputationPayload {
  gross_income: number
  deductions: Record<string, number>
  allowed_limits: Record<string, number>
  slabs?: Array<Record<string, number>>
}

export async function computeTax(
  payload: TaxComputationPayload
) {
  return api.post(
    '/api/copilot/tax-computation/compute',
    payload
  )
}


// 5. AUDIT RISK ANALYSIS
export async function analyzeAuditRisk(file: File) {
  const form = new FormData()
  form.append('file', file)

  return api.post(
    '/api/copilot/audit-risk/analyze',
    form
  )
}


// 6. FINANCIAL ANALYSIS
export interface FinancialAnalysisPayload {
  values: Record<string, number>
}

export async function analyzeFinancialRatios(
  payload: FinancialAnalysisPayload
) {
  return api.post(
    '/api/copilot/financial-analysis/ratios',
    payload
  )
}

export async function downloadReport(
  url: string,
  filename = 'ca-sphere-report'
) {
  const response = await api.get(url, {
    responseType: 'blob',
  })

  const objectUrl = URL.createObjectURL(response.data)

  const link = document.createElement('a')
  link.href = objectUrl
  link.download = filename
  link.click()

  URL.revokeObjectURL(objectUrl)
}

export const isApiConfigured = Boolean(
  import.meta.env.VITE_API_BASE_URL
)

export async function downloadCopilotReport(
  moduleName: string,
  result: Record<string, any>
) {
  const response = await api.post(
    `/api/copilot/reports/${moduleName}`,
    { result },
    { responseType: 'blob' }
  )

  const blob = new Blob(
    [response.data],
    {
      type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    }
  )

  const url = window.URL.createObjectURL(blob)
  const link = document.createElement('a')

  link.href = url
  link.download = `${moduleName}-report.xlsx`

  document.body.appendChild(link)
  link.click()

  link.remove()
  window.URL.revokeObjectURL(url)

  return response
}