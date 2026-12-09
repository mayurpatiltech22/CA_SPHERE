export type JobStatus = 'Completed' | 'Processing' | 'Review Required' | 'Failed' | 'Pending'

export interface Activity {
  id: string
  client: string
  task: string
  date: string
  status: JobStatus
}

export interface Client {
  id: string
  name: string
  email: string
  category: string
  status: 'Active' | 'Inactive'
}

export interface WorkspaceResult {
  label: string
  value: string
}