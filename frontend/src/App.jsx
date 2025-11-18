import React, { useEffect, useState } from 'react'
import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8001'

// Basic auth credentials (can be set via env or hardcoded for testing)
const USERNAME = import.meta.env.VITE_API_USER || 'admin'
const PASSWORD = import.meta.env.VITE_API_PASSWORD || 'changeme'

// Create axios instance with Basic auth
const api = axios.create({
  baseURL: API_BASE,
  auth: { username: USERNAME, password: PASSWORD }
})

export default function App() {
  const [physicians, setPhysicians] = useState([])
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [classifyResult, setClassifyResult] = useState(null)

  // Filter states
  const [state, setState] = useState('')
  const [specialty, setSpecialty] = useState('')
  const [physicianId, setPhysicianId] = useState('')
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')

  useEffect(() => {
    fetchPhysicians()
  }, [])

  async function fetchPhysicians() {
    try {
      setLoading(true)
      setError('')
      const params = {}
      if (state) {
        params.state = state
      }
      if (specialty) {
        params.specialty = specialty
      }
      const res = await api.get('/physicians', { params })
      setPhysicians(res.data)
    } catch (err) {
      setError(`Error fetching physicians: ${err.message}`)
    } finally {
      setLoading(false)
    }
  }

  async function fetchMessages() {
    try {
      setLoading(true)
      setError('')
      const params = {}
      if (physicianId) {
        params.physician_id = parseInt(physicianId)
      }
      if (startDate) {
        params.start_date = `${startDate}T00:00:00Z`
      }
      if (endDate) {
        params.end_date = `${endDate}T23:59:59Z`
      }
      const res = await api.get('/messages', { params })
      setMessages(res.data)
    } catch (err) {
      setError(`Error fetching messages: ${err.message}`)
    } finally {
      setLoading(false)
    }
  }

  async function classifyMessage(messageId) {
    try {
      setLoading(true)
      setError('')
      setClassifyResult(null)
      const res = await api.post(`/classify/${messageId}`)
      setClassifyResult({
        messageId,
        triggeredRules: res.data.triggered_rules || []
      })
      fetchMessages()
    } catch (err) {
      setError(`Error classifying message: ${err.message}`)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{ padding: 24, fontFamily: 'sans-serif', maxWidth: 1200, margin: '0 auto' }}>
      <h1>Healthcare Dashboard</h1>
      {error && <div style={{ padding: 12, backgroundColor: '#fee', color: '#c33', borderRadius: 4, marginBottom: 16 }}>{error}</div>}
      {loading && <div style={{ padding: 12, backgroundColor: '#eef', color: '#33c', borderRadius: 4, marginBottom: 16 }}>Loading...</div>}

      <section style={{ marginBottom: 32, border: '1px solid #ddd', padding: 16, borderRadius: 4 }}>
        <h2>Physicians</h2>
        <div style={{ marginBottom: 16, display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 12 }}>
          <input
            type="text"
            placeholder="State (e.g., CA)"
            value={state}
            onChange={(e) => setState(e.target.value)}
            style={{ padding: 8, border: '1px solid #ccc', borderRadius: 4 }}
          />
          <input
            type="text"
            placeholder="Specialty (e.g., Cardiology)"
            value={specialty}
            onChange={(e) => setSpecialty(e.target.value)}
            style={{ padding: 8, border: '1px solid #ccc', borderRadius: 4 }}
          />
          <button
            onClick={fetchPhysicians}
            style={{ padding: 8, backgroundColor: '#0066cc', color: '#fff', border: 'none', borderRadius: 4, cursor: 'pointer' }}
          >
            Query Physicians
          </button>
        </div>
        <ul style={{ listStyle: 'none', padding: 0 }}>
          {physicians.map(p => (
            <li key={p.physician_id} style={{ padding: 12, marginBottom: 8, backgroundColor: '#f9f9f9', borderRadius: 4, border: '1px solid #eee' }}>
              <div><strong>Physician ID:</strong> {p.physician_id}</div>
              <div><strong>NPI:</strong> {p.npi}</div>
              <div><strong>Name:</strong> {p.first_name} {p.last_name}</div>
              <div><strong>Specialty:</strong> {p.specialty}</div>
              <div><strong>State:</strong> {p.state}</div>
              <div><strong>Consent Opt-in:</strong> {p.consent_opt_in ? 'Yes' : 'No'}</div>
              <div><strong>Preferred Channel:</strong> {p.preferred_channel}</div>
            </li>
          ))}
        </ul>
        {physicians.length === 0 && <p style={{ color: '#999' }}>No physicians found. Click "Query Physicians" to fetch.</p>}
      </section>

      <section style={{ marginBottom: 32, border: '1px solid #ddd', padding: 16, borderRadius: 4 }}>
        <h2>Messages</h2>
        <div style={{ marginBottom: 16, display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 12 }}>
          <input
            type="number"
            placeholder="Physician ID"
            value={physicianId}
            onChange={(e) => setPhysicianId(e.target.value)}
            style={{ padding: 8, border: '1px solid #ccc', borderRadius: 4 }}
          />
          <input
            type="date"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
            style={{ padding: 8, border: '1px solid #ccc', borderRadius: 4 }}
            placeholder="Start Date"
          />
          <input
            type="date"
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
            style={{ padding: 8, border: '1px solid #ccc', borderRadius: 4 }}
            placeholder="End Date"
          />
          <button
            onClick={fetchMessages}
            style={{ padding: 8, backgroundColor: '#0066cc', color: '#fff', border: 'none', borderRadius: 4, cursor: 'pointer' }}
          >
            Search Messages
          </button>
        </div>

        {classifyResult && (
          <div style={{ padding: 12, marginBottom: 16, backgroundColor: '#e8f5e9', color: '#2e7d32', borderRadius: 4, border: '1px solid #4caf50' }}>
            <strong>Message #{classifyResult.messageId} classified</strong>
            {classifyResult.triggeredRules.length > 0 ? (
              <>
                <br />
                <strong>Rules Triggered:</strong> {classifyResult.triggeredRules.join(', ')}
              </>
            ) : (
              <>
                <br />
                No rules triggered
              </>
            )}
          </div>
        )}

        {messages.length > 0 && (
          <table style={{ width: '100%', borderCollapse: 'collapse', marginBottom: 16 }}>
            <thead>
              <tr style={{ backgroundColor: '#f0f0f0', borderBottom: '2px solid #ddd' }}>
                <th style={{ padding: 12, textAlign: 'left', borderRight: '1px solid #ddd' }}>Message ID</th>
                <th style={{ padding: 12, textAlign: 'left', borderRight: '1px solid #ddd' }}>Timestamp</th>
                <th style={{ padding: 12, textAlign: 'left', borderRight: '1px solid #ddd' }}>Topic</th>
                <th style={{ padding: 12, textAlign: 'left', borderRight: '1px solid #ddd' }}>Sentiment</th>
                <th style={{ padding: 12, textAlign: 'left' }}>Action</th>
              </tr>
            </thead>
            <tbody>
              {messages.map(m => (
                <tr key={m.message_id} style={{ borderBottom: '1px solid #eee' }}>
                  <td style={{ padding: 12, borderRight: '1px solid #eee' }}>{m.message_id}</td>
                  <td style={{ padding: 12, borderRight: '1px solid #eee' }}>{new Date(m.timestamp).toLocaleString()}</td>
                  <td style={{ padding: 12, borderRight: '1px solid #eee' }}>{m.topic}</td>
                  <td style={{ padding: 12, borderRight: '1px solid #eee' }}>{m.sentiment}</td>
                  <td style={{ padding: 12 }}>
                    <button
                      onClick={() => classifyMessage(m.message_id)}
                      style={{ padding: 6, backgroundColor: '#28a745', color: '#fff', border: 'none', borderRadius: 4, cursor: 'pointer' }}
                    >
                      Classify
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}

        {messages.length === 0 && <p style={{ color: '#999' }}>No messages found. Enter filters and click "Search Messages" to fetch.</p>}
      </section>
    </div>
  )
}
