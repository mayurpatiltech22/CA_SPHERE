import type { Activity, Client } from '../types'

export const activities: Activity[] = [
  { id: 'JOB-1048', client: 'ABC Private Limited', task: 'Bank Reconciliation', date: 'Today, 10:42 AM', status: 'Completed' },
  { id: 'JOB-1047', client: 'Northstar Traders', task: 'Ledger Analysis', date: 'Today, 10:18 AM', status: 'Review Required' },
  { id: 'JOB-1046', client: 'Aarav Enterprises', task: 'GST Return Preparation', date: 'Today, 09:56 AM', status: 'Processing' },
  { id: 'JOB-1045', client: 'Pioneer Industries', task: 'Invoice Processing', date: 'Yesterday, 04:32 PM', status: 'Completed' },
  { id: 'JOB-1044', client: 'Mehta & Sons', task: 'Expense Classification', date: 'Yesterday, 02:11 PM', status: 'Failed' },
]

export const clients: Client[] = [
  { id: 'CL-001', name: 'ABC Private Limited', email: 'accounts@abc.example', category: 'Private Limited', status: 'Active' },
  { id: 'CL-002', name: 'Northstar Traders', email: 'finance@northstar.example', category: 'Partnership', status: 'Active' },
  { id: 'CL-003', name: 'Aarav Enterprises', email: 'office@aarav.example', category: 'Proprietorship', status: 'Active' },
  { id: 'CL-004', name: 'Pioneer Industries', email: 'admin@pioneer.example', category: 'Private Limited', status: 'Inactive' },
]

export const autonomousAgents = [
  { slug: 'bank-reconciliation', name: 'Bank Reconciliation', description: 'Match bank statements with books and identify unmatched transactions.', icon: 'landmark', tag: 'Reconciliation' },
  { slug: 'financial-statements', name: 'Financial Statements', description: 'Prepare and review balance sheets, profit & loss and cash flow statements.', icon: 'chart', tag: 'Reporting' },
  { slug: 'gst-return', name: 'GST Return', description: 'Assist with GST calculations, return preparation and validation.', icon: 'receipt', tag: 'Taxation' },
  { slug: 'invoice-processing', name: 'Invoice Processing', description: 'Extract invoice information and validate key fields.', icon: 'file', tag: 'Document AI' },
  { slug: 'payroll', name: 'Payroll', description: 'Calculate salary components and prepare payslip information.', icon: 'wallet', tag: 'Payroll' },
  { slug: 'tds-reconciliation', name: 'TDS Reconciliation', description: 'Reconcile TDS records and flag mismatches for review.', icon: 'scale', tag: 'Compliance' },
]

export const copilots = [
  { slug: 'ledger-analysis', name: 'Ledger Analysis', description: 'Review ledger entries, summaries and unusual transactions.', icon: 'book', tag: 'Analysis' },
  { slug: 'expense-classification', name: 'Expense Classification', description: 'Classify expenses and highlight low-confidence entries.', icon: 'tags', tag: 'Classification' },
  { slug: 'gst-exception', name: 'GST Exception Detection', description: 'Identify differences in GST records and invoice data.', icon: 'shield', tag: 'GST' },
  { slug: 'tax-computation', name: 'Tax Computation', description: 'Organise income, deductions and estimated tax calculations.', icon: 'calculator', tag: 'Taxation' },
  { slug: 'audit-risk', name: 'Audit Risk', description: 'Flag transactions and patterns that may need audit attention.', icon: 'alert', tag: 'Audit' },
  { slug: 'financial-analysis', name: 'Financial Analysis', description: 'Explore financial ratios, trends and cash flow indicators.', icon: 'trending', tag: 'Finance' },
]