# Mistral 5 Nano Real-Time Assistant (Python + Node/React)

Small reference project for implementing **Mistral 5 Nano** in a practical, real-time scenario:
- **Scenario**: incoming support/operations tickets need quick triage guidance.
- **Backend**: Python + FastAPI, calling an OpenAI-compatible endpoint hosting Mistral 5 Nano.
- **Frontend**: React (Vite/Node) for a simple analyst UI.

References:
- https://huggingface.co/mistralai
- https://forums.developer.nvidia.com/t/mistral-5-nano-and-flash-released/392680

---

## 1) Why this use case

In real-time support, teams lose time deciding:
1. Is this urgent?
2. Should we escalate?
3. What immediate steps should we run?

This app turns a raw ticket into:
- short summary
- actionable next steps
- escalation flag
- confidence estimate

---

## 2) Project structure

- `src/backend/app.py` – FastAPI service with `/api/suggest`
- `src/backend/requirements.txt` – Python deps
- `src/frontend/*` – React UI

---

## 3) Run backend (Python)

```bash
cd src/backend
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows (PowerShell)
# .venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

Set environment variables (example):

```bash
export LLM_API_KEY="YOUR_KEY"
export LLM_BASE_URL="https://integrate.api.nvidia.com/v1"
export LLM_MODEL="mistralai/Mistral-5-Nano-Instruct"
```

Then run:

```bash
uvicorn app:app --reload --port 8000
```

> If `LLM_API_KEY` is not set, backend returns a mock response so you can still test end-to-end UI.

---

## 4) Run frontend (Node + React)

```bash
cd src/frontend
npm install
npm run dev
```

Open: `http://localhost:5173`

---

## 5) API quick test

```bash
curl -X POST http://localhost:8000/api/suggest \
  -H "Content-Type: application/json" \
  -d '{
    "ticket_text":"Payments failing for EU users after latest deploy. Error 502.",
    "urgency":"high"
  }'
```

---

## 6) Guidance for real implementation

1. **Provider choice**
   - Use any endpoint where Mistral 5 Nano is available and OpenAI-compatible.
   - Keep `LLM_BASE_URL` and `LLM_MODEL` configurable.

2. **Reliability**
   - Add timeout + retry with backoff.
   - Circuit-break to mock/fallback response.
   - Log request IDs and latency.

3. **Safety/quality**
   - Force JSON output.
   - Validate output schema (already partially done with Pydantic).
   - Add domain rules before showing to users (e.g., mandatory escalation for security incidents).

4. **Production hardening**
   - Restrict CORS.
   - Add auth for API.
   - Add rate limiting.
   - Add observability (metrics, traces, error monitoring).

---

## 7) Notes

- This is intentionally lightweight (not heavy code).
- Good starting point for customer support, incident triage, NOC/SRE assistants, or internal helpdesk copilots.