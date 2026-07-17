import { useEffect, useMemo, useState } from 'react'
import { createRecord, listRecords, updateRecord, deleteRecord, exportUrl } from '../api'

// --- date helpers -----------------------------------------------------
// OpenWeatherMap's free tier only gives real data for "today" plus a
// 5-day forecast ahead. Anything further in the past just falls back to
// today's conditions marked "estimated" on the backend, so we cap the
// picker at 5 days in either direction to keep the UI honest about what
// the app can actually show.
const MAX_SPAN_DAYS = 5

function toISODate(d) {
  // Use LOCAL date parts, not toISOString() — toISOString() converts to
  // UTC first, which rolls the date back a day for anyone in a UTC+
  // timezone (e.g. India, UTC+5:30) once local time is past midnight UTC.
  const year = d.getFullYear()
  const month = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

function addDays(base, days) {
  const d = new Date(base)
  d.setDate(d.getDate() + days)
  return d
}

export default function RecordsManager() {
  const [records, setRecords] = useState([])
  const [direction, setDirection] = useState('upcoming') // 'upcoming' | 'past'
  const [form, setForm] = useState({ location: '', start_date: '', end_date: '' })
  const [editingId, setEditingId] = useState(null)
  const [error, setError] = useState(null)

  // Today, and the min/max the date pickers are allowed to show, recomputed
  // whenever the user flips between "Upcoming" and "Past". The calendar's
  // native min/max already greys out every disabled date — no separate
  // slider needed on top of that.
  const today = useMemo(() => new Date(new Date().toDateString()), [])
  const todayISO = useMemo(() => toISODate(today), [today])

  const { minISO, maxISO } = useMemo(() => {
    if (direction === 'past') {
      return { minISO: toISODate(addDays(today, -MAX_SPAN_DAYS)), maxISO: todayISO }
    }
    return { minISO: todayISO, maxISO: toISODate(addDays(today, MAX_SPAN_DAYS)) }
  }, [direction, today, todayISO])

  // Whenever direction changes (and we're not mid-edit of an existing
  // record), snap start/end back to the full default window so the form
  // never sits on a disabled date.
  useEffect(() => {
    if (editingId) return
    if (direction === 'past') {
      setForm((f) => ({ ...f, start_date: minISO, end_date: todayISO }))
    } else {
      setForm((f) => ({ ...f, start_date: todayISO, end_date: maxISO }))
    }
  }, [direction, editingId, todayISO, minISO, maxISO])

  async function refresh() {
    try {
      setRecords(await listRecords())
    } catch (e) {
      setError(e.message)
    }
  }

  useEffect(() => { refresh() }, [])

  async function handleSubmit(e) {
    e.preventDefault()
    setError(null)
    try {
      if (editingId) {
        await updateRecord(editingId, form)
        setEditingId(null)
      } else {
        await createRecord(form)
      }
      setForm({ location: '', start_date: '', end_date: '' })
      refresh()
    } catch (e) {
      setError(e.message)
    }
  }

  function startEdit(r) {
    setEditingId(r.id)
    // Infer which mode the saved record's range falls into so the picker's
    // enabled window matches it instead of jumping back to the default.
    setDirection(r.end_date <= todayISO ? 'past' : 'upcoming')
    setForm({ location: r.location_query, start_date: r.start_date, end_date: r.end_date })
  }

  function cancelEdit() {
    setEditingId(null)
    setDirection('upcoming')
  }

  async function handleDelete(id) {
    setError(null)
    try {
      await deleteRecord(id)
      refresh()
    } catch (e) {
      setError(e.message)
    }
  }

  return (
    <div className="records-manager">
      <h2>Saved Weather Lookups (CRUD)</h2>
      <form className="record-form" onSubmit={handleSubmit}>
        <input
          type="text"
          placeholder="Location"
          value={form.location}
          onChange={(e) => setForm({ ...form, location: e.target.value })}
          required
        />
        <div className="date-range-picker">
          <div className="date-direction-toggle" role="group" aria-label="Date direction">
            <button
              type="button"
              className={direction === 'past' ? 'active' : ''}
              onClick={() => setDirection('past')}
            >
              ← Past
            </button>
            <button
              type="button"
              className={direction === 'upcoming' ? 'active' : ''}
              onClick={() => setDirection('upcoming')}
            >
              Upcoming →
            </button>
          </div>

          <div className="date-inputs">
            <label>
              Start
              <input
                type="date"
                value={form.start_date}
                min={minISO}
                max={maxISO}
                onChange={(e) => setForm({ ...form, start_date: e.target.value })}
                required
              />
            </label>
            <label>
              End
              <input
                type="date"
                value={form.end_date}
                min={minISO}
                max={maxISO}
                onChange={(e) => setForm({ ...form, end_date: e.target.value })}
                required
              />
            </label>
          </div>
        </div>

        <button type="submit">{editingId ? 'Update Record' : 'Save Record'}</button>
        {editingId && (
          <button type="button" className="secondary" onClick={cancelEdit}>
            Cancel
          </button>
        )}
      </form>

      {error && <div className="error-message">⚠️ {error}</div>}

      <div className="export-buttons">
        <span>Export:</span>
        {['json', 'csv', 'xml', 'markdown', 'pdf'].map((fmt) => (
          <a key={fmt} href={exportUrl(fmt)} target="_blank" rel="noreferrer">{fmt.toUpperCase()}</a>
        ))}
      </div>

      <table className="records-table">
        <thead>
          <tr>
            <th>Location</th><th>Start</th><th>End</th><th>Saved</th><th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {records.map((r) => (
            <tr key={r.id}>
              <td>{r.resolved_name}</td>
              <td>{r.start_date}</td>
              <td>{r.end_date}</td>
              <td>{new Date(r.created_at).toLocaleDateString()}</td>
              <td>
                <button className="link-btn" onClick={() => startEdit(r)}>Edit</button>
                <button className="link-btn danger" onClick={() => handleDelete(r.id)}>Delete</button>
              </td>
            </tr>
          ))}
          {records.length === 0 && (
            <tr><td colSpan="5" className="empty-row">No records yet — save one above.</td></tr>
          )}
        </tbody>
      </table>
    </div>
  )
}
