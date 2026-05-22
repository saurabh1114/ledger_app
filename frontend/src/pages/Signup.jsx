import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import client from '../api/client'

export default function Signup() {
  const [form, setForm] = useState({
    first_name: '', last_name: '', email: '', phone_number: '', dob: '', password: '',
  })
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await client.post('/auth/signup', form)
      setSuccess('Account created! Redirecting to login…')
      setTimeout(() => navigate('/login'), 1500)
    } catch (err) {
      const data = err.response?.data
      if (data && typeof data === 'object') {
        setError(Object.values(data).flat().join(' '))
      } else {
        setError('Signup failed.')
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-container">
      <div className="card">
        <h2>Create Account</h2>
        <p className="subtitle">Join Ledger App</p>
        {error && <p className="error">{error}</p>}
        {success && <p className="success">{success}</p>}
        <form onSubmit={handleSubmit}>
          <div className="form-row">
            <div>
              <label>First Name</label>
              <input name="first_name" placeholder="First name" value={form.first_name} onChange={handleChange} required />
            </div>
            <div>
              <label>Last Name</label>
              <input name="last_name" placeholder="Last name" value={form.last_name} onChange={handleChange} required />
            </div>
          </div>
          <label>Email</label>
          <input name="email" type="email" placeholder="you@example.com" value={form.email} onChange={handleChange} required />
          <label>Phone Number</label>
          <input name="phone_number" placeholder="10-digit number" maxLength={10} value={form.phone_number} onChange={handleChange} required />
          <label>Date of Birth</label>
          <input name="dob" type="date" value={form.dob} onChange={handleChange} required />
          <label>Password</label>
          <input name="password" type="password" placeholder="Min 8 characters" value={form.password} onChange={handleChange} required />
          <button type="submit" disabled={loading}>
            {loading ? 'Creating account…' : 'Sign Up'}
          </button>
        </form>
        <p className="auth-link">
          Already have an account? <Link to="/login">Login</Link>
        </p>
      </div>
    </div>
  )
}
