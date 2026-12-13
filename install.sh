#!/usr/bin/env bash
# Installeert of werkt Darija daily bij op Debian.
# Gebruik: sudo ./install.sh   (opnieuw draaien = bijwerken; .env en voortgang blijven bewaard)
# Aanrader: installeer vanuit git, dan werkt hij zichzelf elke week bij:
#   sudo git clone https://github.com/DarthKeizer/darija-daily /opt/darija-src && sudo /opt/darija-src/install.sh
set -euo pipefail

if [ "$(id -u)" -ne 0 ]; then echo "Draai dit met sudo: sudo ./install.sh"; exit 1; fi

SRC="$(cd "$(dirname "$0")" && pwd)"
DEST=/opt/darija
DATA=/var/lib/darija
PORT="${PORT:-8095}"

echo "== Pakketten"
apt-get update -qq
apt-get install -y -qq python3 python3-venv curl >/dev/null

echo "== Gebruiker en mappen"
id darija >/dev/null 2>&1 || useradd --system --home "$DATA" --shell /usr/sbin/nologin darija
mkdir -p "$DEST" "$DATA"
chown -R darija:darija "$DATA"

echo "== Bestanden kopiëren"
rm -rf "$DEST/app" "$DEST/tools"
cp -r "$SRC/app" "$SRC/tools" "$DEST/"
[ -f "$DEST/.env" ] || cp "$SRC/.env.example" "$DEST/.env"
# Unieke geheime token voor de wekelijkse healthcheck (ook veilig achter een reverse proxy).
if ! grep -q '^TTS_CHECK_TOKEN=..*' "$DEST/.env"; then
  TOKEN=$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')
  if grep -q '^TTS_CHECK_TOKEN=' "$DEST/.env"; then
    sed -i "s|^TTS_CHECK_TOKEN=.*|TTS_CHECK_TOKEN=$TOKEN|" "$DEST/.env"
  else
    printf '\nTTS_CHECK_TOKEN=%s\n' "$TOKEN" >> "$DEST/.env"
  fi
fi
chown root:darija "$DEST/.env"; chmod 640 "$DEST/.env"

echo "== Python-omgeving"
[ -d "$DEST/venv" ] || python3 -m venv "$DEST/venv"
"$DEST/venv/bin/pip" install -q --upgrade pip
"$DEST/venv/bin/pip" install -q "fastapi==0.115.6" "uvicorn==0.34.0" "httpx==0.28.1" "edge-tts==7.4.2"

echo "== Commando darija-users"
cat > /usr/local/bin/darija-users <<EOF
#!/bin/sh
exec sudo -u darija env DATA_DIR=$DATA $DEST/venv/bin/python $DEST/tools/users.py "\$@"
EOF
chmod 755 /usr/local/bin/darija-users

echo "== Systemd-service"
cat > /etc/systemd/system/darija.service <<EOF
[Unit]
Description=Darija daily
After=network-online.target
Wants=network-online.target

[Service]
User=darija
Group=darija
WorkingDirectory=$DEST/app
EnvironmentFile=$DEST/.env
Environment=DATA_DIR=$DATA
ExecStart=$DEST/venv/bin/uvicorn server:app --host 0.0.0.0 --port $PORT
Restart=on-failure
NoNewPrivileges=true
ProtectSystem=strict
ReadWritePaths=$DATA
ProtectHome=true
PrivateTmp=true
UMask=0077

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable --now darija >/dev/null
systemctl restart darija

# Automatische maandelijkse updates als dit een git-checkout is
if [ -d "$SRC/.git" ]; then
  echo "== Maandelijkse automatische update"
  cat > /etc/systemd/system/darija-update.service <<EOF
[Unit]
Description=Darija daily bijwerken via git
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
ExecStart=$SRC/update.sh
EOF
  cat > /etc/systemd/system/darija-update.timer <<EOF
[Unit]
Description=Darija daily elke week op updates controleren

[Timer]
OnCalendar=weekly
RandomizedDelaySec=6h
Persistent=true

[Install]
WantedBy=timers.target
EOF
  systemctl daemon-reload
  systemctl enable --now darija-update.timer >/dev/null
fi

sleep 2
if systemctl is-active --quiet darija; then
  IP=$(hostname -I | awk '{print $1}')
  echo
  echo "Klaar. Open http://$IP:$PORT"
  grep -q '^OPENROUTER_API_KEY=.\+' "$DEST/.env" || echo "Let op: vul je sleutels nog in: sudo nano $DEST/.env  en daarna: sudo systemctl restart darija"
else
  echo "De service draait niet. Kijk naar: sudo journalctl -u darija -n 50"
fi
