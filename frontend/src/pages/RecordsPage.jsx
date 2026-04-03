import { useEffect, useState, useCallback } from 'react'
import api from '../api/client'
import { useAuth } from '../context/AuthContext'

const FMT = (n) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(n)

const EMPTY_FORM = { amount: '', type: 'income', category: '', date: '', notes: '' }
const CATEGORIES = ['Salary','Freelance','Investment Returns','Bonus','Rental Income','Rent','Utilities','Groceries','Transport','Marketing','Software','Salaries Paid','Miscellaneous','Other']

export default function RecordsPage() {
  const { hasRole } = useAuth()
  const canWrite  = hasRole('analyst', 'admin')
  const canDelete = hasRole('admin')

  const [records, setRecords]   = useState([])
  const [total, setTotal]       = useState(0)
  const [loading, setLoading]   = useState(true)
  const [error, setError]       = useState('')
  const [success, setSuccess]   = useState('')

  // Filters
  const [filters, setFilters] = useState({ type: '', category: '', date_from: '', date_to: '', page: 1, limit: 15 })

  // Modal state
  const [modal, setModal]   = useState(null)   // null | 'create' | 'edit' | 'delete'
  const [selected, setSelected] = useState(null)
  const [form, setForm]     = useState(EMPTY_FORM)
  const [saving, setSaving] = useState(false)
  const [formError, setFormError] = useState('')

  const loadRecords = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const params = Object.fromEntries(
        Object.entries(filters).filter(([, v]) => v !== '' && v !== null)
      )
      const { data } = await api.get('/records', { params })
      setRecords(data.records)
      setTotal(data.total)
    } catch {
      setError('Failed to load records.')
    } finally {
      setLoading(false)
    }
  }, [filters])

  useEffect(() => { loadRecords() }, [loadRecords])

  const openCreate = () => { setForm(EMPTY_FORM); setFormError(''); setModal('create') }
  const openEdit   = (r) => { setSelected(r); setForm({ amount: r.amount, type: r.type, category: r.category, date: r.date, notes: r.notes || '' }); setFormError(''); setModal('edit') }
  const openDelete = (r) => { setSelected(r); setModal('delete') }
  const closeModal = () => { setModal(null); setSelected(null) }

  const handleSave = async (e) => {
    e.preventDefault()
    setSaving(true)
    setFormError('')
    try {
      if (modal === 'create') {
        await api.post('/records', form)
        setSuccess('Record created successfully.')
      } else {
        await api.put(`/records/${selected.id}`, form)
        setSuccess('Record updated successfully.')
      }
      closeModal()
      loadRecords()
      setTimeout(() => setSuccess(''), 3000)
    } catch (err) {
      setFormError(err.response?.data?.detail || 'Failed to save record.')
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async () => {
    setSaving(true)
    try {
      await api.delete(`/records/${selected.id}`)
      setSuccess('Record deleted.')
      closeModal()
      loadRecords()
      setTimeout(() => setSuccess(''), 3000)
    } catch (err) {
      setFormError(err.response?.data?.detail || 'Failed to delete.')
    } finally {
      setSaving(false)
    }
  }

  const totalPages = Math.ceil(total / filters.limit)

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Financial Records</h1>
          <p className="page-subtitle">{total} total records</p>
        </div>
        {canWrite && (
          <button id="btn-create-record" className="btn btn-primary" onClick={openCreate}>
            + New Record
          </button>
        )}
      </div>

      {success && <div className="alert alert-success">{success}</div>}
      {error   && <div className="alert alert-error">{error}</div>}

      {/* ── Filters ── */}
      <div className="card" style={{ marginBottom: 20, padding: '16px 20px' }}>
        <div className="filters-bar">
          <div className="form-group">
            <label className="form-label">Type</label>
            <select className="form-select" value={filters.type} onChange={(e) => setFilters({ ...filters, type: e.target.value, page: 1 })}>
              <option value="">All Types</option>
              <option value="income">Income</option>
              <option value="expense">Expense</option>
            </select>
          </div>
          <div className="form-group">
            <label className="form-label">Category</label>
            <select className="form-select" value={filters.category} onChange={(e) => setFilters({ ...filters, category: e.target.value, page: 1 })}>
              <option value="">All Categories</option>
              {CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}
            </select>
          </div>
          <div className="form-group">
            <label className="form-label">From Date</label>
            <input type="date" className="form-input" value={filters.date_from} onChange={(e) => setFilters({ ...filters, date_from: e.target.value, page: 1 })} />
          </div>
          <div className="form-group">
            <label className="form-label">To Date</label>
            <input type="date" className="form-input" value={filters.date_to} onChange={(e) => setFilters({ ...filters, date_to: e.target.value, page: 1 })} />
          </div>
          <button className="btn btn-secondary" onClick={() => setFilters({ type: '', category: '', date_from: '', date_to: '', page: 1, limit: 15 })}>
            Clear
          </button>
        </div>
      </div>

      {/* ── Table ── */}
      <div className="card">
        {loading ? (
          <div className="loading-wrapper"><div className="spinner"/></div>
        ) : records.length === 0 ? (
          <div className="empty-state">
            <div className="empty-state-icon">📭</div>
            <p className="empty-state-text">No records found</p>
            <p className="empty-state-sub">Try adjusting your filters {canWrite && 'or create a new record'}</p>
          </div>
        ) : (
          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>#</th>
                  <th>Date</th>
                  <th>Category</th>
                  <th>Type</th>
                  <th>Notes</th>
                  <th className="text-right">Amount</th>
                  {(canWrite || canDelete) && <th className="text-right">Actions</th>}
                </tr>
              </thead>
              <tbody>
                {records.map((r) => (
                  <tr key={r.id}>
                    <td style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>{r.id}</td>
                    <td>{r.date}</td>
                    <td>{r.category}</td>
                    <td><span className={`badge badge-${r.type}`}>{r.type}</span></td>
                    <td style={{ color: 'var(--text-secondary)', maxWidth: 200, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                      {r.notes || '—'}
                    </td>
                    <td className={`text-right amount-${r.type}`}>{FMT(r.amount)}</td>
                    {(canWrite || canDelete) && (
                      <td className="text-right">
                        <div className="flex gap-2" style={{ justifyContent: 'flex-end' }}>
                          {canWrite  && <button className="btn btn-secondary" style={{ padding: '5px 10px' }} onClick={() => openEdit(r)}>Edit</button>}
                          {canDelete && <button className="btn btn-danger"    style={{ padding: '5px 10px' }} onClick={() => openDelete(r)}>Delete</button>}
                        </div>
                      </td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* Pagination */}
        {totalPages > 1 && (
          <div className="pagination">
            <button className="btn btn-secondary" disabled={filters.page <= 1} onClick={() => setFilters({ ...filters, page: filters.page - 1 })}>← Prev</button>
            <span className="page-info">Page {filters.page} of {totalPages}</span>
            <button className="btn btn-secondary" disabled={filters.page >= totalPages} onClick={() => setFilters({ ...filters, page: filters.page + 1 })}>Next →</button>
          </div>
        )}
      </div>

      {/* ── Create / Edit Modal ── */}
      {(modal === 'create' || modal === 'edit') && (
        <div className="modal-overlay" onClick={closeModal}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h2 className="modal-title">{modal === 'create' ? '+ New Record' : 'Edit Record'}</h2>
            {formError && <div className="alert alert-error">{formError}</div>}
            <form onSubmit={handleSave}>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 14 }}>
                <div className="form-group" style={{ gridColumn: 'span 2' }}>
                  <label className="form-label">Amount *</label>
                  <input type="number" step="0.01" min="0.01" className="form-input" required
                    value={form.amount} onChange={(e) => setForm({ ...form, amount: e.target.value })} />
                </div>
                <div className="form-group">
                  <label className="form-label">Type *</label>
                  <select className="form-select" required value={form.type} onChange={(e) => setForm({ ...form, type: e.target.value })}>
                    <option value="income">Income</option>
                    <option value="expense">Expense</option>
                  </select>
                </div>
                <div className="form-group">
                  <label className="form-label">Date *</label>
                  <input type="date" className="form-input" required value={form.date} onChange={(e) => setForm({ ...form, date: e.target.value })} />
                </div>
                <div className="form-group" style={{ gridColumn: 'span 2' }}>
                  <label className="form-label">Category *</label>
                  <input type="text" className="form-input" list="categories" required
                    placeholder="e.g. Salary, Rent…"
                    value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} />
                  <datalist id="categories">{CATEGORIES.map(c => <option key={c} value={c} />)}</datalist>
                </div>
                <div className="form-group" style={{ gridColumn: 'span 2' }}>
                  <label className="form-label">Notes</label>
                  <textarea className="form-textarea" rows={2} value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} />
                </div>
              </div>
              <div className="modal-footer">
                <button type="button" className="btn btn-secondary" onClick={closeModal}>Cancel</button>
                <button type="submit" className="btn btn-primary" disabled={saving}>{saving ? 'Saving…' : 'Save Record'}</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ── Delete Confirm Modal ── */}
      {modal === 'delete' && (
        <div className="modal-overlay" onClick={closeModal}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h2 className="modal-title">Delete Record</h2>
            <p style={{ color: 'var(--text-secondary)', lineHeight: 1.7 }}>
              Are you sure you want to delete record <strong>#{selected?.id}</strong> ({selected?.category} — {FMT(selected?.amount)})?
              <br/>This record will be soft-deleted and will no longer appear in reports.
            </p>
            {formError && <div className="alert alert-error" style={{ marginTop: 16 }}>{formError}</div>}
            <div className="modal-footer">
              <button className="btn btn-secondary" onClick={closeModal}>Cancel</button>
              <button className="btn btn-danger" onClick={handleDelete} disabled={saving}>{saving ? 'Deleting…' : 'Yes, Delete'}</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
