#!/usr/bin/env bash
# Installeert de Darija-stem Habibi-TTS apart in /opt/darija-habibi (eigen venv en modelcache).
# Wordt gebruikt door habibi_proef.sh en habibi_install.sh. Veilig om opnieuw te draaien.
set -euo pipefail
V=/opt/darija-habibi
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
