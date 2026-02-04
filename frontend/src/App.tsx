import { useMemo, useState } from 'react'

type AnalyzeResponse = {
  spam_probability_percent: number
  threat_type: 'none' | 'scam' | 'phishing' | 'scam_and_phishing'
  risk_level: 'Low' | 'High' | 'Critical'
  reasons: string[]
}

// const API_BASE = 'http://localhost:8000'
const API_BASE = 'https://email-threat-analyzer.onrender.com'

function riskColor(risk: AnalyzeResponse['risk_level']) {
  if (risk === 'Critical') return '#b91c1c'
  if (risk === 'High') return '#b45309'
  return '#15803d'
}

function pct(n: number) {
  if (!Number.isFinite(n)) return '0%'
  return `${n.toFixed(2)}%`
}

export default function App() {
  const [subject, setSubject] = useState('')
  const [body, setBody] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<AnalyzeResponse | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [feedbackStatus, setFeedbackStatus] = useState<string | null>(null)

  const gauge = useMemo(() => {
    const p = result?.spam_probability_percent ?? 0
    const clamped = Math.max(0, Math.min(100, p))
    return clamped
  }, [result])

  async function analyze() {
    setLoading(true)
    setError(null)
    setFeedbackStatus(null)
    try {
      const res = await fetch(`${API_BASE}/api/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          subject: subject.trim() || null,
          body: body,
        }),
      })

      if (!res.ok) {
        const t = await res.text()
        throw new Error(t || `Request failed (${res.status})`)
      }

      const json = (await res.json()) as AnalyzeResponse
      setResult(json)
    } catch (e: any) {
      setError(e?.message ?? 'Unknown error')
      setResult(null)
    } finally {
      setLoading(false)
    }
  }

  async function sendFeedback(label: 'safe' | 'scam') {
    setFeedbackStatus(null)
    try {
      const res = await fetch(`${API_BASE}/api/feedback`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          subject: subject.trim() || null,
          body: body,
          label,
        }),
      })
      if (!res.ok) {
        const t = await res.text()
        throw new Error(t || `Feedback failed (${res.status})`)
      }
      setFeedbackStatus('Feedback saved. (You can retrain the model from backend /api/retrain)')
    } catch (e: any) {
      setFeedbackStatus(e?.message ?? 'Failed to save feedback')
    }
  }

  return (
    <div className="page">
      <div className="container">
        <header className="header">
          <h1>Smart Email Threat Analyzer</h1>
          <p className="subtitle">
            Hybrid detection: ML spam probability + rule-based scam/phishing indicators + explainable reasons.
          </p>
        </header>

        <section className="card">
          <div className="field">
            <label>Subject (optional)</label>
            <input
              value={subject}
              onChange={(e) => setSubject(e.target.value)}
              placeholder="e.g., Urgent: Verify your account"
            />
          </div>

          <div className="field">
            <label>Email body (required)</label>
            <textarea
              value={body}
              onChange={(e) => setBody(e.target.value)}
              placeholder="Paste the email content here..."
              rows={10}
            />
          </div>

          <div className="actions">
            <button onClick={analyze} disabled={loading || body.trim().length === 0}>
              {loading ? 'Analyzing...' : 'Analyze'}
            </button>
          </div>

          {error && <div className="error">{error}</div>}
        </section>

        {result && (
          <section className="card result">
            <div className="resultTop">
              <div className="metric">
                <div className="metricLabel">Spam probability</div>
                <div className="metricValue">{pct(result.spam_probability_percent)}</div>
                <div className="gaugeWrap">
                  <div className="gaugeTrack">
                    <div className="gaugeFill" style={{ width: `${gauge}%` }} />
                  </div>
                </div>
              </div>

              <div className="pillWrap">
                <div className="pill" style={{ background: riskColor(result.risk_level) }}>
                  Risk: {result.risk_level}
                </div>
                <div className="pill secondary">Threat: {result.threat_type}</div>
              </div>
            </div>

            <div className="reasons">
              <h3>Reasons</h3>
              <ul>
                {result.reasons.map((r, idx) => (
                  <li key={idx}>{r}</li>
                ))}
              </ul>
            </div>

            <div className="feedback">
              <h3>Feedback (continuous learning)</h3>
              <p>If the result is wrong, label the email so the model can be retrained later.</p>
              <div className="actions">
                <button className="btnSecondary" onClick={() => sendFeedback('safe')}>
                  Mark as Safe
                </button>
                <button className="btnDanger" onClick={() => sendFeedback('scam')}>
                  Mark as Scam
                </button>
              </div>
              {feedbackStatus && <div className="info">{feedbackStatus}</div>}
            </div>
          </section>
        )}

        <footer className="footer">
          Backend: <code>{API_BASE}</code>
        </footer>
      </div>
    </div>
  )
}
