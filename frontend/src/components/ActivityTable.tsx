import { ArrowUpRight } from 'lucide-react'

export interface ActivityItem {
  id: string
  client?: string
  task?: string
  date?: string | null
  status?: string
}

interface ActivityTableProps {
  activities: ActivityItem[]
}

export default function ActivityTable({
  activities = [],
}: ActivityTableProps) {
  const formatDate = (value?: string | null) => {
    if (!value) return '—'

    const date = new Date(value)

    if (Number.isNaN(date.getTime())) return '—'

    return date.toLocaleString('en-IN', {
      day: '2-digit',
      month: 'short',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    })
  }

  const getStatusStyle = (status?: string) => {
    switch (status?.toLowerCase()) {
      case 'completed':
        return 'bg-emerald-50 text-emerald-700'

      case 'processing':
        return 'bg-blue-50 text-blue-700'

      case 'pending':
        return 'bg-amber-50 text-amber-700'

      case 'failed':
        return 'bg-red-50 text-red-700'

      default:
        return 'bg-slate-100 text-slate-600'
    }
  }

  return (
    <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">

      <div className="flex items-center justify-between border-b border-slate-100 px-5 py-4">
        <div>
          <h3 className="font-bold text-slate-900">
            Recent processing activity
          </h3>

          <p className="mt-1 text-xs text-slate-500">
            Latest jobs across your workspace
          </p>
        </div>

        <span className="rounded-lg p-2 text-slate-400">
          <ArrowUpRight size={18} />
        </span>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full min-w-[650px] text-left text-sm">

          <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
            <tr>
              <th className="px-5 py-3 font-semibold">Job ID</th>
              <th className="px-5 py-3 font-semibold">Client</th>
              <th className="px-5 py-3 font-semibold">Processing task</th>
              <th className="px-5 py-3 font-semibold">Date</th>
              <th className="px-5 py-3 font-semibold">Status</th>
            </tr>
          </thead>

          <tbody className="divide-y divide-slate-100">

            {activities.length > 0 ? (
              activities.map((activity) => (
                <tr
                  key={activity.id}
                  className="hover:bg-slate-50/70"
                >
                  <td className="px-5 py-4 font-semibold text-blue-700">
                    {activity.id?.slice(0, 8) || '—'}
                  </td>

                  <td className="px-5 py-4 font-medium text-slate-800">
                    {activity.client || 'Unassigned'}
                  </td>

                  <td className="px-5 py-4 text-slate-600">
                    {activity.task || 'Processing Task'}
                  </td>

                  <td className="px-5 py-4 text-slate-500">
                    {formatDate(activity.date)}
                  </td>

                  <td className="px-5 py-4">
                    <span
                      className={`inline-flex rounded-full px-3 py-1 text-xs font-semibold capitalize ${getStatusStyle(activity.status)}`}
                    >
                      {activity.status || 'Unknown'}
                    </span>
                  </td>
                </tr>
              ))
            ) : (
              <tr>
                <td
                  colSpan={5}
                  className="px-5 py-10 text-center text-sm text-slate-400"
                >
                  No processing activity found.
                </td>
              </tr>
            )}

          </tbody>
        </table>
      </div>
    </div>
  )
}