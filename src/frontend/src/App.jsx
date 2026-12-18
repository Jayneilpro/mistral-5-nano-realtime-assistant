import React, { useState } from "react";
import { suggest } from "./api";

export default function App() {
  const [ticketText, setTicketText] = useState(
    "Customer cannot complete checkout, gets 'payment failed' since 10:15 UTC."
  );
  const [urgency, setUrgency] = useState("high");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  async function onSubmit(e) {
    e.preventDefault();
    setLoading(true);
    try {
      const data = await suggest(ticketText, urgency);
      setResult(data);
    } catch (err) {
      setResult({ summary: err.message, next_steps: [], escalation_needed: false, confidence: 0 });
    } finally {
      setLoading(false);
    }
  }

  return (
    <main style={{ maxWidth: 820, margin: "2rem auto", fontFamily: "Arial, sans-serif" }}>
      <h1>Mistral 5 Nano - Real-Time Issue Triage</h1>
      <p>Use case: support engineer needs immediate guidance for incoming incidents.</p>

      <form onSubmit={onSubmit}>
        <textarea
          rows={6}
          style={{ width: "100%", marginBottom: 12 }}
          value={ticketText}
          onChange={(e) => setTicketText(e.target.value)}
        />
        <div style={{ marginBottom: 12 }}>
          <label>Urgency: </label>
          <select value={urgency} onChange={(e) => setUrgency(e.target.value)}>
            <option value="low">low</option>
            <option value="medium">medium</option>
            <option value="high">high</option>
          </select>
        </div>
        <button disabled={loading}>{loading ? "Thinking..." : "Get Triage Plan"}</button>
      </form>

      {result && (
        <section style={{ marginTop: 24, borderTop: "1px solid #ddd", paddingTop: 16 }}>
          <h2>Suggestion</h2>
          <p><strong>Summary:</strong> {result.summary}</p>
          <p><strong>Escalation Needed:</strong> {String(result.escalation_needed)}</p>
          <p><strong>Confidence:</strong> {result.confidence}</p>
          <ol>
            {(result.next_steps || []).map((s, i) => <li key={i}>{s}</li>)}
          </ol>
          <small>Source: {result.source}</small>
        </section>
      )}
    </main>
  );
}