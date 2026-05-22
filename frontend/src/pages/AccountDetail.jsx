import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import client from '../api/client'

export default function AccountDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [account, setAccount] = useState(null)
  const [transactions, setTransactions] = useState([])
  const [form, setForm] = useState({ transaction_type: 'credit', amount: '', description: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const fetchData = async () => {
    const [accRes, txnRes] = await Promise.all([
      client.get(`/accounts/${id}/`),
      client.get(`/transactions/?account_id=${id}`),
    ])
    setAccount(accRes.data)
    setTransactions(txnRes.data)
  }

  useEffect(() => { fetchData() }, [id])

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await client.post('/transactions/', {
        ...form,
        account_id: id,
        amount: parseFloat(form.amount),
      })
      setForm({ transaction_type: 'credit', amount: '', description: '' })
      fetchData()
    } catch (err) {
      setError(err.response?.data?.error || 'Transaction failed.')
    } finally {
      setLoading(false)
    }
  }

  if (!account) return <div className="container"><p>Loading…</p></div>

  return (
    <div className="container">
      <button className="back-btn" onClick={() => navigate('/dashboard')}>← Back to Accounts</button>

      <div className="card account-summary-card">
        <div>
          <h2>{account.name}</h2>
          <span className="account-type-badge">{account.account_type}</span>
        </div>
        <div className="balance-display">
          <span className="balance-label">Balance</span>
          <span className="balance-amount">{account.currency} {parseFloat(account.balance).toFixed(2)}</span>
        </div>
      </div>

      <div className="card">
        <h3>New Transaction</h3>
        {error && <p className="error">{error}</p>}
        <form onSubmit={handleSubmit} className="txn-form">
          <select name="transaction_type" value={form.transaction_type} onChange={handleChange}>
            <option value="credit">Credit (Deposit)</option>
            <option value="debit">Debit (Withdrawal)</option>
          </select>
          <input
            name="amount"
            type="number"
            step="0.01"
            min="0.01"
            placeholder="Amount"
            value={form.amount}
            onChange={handleChange}
            required
          />
          <input
            name="description"
            placeholder="Description (optional)"
            value={form.description}
            onChange={handleChange}
          />
          <button type="submit" disabled={loading}>
            {loading ? 'Processing…' : 'Submit Transaction'}
          </button>
        </form>
      </div>

      <div className="card">
        <h3>Transaction History</h3>
        {transactions.length === 0 ? (
          <p className="empty-state">No transactions yet.</p>
        ) : (
          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Type</th>
                  <th>Amount</th>
                  <th>Description</th>
                  <th>Balance After</th>
                </tr>
              </thead>
              <tbody>
                {transactions.map((t) => (
                  <tr key={t.id}>
                    <td>{new Date(t.created_at).toLocaleDateString()}</td>
                    <td>
                      <span className={`txn-badge ${t.transaction_type}`}>
                        {t.transaction_type}
                      </span>
                    </td>
                    <td className={t.transaction_type === 'credit' ? 'amount-credit' : 'amount-debit'}>
                      {t.transaction_type === 'credit' ? '+' : '-'}{parseFloat(t.amount).toFixed(2)}
                    </td>
                    <td>{t.description || '—'}</td>
                    <td>{parseFloat(t.balance_after).toFixed(2)}</td>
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
