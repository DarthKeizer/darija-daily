#!/usr/bin/env bash
# Echte Marokkaanse opnames uit atlasia/DODa-audio-dataset gebruiken waar een cursuszin precies voorkomt.
# Gebruik: sudo bash /opt/darija-src/tools/doda_echt.sh
set -euo pipefail
V=/opt/darija-habibi
export HF_HOME="$V/hf"
if [ ! -s "$HF_HOME/token" ]; then
  echo "== Inloggen bij Hugging Face (plak je Read-token; het blijft alleen op deze server)"
  "$V/venv/bin/hf" auth login || "$V/venv/bin/huggingface-cli" login
fi
echo "== Dataset doorzoeken (eerste keer downloaden duurt even)"
WEB_DIR=/opt/darija/app/web nice -n 15 ionice -c3 "$V/venv/bin/python" -u "$(dirname "$0")/doda_echt.py"
