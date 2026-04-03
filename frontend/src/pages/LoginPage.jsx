import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import './Login.css'

export default function LoginPage() {
  const { login, hasRole } = useAuth()
  const navigate = useNavigate()

  const [form, setForm] = useState({ email: '', password: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const user = await login(form.email, form.password)
      navigate(user.role === 'viewer' ? '/records' : '/dashboard')
    } catch (err) {
      setError(err.response?.data?.detail || 'Invalid credentials. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const fillDemo = (email, password) => setForm({ email, password })

  return (
    <div className="login-page">
      <div className="login-bg" />

      <div className="login-card">
        <div className="login-logo">📊</div>
        <h1 className="login-title">FinanceHub</h1>
        <p className="login-subtitle">Sign in to your finance dashboard</p>

        {error && <div className="alert alert-error">{error}</div>}

        <form onSubmit={handleSubmit} className="login-form">
          <div className="form-group">
            <label className="form-label" htmlFor="email">Email Address</label>
            <input
              id="email"
              name="email"
              type="email"
              className="form-input"
              placeholder="you@example.com"
              value={form.email}
              onChange={handleChange}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="password">Password</label>
            <input
              id="password"
              name="password"
              type="password"
              className="form-input"
              placeholder="••••••••"
              value={form.password}
              onChange={handleChange}
              required
            />
          </div>

          <button type="submit" className="btn btn-primary login-submit" disabled={loading}>
            {loading ? 'Signing in...' : 'Sign In'}
          </button>
        </form>

        <div className="demo-accounts">
          <p className="demo-label">Demo Accounts</p>
          <div className="demo-btns">
            <button className="demo-btn demo-admin"   onClick={() => fillDemo('admin@finance.dev',   'admin123')}>Admin</button>
            <button className="demo-btn demo-analyst" onClick={() => fillDemo('analyst@finance.dev', 'analyst123')}>Analyst</button>
            <button className="demo-btn demo-viewer"  onClick={() => fillDemo('viewer@finance.dev',  'viewer123')}>Viewer</button>
          </div>
          <p className="demo-hint">Click a role to prefill, then Sign In</p>
        </div>
      </div>
    </div>
  )
}
