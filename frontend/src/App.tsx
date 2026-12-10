import { useEffect, useState } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import type { Session } from '@supabase/supabase-js'

import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import ModuleDirectory from './pages/ModuleDirectory'
import AgentPage from './pages/AgentPage'
import Clients from './pages/Clients'
import History from './pages/History'
import Reports from './pages/Reports'
import Login from './pages/Login'

import { autonomousAgents, copilots } from './data/mockData'
import { supabase } from './services/supabase'

export default function App() {
  const [session, setSession] = useState<Session | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!supabase) {
      setLoading(false)
      return
    }

    let mounted = true

    const {
      data: { subscription },
    } = supabase.auth.onAuthStateChange((_event, currentSession) => {
      if (mounted) {
        setSession(currentSession)
        setLoading(false)
      }
    })

    supabase.auth.getSession().then(({ data, error }) => {
      if (!mounted) return

      if (error) {
        setSession(null)
      } else {
        setSession(data.session)
      }

      setLoading(false)
    })

    return () => {
      mounted = false
      subscription.unsubscribe()
    }
  }, [])

  if (loading) {
    return (
      <div className="grid min-h-screen place-items-center bg-[#f5f7fb]">
        <div className="text-center">
          <div className="mx-auto h-10 w-10 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
          <p className="mt-4 text-sm text-slate-500">Loading CA SPHERE...</p>
        </div>
      </div>
    )
  }

  if (!supabase) {
    return (
      <div className="grid min-h-screen place-items-center bg-[#f5f7fb] p-5">
        <div className="max-w-md rounded-xl bg-white p-6 shadow">
          <h2 className="text-xl font-bold text-rose-700">Configuration error</h2>
          <p className="mt-3 text-sm text-slate-600">
            Supabase is not configured. Check the frontend .env.local file and restart the Vite development server.
          </p>
        </div>
      </div>
    )
  }

  return (
    <Routes>
      <Route
        path="/login"
        element={session ? <Navigate to="/" replace /> : <Login />}
      />

      <Route
        element={session ? <Layout /> : <Navigate to="/login" replace />}
      >
        <Route path="/" element={<Dashboard />} />

        <Route
          path="/autonomous-agents"
          element={
            <ModuleDirectory
              title="Autonomous Agents"
              description="Run end-to-end accounting and compliance workflows."
              modules={autonomousAgents}
              basePath="/autonomous-agents"
            />
          }
        />

        <Route path="/autonomous-agents/:slug" element={<AgentPage type="autonomous" />} />

        <Route
          path="/copilots"
          element={
            <ModuleDirectory
              title="CA Co-Pilots"
              description="AI-assisted tools to analyse financial data and support CA workflows."
              modules={copilots}
              basePath="/copilots"
            />
          }
        />

        <Route path="/copilots/:slug" element={<AgentPage type="copilot" />} />
        <Route path="/clients" element={<Clients />} />
        <Route path="/history" element={<History />} />
        <Route path="/reports" element={<Reports />} />
      </Route>

      <Route
        path="*"
        element={<Navigate to={session ? '/' : '/login'} replace />}
      />
    </Routes>
  )
}