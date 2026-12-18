export async function suggest(ticketText, urgency) {
  const res = await fetch("http://localhost:8000/api/suggest", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ ticket_text: ticketText, urgency })
  });

  if (!res.ok) throw new Error(`Backend error: ${res.status}`);
  return res.json();
}