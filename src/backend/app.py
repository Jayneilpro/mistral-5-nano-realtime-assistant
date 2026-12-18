import os
from typing import Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from openai import OpenAI

APP_TITLE = "Mistral 5 Nano Real-Time Triage API"

BASE_URL = os.getenv("LLM_BASE_URL", "https://integrate.api.nvidia.com/v1")
MODEL_ID = os.getenv("LLM_MODEL", "mistralai/Mistral-5-Nano-Instruct")
API_KEY = os.getenv("LLM_API_KEY", "")

client: Optional[OpenAI] = None
if API_KEY:
    client = OpenAI(base_url=BASE_URL, api_key=API_KEY)

app = FastAPI(title=APP_TITLE)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in production
    allow_methods=["*"],
    allow_headers=["*"],
)


class SuggestRequest(BaseModel):
    ticket_text: str = Field(..., min_length=10, description="Raw issue description")
    urgency: str = Field("medium", description="low | medium | high")


class SuggestResponse(BaseModel):
    summary: str
    next_steps: list[str]
    escalation_needed: bool
    confidence: float
    source: str


SYSTEM_PROMPT = """You are an operations triage assistant.
Return practical, short, safe guidance.
Output strict JSON with keys:
summary (string), next_steps (array of <=5 strings), escalation_needed (boolean), confidence (0..1 float).
"""


def mock_response(req: SuggestRequest) -> SuggestResponse:
    text = req.ticket_text.lower()
    escalation = any(k in text for k in ["down", "outage", "payment failed", "security", "breach"])
    steps = [
        "Acknowledge user impact and collect exact error/time.",
        "Check service status dashboard and recent deploy logs.",
        "Reproduce once in staging with same inputs.",
        "Share workaround if available and update customer every 30 minutes.",
    ]
    if escalation or req.urgency == "high":
        steps.insert(0, "Escalate to on-call engineer immediately.")
    return SuggestResponse(
        summary="Likely production issue requiring structured triage.",
        next_steps=steps[:5],
        escalation_needed=escalation or req.urgency == "high",
        confidence=0.62,
        source="mock",
    )


@app.get("/health")
def health():
    return {"ok": True, "model": MODEL_ID, "base_url": BASE_URL, "llm_enabled": bool(client)}


@app.post("/api/suggest", response_model=SuggestResponse)
def suggest(req: SuggestRequest):
    if not client:
        return mock_response(req)

    user_prompt = f"""Ticket:
{req.ticket_text}

Urgency: {req.urgency}
"""

    completion = client.chat.completions.create(
        model=MODEL_ID,
        temperature=0.2,
        max_tokens=300,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    )

    raw = completion.choices[0].message.content
    # Let Pydantic validate/normalize; if model output is malformed this raises 422
    import json
    data = json.loads(raw)

    return SuggestResponse(
        summary=data.get("summary", "No summary provided"),
        next_steps=data.get("next_steps", []),
        escalation_needed=bool(data.get("escalation_needed", False)),
        confidence=float(data.get("confidence", 0.5)),
        source="mistral-5-nano",
    )