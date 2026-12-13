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
  # alle audio nalopen alleen bij de automatische (nachtelijke) update via systemd, of met FULL=1;
  # bij een handmatige update niet: ontbrekende audio wordt ook gemaakt zodra iemand een zin afspeelt
  if [ -n "${INVOCATION_ID:-}" ] || [ "${FULL:-0}" = 1 ]; then
    echo "== Audio controleren (kan een paar minuten duren)"
    /usr/sbin/runuser -u darija -- /opt/darija/venv/bin/python -u /opt/darija/tools/pregenerate.py 2>&1 || echo "Audio maken gaf een fout (de app werkt wel)"
  else
    echo "== Audio: overgeslagen (gebeurt bij de automatische update 's nachts)"
  fi
else
  echo "Geen updates"
fi
echo "== Back-up maken"
# wekelijkse back-up van accounts en voortgang (zonder audio), de laatste 8 bewaren
B=/var/lib/darija/backups
mkdir -p "$B" && chmod 700 "$B"
tar -czf "$B/darija-$(date +%F).tar.gz" -C /var/lib/darija --exclude=./audio --exclude=./backups . 2>/dev/null || true
ls -1t "$B"/darija-*.tar.gz 2>/dev/null | tail -n +9 | xargs -r rm -f
echo "== Stem testen"
# wekelijks testen of de stem nog werkt (resultaat staat op de Voortgang-pagina)
sleep 5
TOKEN=$(sed -n 's/^TTS_CHECK_TOKEN=//p' /opt/darija/.env | tail -n 1)
if [ -n "$TOKEN" ]; then
  curl --fail --silent --show-error -X POST -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8095/api/tts-check && echo || echo "TTS-controle mislukt" >&2
else
  echo "TTS-checktoken ontbreekt in /opt/darija/.env; controle overgeslagen" >&2
fi
echo "== Alles klaar"
