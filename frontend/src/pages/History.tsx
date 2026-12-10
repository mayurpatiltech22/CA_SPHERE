import { useEffect, useState } from 'react'
import PageHeader from '../components/PageHeader'
import ActivityTable, { type ActivityItem } from '../components/ActivityTable'
import { api } from '../services/api'

export default function History() {
  const [activities, setActivities] = useState<ActivityItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        const { data } = await api.get('/api/dashboard/stats')

        setActivities(
          Array.isArray(data.recent_activity)
            ? data.recent_activity
            : []
        )
      } catch (err) {
        console.error('History loading failed:', err)
        setError('Unable to load processing history.')
      } finally {
        setLoading(false)
      }
    }

    fetchHistory()
  }, [])

  return (
    <div className="space-y-6">
      <PageHeader
        title="Processing history"
        description="Review recent jobs and their processing status."
      />

      {loading && (
        <p className="text-sm text-slate-500">
          Loading processing history...
        </p>
      )}

      {error && (
        <p className="rounded-xl bg-red-50 p-4 text-sm text-red-600">
          {error}
        </p>
      )}

      {!loading && !error && (
        <ActivityTable activities={activities} />
      )}
    </div>
  )
}