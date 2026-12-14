"""Darija daily - kleine server voor thuis.

Serveert de app, bewaart voortgang, maakt Marokkaanse spraak via Azure
(met cache) en stuurt de gesprekspartner naar OpenRouter.
"""
import asyncio
import base64
import hashlib
import json
import os
import pathlib
import re
import secrets
import time
from xml.sax.saxutils import escape

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

BASE = pathlib.Path(__file__).parent
WEB = BASE / "web"
DATA = pathlib.Path(os.getenv("DATA_DIR", "/var/lib/darija"))
AUDIO = DATA / "audio"
# Habibi-TTS (open Darija-model, op deze server vooraf gemaakt door tools/habibi_gen.py); Mouna is de reserve
HABIBI = DATA / "audio-habibi"
ECHT = DATA / "audio-echt"  # echte opnames uit atlasia/DODa-audio-dataset (tools/doda_echt.py)
DARIJA_VOICE = os.getenv("DARIJA_VOICE", "habibi").strip().lower()


def habibi_file(text: str) -> pathlib.Path:
    return HABIBI / f"{hashlib.sha1(text.encode()).hexdigest()}.mp3"


def echt_file(text: str) -> pathlib.Path:
    return ECHT / f"{hashlib.sha1(text.encode()).hexdigest()}.mp3"


PROG = DATA / "progress"
DATA.mkdir(parents=True, exist_ok=True)
os.chmod(DATA, 0o700)
for d in (AUDIO, PROG):
    d.mkdir(parents=True, exist_ok=True)
    # Voortgang, accounts en audiocache zijn privédata.
    os.chmod(d, 0o700)

OR_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
OR_MODEL = os.getenv("OPENROUTER_MODEL", "").strip()
# Gesprekspartner via Google Gemini (gratis sleutel van aistudio.google.com). Wordt eerst geprobeerd;
# is het dagquotum op of lukt het niet, dan gaat het verder via OpenRouter (als dat is ingesteld).
GEMINI_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODELS = [m.strip() for m in os.getenv("GEMINI_MODEL", "gemini-flash-latest,gemini-flash-lite-latest").split(",") if m.strip()]
AZ_KEY = os.getenv("AZURE_SPEECH_KEY", "").strip()
AZ_REGION = os.getenv("AZURE_SPEECH_REGION", "westeurope").strip()
VOICE = os.getenv("AZURE_VOICE", "ar-MA-MounaNeural").strip()
RATE = os.getenv("AZURE_RATE", "-10%").strip()
PASSWORD = os.getenv("APP_PASSWORD", "").strip()
TTS_CHECK_TOKEN = os.getenv("TTS_CHECK_TOKEN", "").strip()
SESSION_TTL = 30 * 24 * 60 * 60  # 30 dagen, zowel server- als browserzijde.
# Stem: "edge" (gratis, Marokkaanse stem Mouna, geen account), "openrouter" (OpenAI-stem, kost credits) of "azure"
TTS_PROVIDER = os.getenv("TTS_PROVIDER", "edge").strip().lower()
EDGE_VOICE = os.getenv("EDGE_VOICE", "ar-MA-MounaNeural").strip()
EDGE_RATE = os.getenv("EDGE_RATE", "-10%").strip()
RETIRED_TTS_TEXT: set[str] = set()  # Arabische teksten die nooit (meer) audio krijgen
OR_TTS_MODEL = os.getenv("OPENROUTER_TTS_MODEL", "openai/gpt-4o-mini-tts-2025-12-15").strip()
OR_TTS_VOICE = os.getenv("OPENROUTER_TTS_VOICE", "coral").strip()
OR_TTS_STYLE = os.getenv(
    "OPENROUTER_TTS_STYLE",
    "Speak Moroccan Darija (Moroccan Arabic) as a woman from Larache in northern Morocco would say it in everyday "
    "conversation. Do not use Modern Standard Arabic pronunciation; drop short vowels the way Darija does. "
    "Speak clearly and a little slowly, for a language learner.",
).strip()


def use_azure() -> bool:
    # Betaalde TTS-providers zijn bewust uitgeschakeld: deze installatie blijft gratis.
    return False


def use_openrouter_tts() -> bool:
    return False


