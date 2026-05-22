import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import client from '../api/client'

export default function Dashboard() {
  const [accounts, setAccounts] = useState([])
  const [showForm, setShowForm] = useState(false)
  const [form, setForm] = useState({ name: '', account_type: 'savings', currency: 'USD' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  const fetchAccounts = async () => {
    const { data } = await client.get('/accounts/')
    setAccounts(data)
  }

  useEffect(() => { fetchAccounts() }, [])

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const handleCreate = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await client.post('/accounts/', form)
      setShowForm(false)
      setForm({ name: '', account_type: 'savings', currency: 'USD' })
      fetchAccounts()
    } catch (err) {
      const data = err.response?.data
      setError(data && typeof data === 'object' ? Object.values(data).flat().join(' ') : 'Failed to create account.')
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = () => {
    localStorage.clear()
    navigate('/login')
  }

  const typeColors = { savings: '#4f86f7', checking: '#43b89c', credit: '#e05c5c' }

  return (
    <div className="container">
      <div className="page-header">
        <h1>My Accounts</h1>
        <div className="header-actions">
          <button onClick={() => setShowForm(!showForm)}>+ New Account</button>
          <button className="btn-outline" onClick={handleLogout}>Logout</button>
        </div>
      </div>

      {showForm && (
        <div className="card form-card">
          <h3>Create Account</h3>
          {error && <p className="error">{error}</p>}
          <form onSubmit={handleCreate}>
            <label>Account Name</label>
            <input name="name" placeholder="e.g. My Savings" value={form.name} onChange={handleChange} required />
            <label>Account Type</label>
            <select name="account_type" value={form.account_type} onChange={handleChange}>
              <option value="savings">Savings</option>
              <option value="checking">Checking</option>
              <option value="credit">Credit</option>
            </select>
            <label>Currency</label>
            <input name="currency" placeholder="USD" maxLength={3} value={form.currency} onChange={handleChange} required />
            <div className="form-actions">
              <button type="submit" disabled={loading}>{loading ? 'Creating…' : 'Create'}</button>
              <button type="button" className="btn-outline" onClick={() => setShowForm(false)}>Cancel</button>
            </div>
          </form>
        </div>
      )}

      {accounts.length === 0 ? (
        <div className="empty-state">
          <p>No accounts yet. Create your first account to get started.</p>
        </div>
      ) : (
        <div className="accounts-grid">
          {accounts.map((acc) => (
            <div
              key={acc.id}
              className="account-card"
              style={{ borderTop: `4px solid ${typeColors[acc.account_type] || '#888'}` }}
              onClick={() => navigate(`/accounts/${acc.id}`)}
            >
              <span className="account-type-badge">{acc.account_type}</span>
              <div className="account-name">{acc.name}</div>
              <div className="account-balance">
                {acc.currency} {parseFloat(acc.balance).toFixed(2)}
              </div>
              <div className="account-hint">Click to view transactions →</div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
