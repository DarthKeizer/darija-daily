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
# tools/backup.sh controleert het archief vóór het opruimen; een fout wordt getoond en
# laat de update aan het eind als mislukt eindigen (de stemtest draait gewoon door).
BACKUP_OK=1
./tools/backup.sh /var/lib/darija /var/lib/darija/backups || { BACKUP_OK=0; echo "BACK-UP MISLUKT (zie melding hierboven)" >&2; }
echo "== Stem testen"
# wekelijks testen of de stem nog werkt (resultaat staat op de Voortgang-pagina)
sleep 5
TOKEN=$(sed -n 's/^TTS_CHECK_TOKEN=//p' /opt/darija/.env | tail -n 1)
if [ -n "$TOKEN" ]; then
  curl --fail --silent --show-error -X POST -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8095/api/tts-check && echo || echo "TTS-controle mislukt" >&2
else
  echo "TTS-checktoken ontbreekt in /opt/darija/.env; controle overgeslagen" >&2
fi
if [ "$BACKUP_OK" != 1 ]; then
  echo "== Klaar, maar de back-up is mislukt" >&2
  exit 1
fi
echo "== Alles klaar"
