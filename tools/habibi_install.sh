#!/usr/bin/env bash
# Maakt Habibi-TTS de vaste stem: installeert de stem en een nachtelijke taak die alle zinnen maakt.
# Mouna blijft de reserve voor zinnen die nog niet klaar zijn en voor de chat.
# Gebruik: sudo -v; daarna sudo bash /opt/darija-src/tools/habibi_install.sh
set -euo pipefail
SRC="$(cd "$(dirname "$0")/.." && pwd)"
bash "$SRC/tools/habibi_setup.sh"
echo "== Nachtelijke taak"
cat > /etc/systemd/system/darija-habibi.service <<UNIT
[Unit]
Description=Darija daily: cursuszinnen maken met de Habibi-stem
After=network-online.target darija.service

[Service]
Type=oneshot
Environment=HF_HOME=/opt/darija-habibi/hf
Environment=SPEED=0.7
Environment=NFE=32
Environment=MAX_HOURS=5
Environment=WEB_DIR=/opt/darija/app/web
Nice=15
IOSchedulingClass=idle
CPUWeight=20
ExecStart=/opt/darija-habibi/venv/bin/python -u $SRC/tools/habibi_gen.py
UNIT
cat > /etc/systemd/system/darija-habibi.timer <<'UNIT'
[Unit]
Description=Darija daily: elke nacht verder met de Habibi-stem

[Timer]
OnCalendar=*-*-* 01:15
Persistent=false

[Install]
WantedBy=timers.target
UNIT
systemctl daemon-reload
systemctl enable --now darija-habibi.timer >/dev/null
systemctl restart darija
echo "== Vannacht om 01:15 begint hij (elke nacht max. 5 uur, tot alles klaar is)."
echo "   Nu al starten kan ook: sudo systemctl start --no-block darija-habibi"
echo "   Voortgang: journalctl -u darija-habibi -f   (Ctrl+C stopt alleen het meekijken)"
echo "   Terug naar alleen Mouna: zet DARIJA_VOICE=mouna in /opt/darija/.env en sudo systemctl restart darija"
echo "DONE"