def use_edge() -> bool:
    # De gratis Edge-stem is de enige ondersteunde TTS-provider.
    return True


# Latijnse uitspraak bij elke Arabische zin, als hint voor de stem
PRON = {}
_item = re.compile(r'\["((?:[^"\\]|\\.)*)","((?:[^"\\]|\\.)*)","((?:[^"\\]|\\.)*)"\]')
for _f in sorted(WEB.glob("course*.js")):
    for _ar, _lat, _nl in _item.findall(_f.read_text(encoding="utf-8")):
        clean_ar = _ar.replace("…", "").strip()
        if clean_ar not in RETIRED_TTS_TEXT:
            PRON.setdefault(clean_ar, _lat.replace("…", "").strip())

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


@app.middleware("http")
async def basic_auth(request: Request, call_next):
    if request.url.path in ("/api/tts", "/api/tts-check") and valid_tts_check_token(request):
        return await call_next(request)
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


STATUS_F = DATA / "tts_status.json"


@app.get("/api/config")
def config():
    has_audio = use_edge() or use_azure() or use_openrouter_tts() or any(AUDIO.glob("*.mp3"))
    st = {}
    try:
        st = json.loads(STATUS_F.read_text())
    except Exception:
        pass
    return {"chat": GEMINI_KEY != "" or (OR_KEY != "" and OR_MODEL != ""), "tts": has_audio, "tts_status": st,
            "audio_files": len(list(AUDIO.glob("*.mp3"))),
            "habibi_files": len(list(HABIBI.glob("*.mp3"))) if HABIBI.exists() else 0,
            "echt_files": len(list(ECHT.glob("*.mp3"))) if ECHT.exists() else 0, "voice": DARIJA_VOICE}


# ---------- accounts ----------
USERS_F = DATA / "users.json"
SESS_F = DATA / "sessions.json"
COOKIE = "darija_session"
# Mislukte inlogpogingen per sleutel: (aantal, begin van het venster). Alleen in het geheugen.
LOGIN_FAILURES: dict[str, tuple[int, float]] = {}
LOGIN_WINDOW = 10 * 60
LOGIN_MAX_FAILURES = 5  # zelfde apparaat (IP) en dezelfde naam
LOGIN_LIMITS = {"pair": LOGIN_MAX_FAILURES, "ip": 20, "user": 30}  # per 10 minuten
LOGIN_MAX_KEYS = 10_000  # begrenst het geheugen bij veel verschillende namen of IP's
MIN_PW = 6  # Halil wil bewust geen strengere regels (14 december 2026)


def load_json(f: pathlib.Path, default):
    try:
        value = json.loads(f.read_text())
        if isinstance(default, dict) and not isinstance(value, dict):
            return default
        return value
    except Exception:
        return default


def load_sessions() -> dict:
    value = load_json(SESS_F, {})
    return value if isinstance(value, dict) else {}


def _now() -> float:
    return time.monotonic()


def login_keys(request: Request, name: str) -> dict[str, str]:
    ip = request.client.host if request.client else "unknown"
    return {"pair": f"pair|{ip}|{name}", "ip": f"ip|{ip}", "user": f"user|{name}"}


def prune_login_failures(now: float) -> None:
    for k in [k for k, (_, start) in LOGIN_FAILURES.items() if now - start >= LOGIN_WINDOW]:
        del LOGIN_FAILURES[k]
    if len(LOGIN_FAILURES) > LOGIN_MAX_KEYS:  # oudste eerst weg
        for k, _ in sorted(LOGIN_FAILURES.items(), key=lambda kv: kv[1][1])[: len(LOGIN_FAILURES) - LOGIN_MAX_KEYS]:
            del LOGIN_FAILURES[k]


def login_limited(request: Request, name: str) -> bool:
    now = _now()
    prune_login_failures(now)
    for kind, key in login_keys(request, name).items():
        count, _ = LOGIN_FAILURES.get(key, (0, now))
        if count >= LOGIN_LIMITS[kind]:
            return True
    return False


def record_login_failure(request: Request, name: str) -> None:
    now = _now()
    for key in login_keys(request, name).values():
        count, start = LOGIN_FAILURES.get(key, (0, now))
        LOGIN_FAILURES[key] = (count + 1, start)
    prune_login_failures(now)


