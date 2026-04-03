import { useEffect, useState } from 'react'
import {
  LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, Legend, PieChart, Pie, Cell
} from 'recharts'
import api from '../api/client'

const FMT = (n) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(n)

const COLORS = ['#6c63ff','#00d084','#ff4d6d','#4dabf7','#ffa94d','#f783ac','#a9e34b','#66d9e8']

export default function DashboardPage() {
  const [summary, setSummary]   = useState(null)
  const [trends, setTrends]     = useState([])
  const [byCategory, setByCategory] = useState([])
  const [recent, setRecent]     = useState([])
  const [loading, setLoading]   = useState(true)
  const [error, setError]       = useState('')

  useEffect(() => {
    Promise.all([
      api.get('/dashboard/summary'),
      api.get('/dashboard/trends'),
      api.get('/dashboard/by-category'),
      api.get('/dashboard/recent?limit=8'),
    ])
      .then(([s, t, c, r]) => {
        setSummary(s.data)
        setTrends(t.data)
        setByCategory(c.data)
        setRecent(r.data)
      })
      .catch(() => setError('Failed to load dashboard data.'))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="loading-wrapper"><div className="spinner"/></div>
  if (error)   return <div className="alert alert-error" style={{margin:'32px'}}>{error}</div>

  // Aggregate category totals across types for pie chart
  const categoryMap = {}
  byCategory.forEach(({ category, total }) => {
    categoryMap[category] = (categoryMap[category] || 0) + parseFloat(total)
  })
  const pieData = Object.entries(categoryMap)
    .map(([name, value]) => ({ name, value }))
    .sort((a, b) => b.value - a.value)
    .slice(0, 8)

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Dashboard</h1>
          <p className="page-subtitle">Financial overview and analytics</p>
        </div>
      </div>

      {/* ── Summary Stat Cards ── */}
      <div className="stat-grid">
        <div className="stat-card stat-income">
          <div className="stat-icon">💰</div>
          <div className="stat-label">Total Income</div>
          <div className="stat-value">{FMT(summary.total_income)}</div>
        </div>
        <div className="stat-card stat-expense">
          <div className="stat-icon">💸</div>
          <div className="stat-label">Total Expenses</div>
          <div className="stat-value">{FMT(summary.total_expenses)}</div>
        </div>
        <div className="stat-card stat-net">
          <div className="stat-icon">📈</div>
          <div className="stat-label">Net Balance</div>
          <div className="stat-value">{FMT(summary.net_balance)}</div>
        </div>
        <div className="stat-card stat-count">
          <div className="stat-icon">📋</div>
          <div className="stat-label">Total Records</div>
          <div className="stat-value">{summary.total_records}</div>
        </div>
      </div>

      {/* ── Charts Row ── */}
      <div className="charts-row">
        {/* Monthly Trends */}
        <div className="card chart-card">
          <h2 className="chart-title">Monthly Trends</h2>
          <ResponsiveContainer width="100%" height={260}>
            <LineChart data={trends} margin={{ top: 5, right: 16, bottom: 5, left: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
              <XAxis dataKey="month" tick={{ fill: '#8891b4', fontSize: 11 }} />
              <YAxis tick={{ fill: '#8891b4', fontSize: 11 }} tickFormatter={(v) => `₹${(v/1000).toFixed(0)}k`} />
              <Tooltip
                contentStyle={{ background: '#1e2235', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 8 }}
                labelStyle={{ color: '#f0f2ff' }}
                formatter={(v) => [FMT(v)]}
              />
              <Legend wrapperStyle={{ fontSize: 12, color: '#8891b4' }} />
              <Line type="monotone" dataKey="income"   stroke="#00d084" strokeWidth={2} dot={{ fill: '#00d084', r: 3 }} name="Income" />
              <Line type="monotone" dataKey="expenses" stroke="#ff4d6d" strokeWidth={2} dot={{ fill: '#ff4d6d', r: 3 }} name="Expenses" />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Category Breakdown */}
        <div className="card chart-card">
          <h2 className="chart-title">By Category</h2>
          {pieData.length === 0 ? (
            <div className="empty-state"><p>No data</p></div>
          ) : (
            <ResponsiveContainer width="100%" height={260}>
              <PieChart>
                <Pie data={pieData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={90}
                  label={({ name, percent }) => `${name} ${(percent*100).toFixed(0)}%`}
                  labelLine={false}
                >
                  {pieData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                </Pie>
                <Tooltip contentStyle={{ background: '#1e2235', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 8 }}
                  formatter={(v) => [FMT(v)]} />
              </PieChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>

      {/* ── Income vs Expense Bar Chart ── */}
      <div className="card" style={{ marginTop: 20, marginBottom: 20 }}>
        <h2 className="chart-title">Income vs Expenses by Month</h2>
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={trends} margin={{ top: 5, right: 16, bottom: 5, left: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
            <XAxis dataKey="month" tick={{ fill: '#8891b4', fontSize: 11 }} />
            <YAxis tick={{ fill: '#8891b4', fontSize: 11 }} tickFormatter={(v) => `₹${(v/1000).toFixed(0)}k`} />
            <Tooltip
              contentStyle={{ background: '#1e2235', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 8 }}
              formatter={(v) => [FMT(v)]}
            />
            <Legend wrapperStyle={{ fontSize: 12, color: '#8891b4' }} />
            <Bar dataKey="income"   fill="#00d084" name="Income"   radius={[4,4,0,0]} />
            <Bar dataKey="expenses" fill="#ff4d6d" name="Expenses" radius={[4,4,0,0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* ── Recent Activity ── */}
      <div className="card">
        <h2 className="chart-title" style={{ marginBottom: 16 }}>Recent Activity</h2>
        {recent.length === 0 ? (
          <div className="empty-state">
            <div className="empty-state-icon">📭</div>
            <p className="empty-state-text">No recent records</p>
          </div>
        ) : (
          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Category</th>
                  <th>Type</th>
                  <th>Created By</th>
                  <th className="text-right">Amount</th>
                </tr>
              </thead>
              <tbody>
                {recent.map((r) => (
                  <tr key={r.id}>
                    <td>{r.date}</td>
                    <td>{r.category}</td>
                    <td>
                      <span className={`badge badge-${r.type}`}>{r.type}</span>
                    </td>
                    <td>{r.created_by_name || '—'}</td>
                    <td className={`text-right amount-${r.type}`}>{FMT(r.amount)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
