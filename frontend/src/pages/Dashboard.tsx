import { useEffect, useState } from 'react'
import {
  Activity,
  Bot,
  BriefcaseBusiness,
  CheckCircle2,
  Clock3,
  ShieldAlert,
  Sparkles,
  AlertCircle,
  RefreshCw,
} from 'lucide-react'

import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import PageHeader from '../components/PageHeader'
import StatCard from '../components/StatCard'
import ActivityTable, { type ActivityItem } from '../components/ActivityTable'
import { api } from '../services/api'

interface DashboardStats {
  clients: number
  jobs: number
  completed: number
  processing: number
  failed: number
  review: number
  agents: number
  copilots: number
  recent_activity: ActivityItem[]
}

const initialStats: DashboardStats = {
  clients: 0,
  jobs: 0,
  completed: 0,
  processing: 0,
  failed: 0,
  review: 0,
  agents: 6,
  copilots: 6,
  recent_activity: [],
}

export default function Dashboard() {
  const [stats, setStats] = useState<DashboardStats>(initialStats)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const fetchDashboardStats = async () => {
    try {
      setError('')

      const { data } = await api.get('/api/dashboard/stats')

      setStats({
        clients: Number(data.clients ?? 0),
        jobs: Number(data.jobs ?? 0),
        completed: Number(data.completed ?? 0),
        processing: Number(data.processing ?? 0),
        failed: Number(data.failed ?? 0),
        review: Number(data.review ?? 0),
        agents: Number(data.agents ?? 6),
        copilots: Number(data.copilots ?? 6),
        recent_activity: Array.isArray(data.recent_activity)
          ? data.recent_activity
          : [],
      })
    } catch (err) {
      console.error('Dashboard loading failed:', err)
      setError('Unable to load live dashboard data. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchDashboardStats()
  }, [])

  const getPercentage = (value: number) => {
    if (stats.jobs === 0) return 0

    return Math.round((value / stats.jobs) * 100)
  }

  const chartData = [
    { name: 'Completed', jobs: stats.completed },
    { name: 'Processing', jobs: stats.processing },
    { name: 'Failed', jobs: stats.failed },
    { name: 'Review', jobs: stats.review },
  ]

  return (
    <div className="space-y-7">
      <PageHeader
        title="Dashboard overview"
        description="Monitor your CA practice operations and AI-powered workflows."
        action={
          <div className="flex items-center gap-3">
            <button
              onClick={fetchDashboardStats}
              disabled={loading}
              className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-50 disabled:opacity-50"
            >
              <RefreshCw size={14} className={loading ? 'animate-spin' : ''} />
              Refresh
            </button>

            <span className="inline-flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 px-3 py-2 text-xs font-semibold text-emerald-700">
              <span className="h-2 w-2 rounded-full bg-emerald-500" />
              Live workspace data
            </span>
          </div>
        }
      />

      {error && (
        <div className="flex items-center justify-between rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          <div className="flex items-center gap-2">
            <AlertCircle size={18} />
            {error}
          </div>

          <button
            onClick={fetchDashboardStats}
            className="font-semibold underline"
          >
            Retry
          </button>
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          title="Total clients"
          value={loading ? '...' : stats.clients}
          note="Registered client accounts"
          icon={BriefcaseBusiness}
          tone="blue"
        />

        <StatCard
          title="Processing jobs"
          value={loading ? '...' : stats.jobs}
          note="All-time submitted jobs"
          icon={Activity}
          tone="violet"
        />

        <StatCard
          title="Completed jobs"
          value={loading ? '...' : stats.completed}
          note="Successfully completed"
          icon={CheckCircle2}
          tone="green"
        />

        <StatCard
          title="Requires review"
          value={loading ? '...' : stats.review}
          note="Jobs containing unresolved exceptions"
          icon={ShieldAlert}
          tone="amber"
        />
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <div className="flex items-center justify-between rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div>
            <p className="text-sm text-slate-500">Autonomous agents</p>

            <p className="mt-1 text-2xl font-bold text-slate-900">
              {stats.agents}{' '}
              <span className="text-sm font-medium text-slate-400">
                modules
              </span>
            </p>

            <p className="mt-2 text-xs text-slate-500">
              Automated accounting workflows
            </p>
          </div>

          <span className="rounded-xl bg-blue-50 p-3 text-blue-700">
            <Bot size={24} />
          </span>
        </div>

        <div className="flex items-center justify-between rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div>
            <p className="text-sm text-slate-500">Available co-pilots</p>

            <p className="mt-1 text-2xl font-bold text-slate-900">
              {stats.copilots}{' '}
              <span className="text-sm font-medium text-slate-400">
                modules
              </span>
            </p>

            <p className="mt-2 text-xs text-slate-500">
              AI-assisted financial insights
            </p>
          </div>

          <span className="rounded-xl bg-violet-50 p-3 text-violet-700">
            <Sparkles size={24} />
          </span>
        </div>
      </div>

      <div className="grid gap-6 xl:grid-cols-[1.4fr_1fr]">
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-5">
            <h3 className="font-bold text-slate-900">
              Processing overview
            </h3>

            <p className="mt-1 text-xs text-slate-500">
              Actual job distribution from your backend
            </p>
          </div>

          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid
                  strokeDasharray="3 3"
                  vertical={false}
                  stroke="#e9edf4"
                />

                <XAxis
                  dataKey="name"
                  axisLine={false}
                  tickLine={false}
                  tick={{ fill: '#94a3b8', fontSize: 11 }}
                />

                <YAxis
                  allowDecimals={false}
                  axisLine={false}
                  tickLine={false}
                  tick={{ fill: '#94a3b8', fontSize: 12 }}
                />

                <Tooltip cursor={{ fill: '#f1f5f9' }} />

                <Bar
                  dataKey="jobs"
                  name="Jobs"
                  fill="#3977e8"
                  radius={[6, 6, 0, 0]}
                  maxBarSize={48}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <h3 className="font-bold text-slate-900">
            Workspace health
          </h3>

          <p className="mt-1 text-xs text-slate-500">
            Live job statistics
          </p>

          <div className="mt-7 space-y-5">
            {[
              {
                label: 'Completed',
                value: stats.completed,
                percentage: getPercentage(stats.completed),
                color: 'bg-emerald-500',
              },
              {
                label: 'Processing',
                value: stats.processing,
                percentage: getPercentage(stats.processing),
                color: 'bg-blue-500',
              },
              {
                label: 'Failed',
                value: stats.failed,
                percentage: getPercentage(stats.failed),
                color: 'bg-red-500',
              },
              {
                label: 'Review required',
                value: stats.review,
                percentage: getPercentage(stats.review),
                color: 'bg-amber-500',
              },
            ].map((item) => (
              <div key={item.label}>
                <div className="mb-2 flex justify-between text-sm">
                  <span className="text-slate-600">
                    {item.label}
                  </span>

                  <span className="font-semibold text-slate-800">
                    {item.value} ({item.percentage}%)
                  </span>
                </div>

                <div className="h-2 rounded-full bg-slate-100">
                  <div
                    className={`h-2 rounded-full ${item.color}`}
                    style={{
                      width: `${Math.min(item.percentage, 100)}%`,
                    }}
                  />
                </div>
              </div>
            ))}
          </div>

          <div className="mt-8 rounded-xl bg-blue-50 p-4">
            <div className="flex items-center gap-2 text-sm font-semibold text-blue-800">
              <Clock3 size={17} />
              Keep your queue moving
            </div>

            <p className="mt-1 text-xs leading-5 text-blue-700">
              Review flagged items and confirm results before sharing reports
              with clients.
            </p>
          </div>
        </section>
      </div>

      <ActivityTable activities={stats.recent_activity} />

      <p className="text-xs text-slate-400">
        Dashboard statistics are retrieved from your authenticated backend.
      </p>
    </div>
  )
}