def save_json(f: pathlib.Path, obj) -> None:
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False))
    os.chmod(tmp, 0o600)
    tmp.replace(f)


def hash_pw(pw: str) -> str:
    salt = secrets.token_bytes(16)
    h = hashlib.scrypt(pw.encode(), salt=salt, n=2**14, r=8, p=1)
    return salt.hex() + "$" + h.hex()


DUMMY_HASH = "00" * 16 + "$" + "00" * 64


def check_pw(pw: str, stored: str) -> bool:
    try:
        salt, h = stored.split("$")
        got = hashlib.scrypt(pw.encode(), salt=bytes.fromhex(salt), n=2**14, r=8, p=1).hex()
        return secrets.compare_digest(got, h)
    except Exception:
        return False


def users() -> dict:
    # Alleen een ontbrekend bestand betekent "nog geen accounts". Een bestaand maar
    # corrupt bestand mag nooit stilzwijgend de app terugzetten naar open toegang.
    if not USERS_F.exists():
        return {}
    try:
        data = json.loads(USERS_F.read_text())
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Kan accounts niet veilig lezen: {USERS_F}") from exc
    if not isinstance(data, dict):
        raise RuntimeError(f"Accountsbestand heeft ongeldig formaat: {USERS_F}")
    return data


def current_user(request: Request):
    tok = request.cookies.get(COOKIE)
    if not tok:
        return None
    session = load_sessions().get(tok)
    if not isinstance(session, dict):
        return None
    created = session.get("t")
    now = int(time.time())
    if not isinstance(created, int) or created > now + 300 or now - created > SESSION_TTL:
        return None
    name = session.get("user")
    return name if name in users() else None


def is_admin(name) -> bool:
    return bool(name and users().get(name, {}).get("admin"))


PUBLIC = {"/login.html", "/api/login", "/favicon.ico"}


def valid_tts_check_token(request: Request) -> bool:
    if not TTS_CHECK_TOKEN:
        return False
    auth = request.headers.get("authorization", "")
    if not auth.startswith("Bearer "):
        return False
    return secrets.compare_digest(auth[7:].strip(), TTS_CHECK_TOKEN)


@app.middleware("http")
async def session_auth(request: Request, call_next):
    # Alleen de healthcheck mag met een aparte, sterke server-token zonder sessie.
    # De gewone /api/tts-route blijft altijd onder account-authenticatie vallen.
    # Het audio-script (pregenerate.py) en de healthcheck gebruiken dezelfde servertoken.
    internal_tts_check = request.url.path in ("/api/tts", "/api/tts-check") and valid_tts_check_token(request)
    # Via Tailscale Funnel (internet) nooit een open app: zonder accounts alles weigeren.
    if request.headers.get("tailscale-funnel-request") and not users():
        return Response("Maak eerst een account (darija-users add NAAM).", status_code=403)
    if users() and request.url.path not in PUBLIC and not internal_tts_check and not current_user(request):
        if request.url.path.startswith("/api/"):
            return JSONResponse({"detail": "niet ingelogd"}, status_code=401)
        return Response(status_code=303, headers={"Location": "/login.html"})
    return await call_next(request)


@app.post("/api/login")
async def login(request: Request):
    b = await request.json()
    name = safe(str(b.get("name", "")))
    if login_limited(request, name):
        raise HTTPException(429, "Te veel mislukte pogingen")
    u = users().get(name)
    # Ook bij een onbekende naam een wachtwoord-hash uitrekenen: zelfde responstijd.
    ok = check_pw(str(b.get("password", "")), u["pw"] if u else DUMMY_HASH)
    if not u or not ok:
        record_login_failure(request, name)
        await asyncio.sleep(1.5)
        raise HTTPException(401, "Naam of wachtwoord klopt niet")
    LOGIN_FAILURES.pop(login_keys(request, name)["pair"], None)
    tok = secrets.token_urlsafe(32)
    sess = load_sessions()
    now = int(time.time())
    sess = {k: v for k, v in sess.items() if isinstance(v, dict) and isinstance(v.get("t"), int) and now - v["t"] <= SESSION_TTL}
    sess[tok] = {"user": name, "t": now}
    save_json(SESS_F, sess)
    r = JSONResponse({"ok": True})
    # Via Funnel is de verbinding https, maar tailscaled praat met ons over http.
    secure = request.url.scheme == "https" or bool(request.headers.get("tailscale-funnel-request"))
    r.set_cookie(COOKIE, tok, max_age=SESSION_TTL, httponly=True, samesite="lax", secure=secure)
    return r


