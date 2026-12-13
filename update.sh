#!/usr/bin/env bash
# Haalt nieuwe lessen op uit GitHub en installeert ze als er iets veranderd is.
set -euo pipefail
cd "$(dirname "$0")"
OLD=$(git rev-parse HEAD)
git fetch -q origin
git merge --ff-only -q origin/main
NEW=$(git rev-parse HEAD)
if [ "$OLD" != "$NEW" ]; then
  echo "Nieuwe versie: $NEW"
  ./install.sh
  # nieuwe audio alvast maken (alleen wat nog ontbreekt)
  /usr/sbin/runuser -u darija -- /opt/darija/venv/bin/python /opt/darija/tools/pregenerate.py >/dev/null 2>&1 || true
else
  echo "Geen updates"
fi
# wekelijks testen of de stem nog werkt (resultaat staat op de Voortgang-pagina)
sleep 5
TOKEN=$(sed -n 's/^TTS_CHECK_TOKEN=//p' /opt/darija/.env | tail -n 1)
if [ -n "$TOKEN" ]; then
  curl --fail --silent --show-error -X POST -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8095/api/tts-check || echo "TTS-controle mislukt" >&2
else
  echo "TTS-checktoken ontbreekt in /opt/darija/.env; controle overgeslagen" >&2
fi
