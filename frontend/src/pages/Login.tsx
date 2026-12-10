import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { LockKeyhole, Mail, UserRound } from 'lucide-react'
import { supabase } from '../services/supabase'

export default function Login() {
  const [isRegister, setIsRegister] = useState(false)
  const [fullName, setFullName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [message, setMessage] = useState('')
  const [success, setSuccess] = useState(false)
  const [busy, setBusy] = useState(false)

  const navigate = useNavigate()

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    setMessage('')
    setSuccess(false)

    if (!supabase) {
      setMessage('Supabase is not configured. Check frontend/.env.local and restart Vite.')
      return
    }

    if (password.length < 6) {
      setMessage('Password must contain at least 6 characters.')
      return
    }

    if (isRegister && !fullName.trim()) {
      setMessage('Please enter your full name.')
      return
    }

    setBusy(true)

    try {
      if (isRegister) {
        const { data, error } = await supabase.auth.signUp({
          email: email.trim(),
          password,
          options: {
            data: { full_name: fullName.trim() },
            emailRedirectTo: window.location.origin,
          },
        })

        if (error) throw error

        if (data.session) {
          setSuccess(true)
          setMessage('Registration successful. You are now logged in.')
          navigate('/', { replace: true })
        } else {
          setSuccess(true)
          setMessage('Registration successful. Please check your email to verify your account before signing in.')
        }
      } else {
        const { error } = await supabase.auth.signInWithPassword({
          email: email.trim(),
          password,
        })

        if (error) throw error

        navigate('/', { replace: true })
      }
    } catch (error: unknown) {
      setMessage(error instanceof Error ? error.message : 'Authentication failed. Please try again.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="grid min-h-screen place-items-center bg-[#111c31] p-4">
      <div className="w-full max-w-md rounded-3xl bg-white p-8 shadow-2xl">

        <div className="mb-8 flex items-center gap-3">
          <div className="grid h-12 w-12 place-items-center rounded-xl bg-blue-600 font-black text-white">
            CA
          </div>
          <div>
            <h1 className="text-xl font-black text-slate-900">CA SPHERE</h1>
            <p className="text-xs tracking-widest text-slate-400">
              INTELLIGENCE PLATFORM
            </p>
          </div>
        </div>

        <h2 className="text-2xl font-bold text-slate-900">
          {isRegister ? 'Create your account' : 'Welcome back'}
        </h2>

        <p className="mt-2 text-sm text-slate-500">
          {isRegister
            ? 'Register to access your CA SPHERE workspace.'
            : 'Sign in to access your workspace.'}
        </p>

        <form onSubmit={submit} className="mt-7 space-y-4">

          {isRegister && (
            <label className="block text-sm font-semibold text-slate-700">
              Full name
              <div className="mt-2 flex items-center gap-2 rounded-xl border border-slate-300 px-3">
                <UserRound size={17} className="text-slate-400" />
                <input
                  required
                  value={fullName}
                  onChange={e => setFullName(e.target.value)}
                  className="w-full py-3 outline-none"
                  placeholder="Your full name"
                />
              </div>
            </label>
          )}

          <label className="block text-sm font-semibold text-slate-700">
            Email
            <div className="mt-2 flex items-center gap-2 rounded-xl border border-slate-300 px-3">
              <Mail size={17} className="text-slate-400" />
              <input
                required
                type="email"
                value={email}
                onChange={e => setEmail(e.target.value)}
                className="w-full py-3 outline-none"
                placeholder="you@company.com"
              />
            </div>
          </label>

          <label className="block text-sm font-semibold text-slate-700">
            Password
            <div className="mt-2 flex items-center gap-2 rounded-xl border border-slate-300 px-3">
              <LockKeyhole size={17} className="text-slate-400" />
              <input
                required
                type="password"
                minLength={6}
                value={password}
                onChange={e => setPassword(e.target.value)}
                className="w-full py-3 outline-none"
                placeholder="Enter password"
              />
            </div>
          </label>

          <button
            type="submit"
            disabled={busy}
            className="w-full rounded-xl bg-blue-600 py-3 font-semibold text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {busy
              ? 'Please wait...'
              : isRegister
                ? 'Create account'
                : 'Sign in'}
          </button>
        </form>

        {message && (
          <p className={`mt-4 rounded-lg p-3 text-sm ${
            success ? 'bg-emerald-50 text-emerald-700' : 'bg-rose-50 text-rose-700'
          }`}>
            {message}
          </p>
        )}

        <div className="mt-6 text-center text-sm text-slate-500">
          {isRegister ? 'Already have an account?' : "Don't have an account?"}
          <button
            type="button"
            onClick={() => {
              setIsRegister(!isRegister)
              setMessage('')
              setSuccess(false)
            }}
            className="ml-2 font-semibold text-blue-600 hover:text-blue-800"
          >
            {isRegister ? 'Sign in' : 'Register'}
          </button>
        </div>

        <p className="mt-6 text-center text-xs text-slate-400">
          Secure authentication powered by Supabase.
        </p>
      </div>
    </div>
  )
}