@app.post("/api/logout")
def logout(request: Request):
    tok = request.cookies.get(COOKIE)
    sess = load_sessions()
    if tok in sess:
        del sess[tok]
        save_json(SESS_F, sess)
    r = JSONResponse({"ok": True})
    r.delete_cookie(COOKIE)
    return r


@app.get("/api/me")
def me(request: Request):
    name = current_user(request)
    return {"name": name, "admin": is_admin(name), "accounts": bool(users())}


@app.post("/api/password")
async def change_own_password(request: Request):
    name = current_user(request)
    if not name:
        raise HTTPException(401)
    b = await request.json()
    us = users()
    if not check_pw(str(b.get("old", "")), us[name]["pw"]):
        raise HTTPException(400, "Huidig wachtwoord klopt niet")
    new = str(b.get("new", ""))
    if len(new) < MIN_PW:
        raise HTTPException(400, f"Kies minstens {MIN_PW} tekens")
    us[name]["pw"] = hash_pw(new)
    save_json(USERS_F, us)
    # Trek alle bestaande sessies in, ook die van andere apparaten.
    sess = {k: v for k, v in load_sessions().items() if isinstance(v, dict) and v.get("user") != name}
    save_json(SESS_F, sess)
    response = JSONResponse({"ok": True, "reauthenticate": True})
    response.delete_cookie(COOKIE)
    return response


def revoke_sessions(name: str) -> None:
    """Trek alle sessies van deze gebruiker in (ook als later iemand met dezelfde naam komt)."""
    sess = load_sessions()
    keep = {k: v for k, v in sess.items() if isinstance(v, dict) and v.get("user") != name}
    if keep != sess:
        save_json(SESS_F, keep)


def delete_blocked(us: dict, name: str) -> str:
    """Zonder accounts is de app open; zonder beheerder kan niemand accounts beheren."""
    if len(us) <= 1:
        return "Het laatste account kan niet weg: dan is de app voor iedereen open"
    if us.get(name, {}).get("admin") and sum(1 for u in us.values() if u.get("admin")) <= 1:
        return "De laatste beheerder kan niet weg"
    return ""


def require_admin(request: Request) -> str:
    name = current_user(request)
    if not is_admin(name):
        raise HTTPException(403, "Alleen voor de beheerder")
    return name


@app.get("/api/users")
def list_users(request: Request):
    require_admin(request)
    return [{"name": n, "admin": bool(u.get("admin"))} for n, u in sorted(users().items())]


@app.post("/api/users")
async def add_user(request: Request):
    require_admin(request)
    b = await request.json()
    name = safe(str(b.get("name", "")))
    pw = str(b.get("password", ""))
    if name == "default" or len(pw) < MIN_PW:
        raise HTTPException(400, f"Geef een naam en een wachtwoord van minstens {MIN_PW} tekens")
    us = users()
    if name in us:
        raise HTTPException(400, "Die naam bestaat al")
    us[name] = {"pw": hash_pw(pw), "admin": bool(b.get("admin"))}
    save_json(USERS_F, us)
    return {"ok": True, "name": name}


@app.post("/api/users/{name}/password")
async def reset_password(name: str, request: Request):
    require_admin(request)
    b = await request.json()
    pw = str(b.get("password", ""))
    us = users()
    if name not in us or len(pw) < MIN_PW:
        raise HTTPException(400, f"Onbekende gebruiker of te kort wachtwoord (minstens {MIN_PW} tekens)")
    us[name]["pw"] = hash_pw(pw)
    save_json(USERS_F, us)
    revoke_sessions(name)
    return {"ok": True}


@app.delete("/api/users/{name}")
def delete_user(name: str, request: Request):
    me_ = require_admin(request)
    us = users()
    if name == me_ or name not in us:
        raise HTTPException(400, "Kan deze gebruiker niet verwijderen")
    reason = delete_blocked(us, name)
    if reason:
        raise HTTPException(400, reason)
    del us[name]
    save_json(USERS_F, us)
    revoke_sessions(name)
    return {"ok": True}


