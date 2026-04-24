from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.middleware import SlowAPIMiddleware

import requests
import random


OLLAMA_BASE = "http://localhost:11434"

# ─────────────────────────────────────────────
# APP
# ─────────────────────────────────────────────
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)

# ─────────────────────────────────────────────
# MODELS
# ─────────────────────────────────────────────
class TranslateRequest(BaseModel):
    text: str
    user_translation: str
    source: str
    target: str


class GenerateRequest(BaseModel):
    source: str
    recent: list[str] = []

# ─────────────────────────────────────────────
# OLLAMA CALL (FIXED)
# ─────────────────────────────────────────────
def call_ollama(prompt: str, temperature: float = 0.7):
    try:
        res = requests.post(
            f"{OLLAMA_BASE}/api/generate",   
            json={
                "model": "translategemma:4b",  # ✅ YOUR MODEL
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature
                }
            },
            timeout=100
        )

        if not res.ok:
            raise Exception(res.text)

        return res.json().get("response", "").strip()

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ollama request failed: {str(e)}"
        )

# ─────────────────────────────────────────────
# TRANSLATE API
# ─────────────────────────────────────────────
@app.post("/translate")
@limiter.limit("5/second")
def translate_api(req: TranslateRequest, request: Request):

    prompt = f"""
You are a STRICT translation evaluation engine.

IMPORTANT RULES:
- You MUST follow the output format exactly.
- Do NOT add explanations.
- Do NOT add extra text.
- Output ONLY the required fields.

TASK:
1. Translate the SOURCE text from {req.source} to {req.target}.
2. Compare with USER translation.
3. Decide correctness.

DEFINITION:
- correct = same meaning, natural grammar, fluent.
- incorrect = meaning differs, missing info, or unnatural grammar.

OUTPUT FORMAT (STRICT):
Translation: <final correct translation>
Decision: correct OR incorrect

SOURCE TEXT:
{req.text}

USER TRANSLATION:
{req.user_translation}
"""

    output = call_ollama(prompt, temperature=0)

    translation = ""
    decision = "incorrect"

    for line in output.split("\n"):
        if line.lower().startswith("translation:"):
            translation = line.split(":", 1)[1].strip()
        if "decision:" in line.lower():
            decision = line.split(":", 1)[1].strip().lower()

    if not translation:
        raise HTTPException(status_code=500, detail="Invalid model response")

    return {
        "translation": translation,
        "decision": decision
    }

# ─────────────────────────────────────────────
# GENERATE SENTENCE API
# ─────────────────────────────────────────────
TOPICS = [
    "food", "travel", "weather", "work", "family",
    "shopping", "sports", "nature", "technology",
    "emotions", "health", "music", "cinema"
]

@app.post("/generate")
@limiter.limit("5/second")
def generate_sentence(req: GenerateRequest, request: Request):

    topic = random.choice(TOPICS)

    avoid_block = ""
    if req.recent:
        avoid_block = "\n".join(f"- {s}" for s in req.recent)

    prompt = f"""
Generate ONE natural sentence in {req.source}.

Topic: {topic}

Do NOT repeat:
{avoid_block}

Only output the sentence.
"""

    sentence = call_ollama(prompt, temperature=1.1)

    if not sentence:
        raise HTTPException(status_code=500, detail="Empty model response")

    return {"sentence": sentence}
