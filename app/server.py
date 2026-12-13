"""Darija daily - kleine server voor thuis.

Serveert de app, bewaart voortgang, maakt Marokkaanse spraak via Azure
(met cache) en stuurt de gesprekspartner naar OpenRouter.
"""
import base64
import hashlib
import json
import os
import pathlib
import re
import secrets
from xml.sax.saxutils import escape

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

BASE = pathlib.Path(__file__).parent
WEB = BASE / "web"
DATA = pathlib.Path(os.getenv("DATA_DIR", "/var/lib/darija"))
AUDIO = DATA / "audio"
PROG = DATA / "progress"
for d in (AUDIO, PROG):
    d.mkdir(parents=True, exist_ok=True)

OR_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
OR_MODEL = os.getenv("OPENROUTER_MODEL", "anthropic/claude-sonnet-4.5").strip()
AZ_KEY = os.getenv("AZURE_SPEECH_KEY", "").strip()
AZ_REGION = os.getenv("AZURE_SPEECH_REGION", "westeurope").strip()
VOICE = os.getenv("AZURE_VOICE", "ar-MA-MounaNeural").strip()
RATE = os.getenv("AZURE_RATE", "-10%").strip()
PASSWORD = os.getenv("APP_PASSWORD", "").strip()

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


@app.middleware("http")
async def basic_auth(request: Request, call_next):
    if PASSWORD:
        ok = False
        h = request.headers.get("authorization", "")
        if h.startswith("Basic "):
            try:
                pw = base64.b64decode(h[6:]).decode().split(":", 1)[1]
                ok = secrets.compare_digest(pw, PASSWORD)
            except Exception:
                ok = False
        if not ok:
            return Response(status_code=401, headers={"WWW-Authenticate": 'Basic realm="Darija"'})
    return await call_next(request)


def safe(name: str) -> str:
    return re.sub(r"[^a-z0-9_-]", "", name.lower())[:40] or "default"


def audio_key(text: str) -> str:
    return hashlib.sha1(f"{VOICE}|{RATE}|{text}".encode()).hexdigest()


@app.get("/api/config")
def config():
    has_audio = AZ_KEY != "" or any(AUDIO.glob("*.mp3"))
    return {"chat": OR_KEY != "", "tts": has_audio}


@app.get("/api/progress/{user}")
def get_progress(user: str):
    f = PROG / f"{safe(user)}.json"
    return JSONResponse(json.loads(f.read_text()) if f.exists() else None)


@app.put("/api/progress/{user}")
async def put_progress(user: str, request: Request):
    body = await request.body()
    if len(body) > 5_000_000:
        raise HTTPException(413)
    json.loads(body)  # alleen geldige JSON opslaan
    f = PROG / f"{safe(user)}.json"
    tmp = f.with_suffix(".tmp")
    tmp.write_bytes(body)
    tmp.replace(f)
    return {"ok": True}


async def synth(text: str) -> bytes:
    ssml = (
        '<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="ar-MA">'
        f'<voice name="{escape(VOICE)}"><prosody rate="{escape(RATE)}">{escape(text)}</prosody></voice></speak>'
    )
    async with httpx.AsyncClient(timeout=30) as c:
        r = await c.post(
            f"https://{AZ_REGION}.tts.speech.microsoft.com/cognitiveservices/v1",
            headers={
                "Ocp-Apim-Subscription-Key": AZ_KEY,
                "Content-Type": "application/ssml+xml",
                "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3",
                "User-Agent": "darija-daily",
            },
            content=ssml.encode(),
        )
    r.raise_for_status()
    return r.content


@app.get("/api/tts")
async def tts(t: str):
    text = t.replace("…", "").strip()[:300]
    if not text:
        raise HTTPException(400)
    f = AUDIO / f"{audio_key(text)}.mp3"
    if not f.exists():
        if not AZ_KEY:
            raise HTTPException(404)
        try:
            data = await synth(text)
        except httpx.HTTPError as e:
            raise HTTPException(502, f"Azure: {e}")
        tmp = f.with_suffix(".tmp")
        tmp.write_bytes(data)
        tmp.replace(f)
    return FileResponse(f, media_type="audio/mpeg", headers={"Cache-Control": "public, max-age=31536000"})


@app.post("/api/chat")
async def chat(request: Request):
    if not OR_KEY:
        raise HTTPException(503, "Geen OpenRouter-sleutel ingesteld")
    body = await request.json()
    prompt = str(body.get("prompt", ""))[:20000]
    if not prompt:
        raise HTTPException(400)
    async with httpx.AsyncClient(timeout=90) as c:
        r = await c.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {OR_KEY}", "X-Title": "Darija daily"},
            json={"model": OR_MODEL, "max_tokens": 700, "messages": [{"role": "user", "content": prompt}]},
        )
    if r.status_code == 429:
        raise HTTPException(429)
    if r.status_code >= 400:
        raise HTTPException(502, f"OpenRouter {r.status_code}: {r.text[:300]}")
    return {"text": r.json()["choices"][0]["message"]["content"]}


app.mount("/", StaticFiles(directory=WEB, html=True), name="web")