# ---------- voortgang ----------
def progress_owner(request: Request, user: str, write: bool) -> str:
    if not users():
        return safe(user)  # nog geen accounts: open gebruik met ?profiel=
    name = current_user(request)
    if write:
        return name  # je schrijft altijd alleen je eigen voortgang
    if safe(user) == name or is_admin(name):
        return safe(user)
    raise HTTPException(403)


def progress_etag(f: pathlib.Path) -> str:
    """Versie van een voortgangsbestand: hash van de inhoud. "0" = er is nog geen bestand."""
    if not f.exists():
        return '"0"'
    return '"' + hashlib.sha256(f.read_bytes()).hexdigest()[:32] + '"'


@app.get("/api/progress/{user}")
def get_progress(user: str, request: Request):
    f = PROG / f"{progress_owner(request, user, False)}.json"
    body = json.loads(f.read_text()) if f.exists() else None
    return JSONResponse(body, headers={"ETag": progress_etag(f), "Cache-Control": "no-store"})


@app.put("/api/progress/{user}")
async def put_progress(user: str, request: Request):
    body = await request.body()
    if len(body) > 5_000_000:
        raise HTTPException(413)
    try:
        value = json.loads(body)
    except json.JSONDecodeError:
        raise HTTPException(400, "Ongeldige JSON")
    if not isinstance(value, dict):
        raise HTTPException(400, "Voortgang moet een JSON-object zijn")
    f = PROG / f"{progress_owner(request, user, True)}.json"
    # Versiecontrole: alleen opslaan als de app de laatste versie kende. Anders zou een ander
    # apparaat (of een oud tabblad) stilzwijgend nieuwere voortgang overschrijven.
    want = request.headers.get("if-match")
    have = progress_etag(f)
    if want is None and f.exists():
        raise HTTPException(428, "Versie ontbreekt (If-Match); herlaad de app")
    if want is not None and want != have:
        return JSONResponse({"detail": "Voortgang is intussen op een ander apparaat gewijzigd"}, status_code=409,
                            headers={"ETag": have})
    tmp = f.with_suffix(".tmp")
    tmp.write_bytes(body)
    os.chmod(tmp, 0o600)
    tmp.replace(f)
    return JSONResponse({"ok": True}, headers={"ETag": progress_etag(f)})


@app.get("/api/progress-all")
def progress_all(request: Request):
    if users():
        require_admin(request)
    out = {}
    for f in sorted(PROG.glob("*.json")):
        out[f.stem] = load_json(f, None)
    return out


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
    if text in RETIRED_TTS_TEXT:
        raise HTTPException(410, "Deze oude cursusvorm is uitgefaseerd.")
    if DARIJA_VOICE == "habibi":
        ef = echt_file(text)
        if ef.exists():
            return FileResponse(ef, media_type="audio/mpeg", headers={"Cache-Control": "public, max-age=86400"})
        hf = habibi_file(text)
        if hf.exists():
            return FileResponse(hf, media_type="audio/mpeg", headers={"Cache-Control": "public, max-age=86400"})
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
    # korter cachen: zodra Habibi deze zin heeft gemaakt, moet de browser die versie ophalen
    return FileResponse(f, media_type="audio/mpeg", headers={"Cache-Control": "public, max-age=86400"})


MELD_F = DATA / "meldingen.json"
# Optioneel: elke melding ook als GitHub-issue, zodat Claude die kan lezen bij het onderhoud.
# Token: fine-grained, alleen deze repo, alleen "Issues: read and write". Zet in /opt/darija/.env.
GH_TOKEN = os.getenv("GITHUB_TOKEN", "").strip()
GH_REPO = os.getenv("GITHUB_REPO", "DarthKeizer/darija-daily").strip()
GH_TAKEN: set = set()


async def gh_api(method: str, path: str, body: dict, pogingen: int = 3):
    """GitHub-aanroep; bij een verbroken verbinding nog twee keer proberen."""
    for poging in range(pogingen):
        try:
            async with httpx.AsyncClient(timeout=15) as c:
                r = await c.request(method, f"https://api.github.com/repos/{GH_REPO}{path}", json=body, headers={
                    "Authorization": f"Bearer {GH_TOKEN}", "Accept": "application/vnd.github+json"})
            r.raise_for_status()
            return r.json()
        except httpx.TransportError:
            if poging == pogingen - 1:
                raise
            await asyncio.sleep(2 * (poging + 1))


