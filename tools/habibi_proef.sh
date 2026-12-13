#!/usr/bin/env bash
# Proef met de Darija-stem Habibi-TTS. Installeert alles apart in /opt/darija-habibi
# (raakt de app en Mouna niet aan) en maakt een luisterpagina op /proef/.
# Gebruik: sudo bash /opt/darija-src/tools/habibi_proef.sh
set -euo pipefail
V=/opt/darija-habibi
OUT=/opt/darija/app/web/proef
rmdir /opt/darija/web/proef /opt/darija/web 2>/dev/null || true
bash "$(dirname "$0")/habibi_setup.sh"
echo "== Zinnen maken"
mkdir -p "$OUT"
SPEED="${SPEED:-0.8}" WEB_DIR=/opt/darija/app/web HF_HOME="$V/hf" nice -n 15 ionice -c3 "$V/venv/bin/python" -u "$(dirname "$0")/habibi_proef.py" "$OUT"
chmod -R a+rX "$OUT"
echo "== Klaar. Luister op http://192.168.178.100:8095/proef/"
