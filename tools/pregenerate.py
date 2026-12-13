#!/usr/bin/env python3
"""Maak alvast de Marokkaanse audio voor alle woorden van de cursus.

Gebruik:  python3 pregenerate.py [http://localhost:8095]
Bestanden die al bestaan worden overgeslagen, dus je kunt dit gerust opnieuw draaien.
"""
import base64
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8095"
WEB = pathlib.Path(__file__).resolve().parent.parent / "app" / "web"
PW = os.getenv("APP_PASSWORD", "")


def env_value(name: str) -> str:
    """Lees een waarde uit de omgeving of anders uit /opt/darija/.env (naast app/ en tools/)."""
    if os.getenv(name):
        return os.getenv(name, "").strip()
    env = pathlib.Path(__file__).resolve().parent.parent / ".env"
    try:
        for line in env.read_text(encoding="utf-8").splitlines():
            if line.startswith(name + "="):
                return line.split("=", 1)[1].strip()
    except OSError:
        pass
    return ""


# Met accounts mag alleen de servertoken audio laten maken zonder in te loggen.
TOKEN = env_value("TTS_CHECK_TOKEN")
PW = PW or env_value("APP_PASSWORD")

item = re.compile(r'\["((?:[^"\\]|\\.)*)","((?:[^"\\]|\\.)*)","((?:[^"\\]|\\.)*)"\]')
RETIRED_TTS_TEXT: set[str] = set()  # Arabische teksten die nooit (meer) audio krijgen
texts = []
for f in sorted(WEB.glob("course*.js")):
    for ar, _lat, _nl in item.findall(f.read_text(encoding="utf-8")):
        t = ar.replace("…", "").strip()
        if t and t not in RETIRED_TTS_TEXT and t not in texts:
            texts.append(t)

print(f"{len(texts)} zinnen gevonden")
headers = {}
if TOKEN:
    headers["Authorization"] = "Bearer " + TOKEN
elif PW:
    headers["Authorization"] = "Basic " + base64.b64encode(f"darija:{PW}".encode()).decode()

done = fail = 0
for i, t in enumerate(texts, 1):
    url = f"{BASE}/api/tts?t={urllib.parse.quote(t)}"
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=40) as r:
                r.read()
            done += 1
            break
        except urllib.error.HTTPError as e:
            if e.code in (429, 502) and attempt < 2:
                time.sleep(5 * (attempt + 1))
                continue
            print(f"  fout bij '{t}': {e.code}")
            fail += 1
            break
        except Exception as e:
            print(f"  fout bij '{t}': {e}")
            fail += 1
            break
    if i % 100 == 0:
        print(f"  {i}/{len(texts)}")
    time.sleep(0.15)

print(f"Klaar: {done} gelukt, {fail} mislukt")