async def melding_naar_github(m: dict) -> None:
    """Maak een issue voor de melding (zonder naam van de melder: de repo is openbaar)."""
    if not GH_TOKEN:
        return
    regels = [f"**Soort:** {m['soort']}" + (f" ({m['audio']})" if m.get("audio") else ""),
              f"**Item:** `{m['key']}`", f"**Darija:** {m['lat']} · {m['ar']}", f"**Nederlands:** {m['nl']}",
              f"**Vraag:** {m['vraag']}"]
    if m.get("opties"):
        regels.append(f"**Opties:** {m['opties']}")
    if m.get("uitleg"):
        regels.append(f"**Toelichting:** {m['uitleg']}")
    regels.append(f"\n_Melding #{m['id']} uit de app ({m['t']})._")
    try:
        issue = {"title": f"Melding: {m['soort']} · {m['lat'] or m['key']}"[:120], "body": "\n".join(regels)}
        try:
            r = await gh_api("POST", "/issues", {**issue, "labels": ["melding", m["soort"]]})
        except httpx.HTTPStatusError:
            r = await gh_api("POST", "/issues", issue)  # labels mogen niet met deze sleutel: zonder
        lijst = load_json(MELD_F, [])
        for x in lijst if isinstance(lijst, list) else []:
            if isinstance(x, dict) and x.get("id") == m["id"]:
                x["issue"] = r.get("number")
        save_json(MELD_F, lijst)
    except Exception as e:  # noqa: BLE001 - melding blijft lokaal bewaard
        print("GitHub-issue maken mislukt:", e)
MELD_SOORTEN = {"audio", "vertaling", "spelling", "plaatje", "opties", "anders"}
MELD_VELDEN = ("key", "ar", "lat", "nl", "vraag", "opties")


def audio_weg(ar: str) -> str:
    """Foute audio van een zin weghalen: Habibi opnieuw laten maken, een foute echte opname wegzetten (.fout)."""
    text = ar.replace("…", "").strip()
    if text and echt_file(text).exists():
        # doda_echt zet een .fout-opname niet terug; daarna speelt Habibi of Mouna
        ef = echt_file(text)
        ef.replace(ef.with_suffix(".mp3.fout"))
        return "echte opname weggezet"
    if text and habibi_file(text).exists():
        habibi_file(text).unlink(missing_ok=True)
        return "opnieuw"
    return "geen habibi-bestand"


@app.post("/api/melding")
async def melding(request: Request):
    """Een gebruiker meldt wat er mis is met een oefening (audio, vertaling, ...). Komt in meldingen.json;
    de beheerder ziet de lijst op voortgang.html. Bij audio gaat het Habibi-bestand weg: tot de nachtrun het
    opnieuw maakt, speelt Mouna. Echte opnames (audio-echt) blijven staan."""
    try:
        body = await request.json()
    except ValueError:
        raise HTTPException(400)
    if not isinstance(body, dict) or body.get("soort") not in MELD_SOORTEN:
        raise HTTPException(400, "onbekende soort")
    m = {k: str(body.get(k) or "")[:300] for k in MELD_VELDEN}
    m.update(soort=body["soort"], uitleg=str(body.get("uitleg") or "")[:500].strip(),
             wie=current_user(request) or "-", t=time.strftime("%Y-%m-%d %H:%M"), status="open")
    if m["soort"] == "audio":
        m["audio"] = audio_weg(m["ar"])
    lijst = load_json(MELD_F, [])
    if not isinstance(lijst, list):
        lijst = []
    m["id"] = max((x.get("id", 0) for x in lijst if isinstance(x, dict)), default=0) + 1
    lijst = (lijst + [m])[-1000:]
    save_json(MELD_F, lijst)
    if GH_TOKEN:
        task = asyncio.create_task(melding_naar_github(m))
        GH_TAKEN.add(task)
        task.add_done_callback(GH_TAKEN.discard)
    return {"ok": True, "id": m["id"], "audio": m.get("audio", "")}


