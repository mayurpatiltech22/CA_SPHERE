import axios from 'axios'

const baseURL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export const api = axios.create({
  baseURL,
  timeout: 60000,
})

export async function uploadForProcessing(modulePath: string, clientId: string, files: File[]) {
  const form = new FormData()
  form.append('client_id', clientId)
  files.forEach(file => form.append('files', file))
  return api.post(`/api/${modulePath}/process`, form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export async function getDashboardStats() {
  return api.get('/api/dashboard/stats')
}

export async function downloadReport(url: string, filename = 'ca-sphere-report') {
  const response = await api.get(url, { responseType: 'blob' })
  const objectUrl = URL.createObjectURL(response.data)
  const link = document.createElement('a')
  link.href = objectUrl
  link.download = filename
  link.click()
  URL.revokeObjectURL(objectUrl)
}

export const isApiConfigured = Boolean(import.meta.env.VITE_API_BASE_URL)