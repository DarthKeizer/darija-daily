#!/usr/bin/env bash
# Back-up van accounts, sessies, voortgang en statusbestanden van Darija daily (zonder audio).
# Gebruik: tools/backup.sh [DATAMAP] [BACKUPMAP]   (standaard /var/lib/darija en /var/lib/darija/backups)
# De laatste KEEP (standaard 8) back-ups blijven bewaard. Oude back-ups worden pas opgeruimd
# als de nieuwe back-up gecontroleerd leesbaar is. Bij een fout: melding en exitcode 1.
# Audio (audio, audio-habibi, audio-echt) gaat niet mee en wordt niet aangeraakt.
set -euo pipefail
DATA="${1:-/var/lib/darija}"
B="${2:-$DATA/backups}"
KEEP="${KEEP:-8}"

mkdir -p "$B"
chmod 700 "$B"
NAME="$B/darija-$(date +%F).tar.gz"
TMP="$B/.darija-nieuw-$$.tar.gz"
trap 'rm -f "$TMP"' EXIT

rc=0
tar -czf "$TMP" -C "$DATA" \
  --exclude='./audio' --exclude='./audio-*' --exclude='./backups' --exclude='*.tmp' . || rc=$?
# 1 = een bestand veranderde tijdens het inpakken (voortgang wordt soms net opgeslagen):
# geen ramp, de controle hieronder beslist. 2 of hoger = echte fout.
if [ "$rc" -gt 1 ]; then
  echo "Back-up mislukt: tar gaf foutcode $rc. Oude back-ups zijn niet aangeraakt." >&2
  exit 1
fi

if ! LIST=$(tar -tzf "$TMP" 2>/dev/null); then
  echo "Back-up mislukt: het nieuwe archief is niet leesbaar. Oude back-ups zijn niet aangeraakt." >&2
  exit 1
fi
for must in users.json progress; do
  if [ -e "$DATA/$must" ] && ! grep -qE "^(\./)?$must/?$" <<<"$LIST"; then
    echo "Back-up mislukt: $must ontbreekt in het archief. Oude back-ups zijn niet aangeraakt." >&2
    exit 1
  fi
done
if grep -qE "^(\./)?audio" <<<"$LIST"; then
  echo "Back-up mislukt: er zit audio in het archief. Oude back-ups zijn niet aangeraakt." >&2
  exit 1
fi

chmod 600 "$TMP"
mv -f "$TMP" "$NAME"
trap - EXIT
ls -1t "$B"/darija-*.tar.gz 2>/dev/null | tail -n +"$((KEEP + 1))" | xargs -r rm -f
echo "Back-up gecontroleerd: $NAME ($(du -h "$NAME" | cut -f1))"