@app.get("/api/meldingen")
def meldingen(request: Request):
    require_admin(request)
    lijst = load_json(MELD_F, [])
    return lijst if isinstance(lijst, list) else []


@app.post("/api/meldingen/{mid}/nogfout")
async def melding_nog_fout(mid: int, request: Request):
    """Na controle nog fout: dezelfde melding blijft open (geen dubbele), bij de stem opnieuw weghalen."""
    require_admin(request)
    lijst = load_json(MELD_F, [])
    for x in lijst if isinstance(lijst, list) else []:
        if isinstance(x, dict) and x.get("id") == mid:
            x["status"] = "open"
            x["nogfout"] = x.get("nogfout", 0) + 1
            if x.get("soort") == "audio":
                x["audio"] = audio_weg(x.get("ar", ""))
            save_json(MELD_F, lijst)
            if GH_TOKEN and x.get("issue"):
                try:
                    await gh_api("PATCH", f"/issues/{x['issue']}", {"state": "open"})
                except Exception as e:  # noqa: BLE001
                    print("GitHub-issue bijwerken mislukt:", e)
            return x
    raise HTTPException(404)


@app.post("/api/meldingen/{mid}/klaar")
async def melding_klaar(mid: int, request: Request):
    require_admin(request)
    lijst = load_json(MELD_F, [])
    for x in lijst if isinstance(lijst, list) else []:
        if isinstance(x, dict) and x.get("id") == mid:
            x["status"] = "klaar" if x.get("status") != "klaar" else "open"
            save_json(MELD_F, lijst)
            if GH_TOKEN and x.get("issue"):
                try:
                    await gh_api("PATCH", f"/issues/{x['issue']}", {"state": "closed" if x["status"] == "klaar" else "open"})
                except Exception as e:  # noqa: BLE001
                    print("GitHub-issue bijwerken mislukt:", e)
            return x
    raise HTTPException(404)


@app.post("/api/tts-check")
async def tts_check(request: Request):
    """Test de stem met een aparte token; loopback-IP is geen betrouwbare auth achter een proxy."""
    if not TTS_CHECK_TOKEN:
        raise HTTPException(503, "TTS-checktoken is niet ingesteld")
    if not valid_tts_check_token(request):
        raise HTTPException(403)
    provider = "edge" if use_edge() else ("azure" if use_azure() else "openrouter")
    try:
        if use_edge():
            data = await synth_edge("السلام عليكم")
        elif use_azure():
            data = await synth("السلام عليكم")
        else:
            data = await synth_openrouter("السلام عليكم")
        ok, err = len(data) > 1000, ""
    except Exception as e:
        ok, err = False, str(e)[:300]
    st = {"ok": ok, "provider": provider, "checked": time.strftime("%Y-%m-%d %H:%M"), "error": err}
    save_json(STATUS_F, st)
    return st


async def chat_gemini(c: httpx.AsyncClient, prompt: str) -> str | None:
    """Probeer de Gemini-modellen op volgorde. Geeft None als geen enkel lukt (quotum op, storing)."""
    for m in GEMINI_MODELS:
        try:
            r = await c.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                headers={"x-goog-api-key": GEMINI_KEY},
                json={"contents": [{"role": "user", "parts": [{"text": prompt}]}],
                      "generationConfig": {"maxOutputTokens": 2000}},
            )
            if r.status_code >= 400:
                print(f"Gemini {m}: {r.status_code} {r.text[:200]}", flush=True)
                continue
            parts = r.json()["candidates"][0]["content"]["parts"]
            text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
            if text.strip():
                return text
        except Exception as e:
            print(f"Gemini {m}: {e}", flush=True)
    return None


@app.post("/api/chat")
async def chat(request: Request):
    has_or = OR_KEY != "" and OR_MODEL.endswith(":free")
    if not GEMINI_KEY and not has_or:
        raise HTTPException(503, "Geen bruikbare gratis chatprovider ingesteld. OpenRouter-modellen moeten eindigen op :free.")
    body = await request.json()
    prompt = str(body.get("prompt", ""))[:20000]
    if not prompt:
        raise HTTPException(400)
    async with httpx.AsyncClient(timeout=90) as c:
        if GEMINI_KEY:
            text = await chat_gemini(c, prompt)
            if text:
                return {"text": text}
            if not has_or:
                raise HTTPException(429)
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
