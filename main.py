import os, json, uuid
from pathlib import Path
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from google import genai

TOKEN = os.getenv("JARVIS_API_TOKEN", "")
KEY = os.getenv("GEMINI_API_KEY", "")
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
OUT = Path("approved_artifacts")
OUT.mkdir(exist_ok=True)
app = FastAPI(title="JARVIS backend")

def auth(value):
    if not TOKEN:
        raise HTTPException(503, "Backend token not configured")
    if value != "Bearer " + TOKEN:
        raise HTTPException(401, "Unauthorized")

class Chat(BaseModel):
    message: str = Field(min_length=1, max_length=12000)

class Artifact(BaseModel):
    filename: str = Field(min_length=1, max_length=100)
    content: str = Field(min_length=1, max_length=50000)
    language: str = Field(default="text", max_length=30)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/chat")
def chat(data: Chat, authorization: str | None = Header(default=None)):
    auth(authorization)
    if not KEY:
        raise HTTPException(503, "Gemini API key not configured")
    prompt = (
        "You are JARVIS, a Bengali-first AI coding assistant. Answer in the user's "
        "language. You may propose code but must NEVER execute code, access devices, "
        "install apps, send messages, make purchases, or modify files. Do not claim "
        "live internet access unless browsing was actually performed. Never reveal "
        "secrets. Return JSON only with keys answer and artifact. artifact is null "
        "or an object with filename, language, content. The Android app requires "
        "separate explicit user approval before saving any proposed artifact.\nUSER: "
        + data.message
    )
    try:
        result = genai.Client(api_key=KEY).models.generate_content(model=MODEL, contents=prompt)
        raw = (result.text or "").strip()
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
        obj = json.loads(raw)
        if obj.get("artifact") is not None:
            Artifact(**obj["artifact"])
        return {"answer": str(obj.get("answer", "")), "artifact": obj.get("artifact")}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(502, "AI request failed: " + type(exc).__name__)

@app.post("/api/approve-artifact")
def approve(data: Artifact, authorization: str | None = Header(default=None)):
    auth(authorization)
    # Stores approved text only. It does not run generated code.
    name = Path(data.filename).name.replace("..", "_")
    if name in ("", ".", "/"):
        raise HTTPException(400, "Invalid filename")
    ident = str(uuid.uuid4())
    (OUT / (ident + "_" + name)).write_text(data.content, encoding="utf-8")
    return {"status": "saved_not_executed", "id": ident, "filename": name}
