#!/usr/bin/env bash
# Proef met de Darija-stem Habibi-TTS. Installeert alles apart in /opt/darija-habibi
# (raakt de app en Mouna niet aan) en maakt een luisterpagina op /proef/.
# Gebruik: sudo bash /opt/darija-src/tools/habibi_proef.sh
set -euo pipefail
V=/opt/darija-habibi
OUT=/opt/darija/app/web/proef
rmdir /opt/darija/web/proef /opt/darija/web 2>/dev/null || true
echo "== Pakketten"
apt-get install -y -qq git python3-venv ffmpeg >/dev/null
if [ ! -f "$V/.klaar" ]; then
echo "== Python-omgeving voor de stem (eenmalig, paar minuten)"
[ -x "$V/venv/bin/python" ] || python3 -m venv "$V/venv"
"$V/venv/bin/pip" install -q --upgrade pip
if command -v nvidia-smi >/dev/null && nvidia-smi >/dev/null 2>&1; then
  echo "   NVIDIA-kaart gevonden: versie met GPU"
  "$V/venv/bin/pip" install -q torch torchaudio
else
  echo "   Geen werkende NVIDIA-kaart: versie voor de processor"
  "$V/venv/bin/pip" install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu
fi
"$V/venv/bin/pip" install -q "git+https://github.com/SWivid/F5-TTS.git" soundfile huggingface_hub vocos accelerate safetensors pyarrow
if [ ! -e /dev/nvidia0 ]; then
  # F5-TTS trekt een GPU-versie van torchcodec mee (zoekt libnvrtc); zet torch/torchaudio/torchcodec samen op de cpu-versie
  "$V/venv/bin/pip" install -q --force-reinstall --no-deps torch torchaudio torchcodec --index-url https://download.pytorch.org/whl/cpu
fi
"$V/venv/bin/python" -c "import torch, torchaudio, torchcodec.decoders; print('   torch', torch.__version__, '| torchcodec ok')"
touch "$V/.klaar"
else
  echo "== Stem al geïnstalleerd"
fi
echo "== Zinnen maken"
mkdir -p "$OUT"
SPEED="${SPEED:-0.8}" WEB_DIR=/opt/darija/app/web HF_HOME="$V/hf" nice -n 15 ionice -c3 "$V/venv/bin/python" -u "$(dirname "$0")/habibi_proef.py" "$OUT"
chmod -R a+rX "$OUT"
echo "== Klaar. Luister op http://192.168.178.100:8095/proef/"
