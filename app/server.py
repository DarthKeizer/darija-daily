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
OR_MODEL = os.getenv("OPENROUTER_MODEL", "").strip()
AZ_KEY = os.getenv("AZURE_SPEECH_KEY", "").strip()
AZ_REGION = os.getenv("AZURE_SPEECH_REGION", "westeurope").strip()
VOICE = os.getenv("AZURE_VOICE", "ar-MA-MounaNeural").strip()
RATE = os.getenv("AZURE_RATE", "-10%").strip()
PASSWORD = os.getenv("APP_PASSWORD", "").strip()
# Stem: "edge" (gratis, Marokkaanse stem Mouna, geen account), "openrouter" (OpenAI-stem, kost credits) of "azure"
TTS_PROVIDER = os.getenv("TTS_PROVIDER", "edge").strip().lower()
EDGE_VOICE = os.getenv("EDGE_VOICE", "ar-MA-MounaNeural").strip()
EDGE_RATE = os.getenv("EDGE_RATE", "-10%").strip()
OR_TTS_MODEL = os.getenv("OPENROUTER_TTS_MODEL", "openai/gpt-4o-mini-tts-2025-12-15").strip()
OR_TTS_VOICE = os.getenv("OPENROUTER_TTS_VOICE", "coral").strip()
OR_TTS_STYLE = os.getenv(
    "OPENROUTER_TTS_STYLE",
    "Speak Moroccan Darija (Moroccan Arabic) as a woman from Larache in northern Morocco would say it in everyday "
    "conversation. Do not use Modern Standard Arabic pronunciation; drop short vowels the way Darija does. "
    "Speak clearly and a little slowly, for a language learner.",
).strip()


def use_azure() -> bool:
    return TTS_PROVIDER == "azure" and AZ_KEY != ""


def use_openrouter_tts() -> bool:
    return TTS_PROVIDER == "openrouter" and OR_KEY != ""


def use_edge() -> bool:
    # gratis stem; ook als terugval wanneer de gekozen dienst geen sleutel heeft
    return TTS_PROVIDER == "edge" or not (use_azure() or use_openrouter_tts())


# Latijnse uitspraak bij elke Arabische zin, als hint voor de stem
PRON = {}
_item = re.compile(r'\["((?:[^"\\]|\\.)*)","((?:[^"\\]|\\.)*)","((?:[^"\\]|\\.)*)"\]')
for _f in sorted(WEB.glob("course*.js")):
    for _ar, _lat, _nl in _item.findall(_f.read_text(encoding="utf-8")):
        PRON.setdefault(_ar.replace("…", "").strip(), _lat.replace("…", "").strip())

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
    if use_edge():
        sig = f"edge|{EDGE_VOICE}|{EDGE_RATE}"
    elif use_azure():
        sig = f"{VOICE}|{RATE}"
    else:
        sig = f"or|{OR_TTS_MODEL}|{OR_TTS_VOICE}|{OR_TTS_STYLE}"
    return hashlib.sha1(f"{sig}|{text}".encode()).hexdigest()


@app.get("/api/config")
def config():
    has_audio = use_edge() or use_azure() or use_openrouter_tts() or any(AUDIO.glob("*.mp3"))
    return {"chat": OR_KEY != "" and OR_MODEL != "", "tts": has_audio}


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


async def synth_edge(text: str) -> bytes:
    import edge_tts
    data = b""
    async for chunk in edge_tts.Communicate(text, EDGE_VOICE, rate=EDGE_RATE).stream():
        if chunk["type"] == "audio":
            data += chunk["data"]
    if not data:
        raise httpx.HTTPError("geen audio ontvangen")
    return data


async def synth_openrouter(text: str) -> bytes:
    style = OR_TTS_STYLE
    lat = PRON.get(text)
    if lat:
        style += f" Pronounce it like this Latin transliteration (3=ع, 7=ح, 9=ق, gh=غ, kh=خ): {lat}"
    body = {"model": OR_TTS_MODEL, "input": text, "voice": OR_TTS_VOICE,
            "response_format": "mp3", "instructions": style}
    headers = {"Authorization": f"Bearer {OR_KEY}", "X-Title": "Darija daily"}
    async with httpx.AsyncClient(timeout=60) as c:
        r = await c.post("https://openrouter.ai/api/v1/audio/speech", headers=headers, json=body)
        if r.status_code == 400:  # sommige modellen kennen 'instructions' niet
            body.pop("instructions", None)
            r = await c.post("https://openrouter.ai/api/v1/audio/speech", headers=headers, json=body)
    r.raise_for_status()
    if not r.headers.get("content-type", "").startswith("audio"):
        raise httpx.HTTPError(f"geen audio terug: {r.text[:200]}")
    return r.content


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
        if not (use_edge() or use_azure() or use_openrouter_tts()):
            raise HTTPException(404)
        try:
            if use_edge():
                data = await synth_edge(text)
            elif use_azure():
                data = await synth(text)
            else:
                data = await synth_openrouter(text)
        except Exception as e:
            raise HTTPException(502, f"Stem: {e}")
        tmp = f.with_suffix(".tmp")
        tmp.write_bytes(data)
        tmp.replace(f)
    return FileResponse(f, media_type="audio/mpeg", headers={"Cache-Control": "public, max-age=31536000"})


@app.post("/api/chat")
async def chat(request: Request):
    if not OR_KEY or not OR_MODEL:
        raise HTTPException(503, "Geen OpenRouter-sleutel of model ingesteld")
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
