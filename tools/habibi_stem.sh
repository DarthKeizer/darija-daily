#!/usr/bin/env bash
# Kies opnieuw de voorbeeldstem voor Habibi uit de echte Marokkaanse opnames
# (atlasia/DODa-audio-dataset, afgeschermd: eerst toegang aanvragen op Hugging Face
# en eenmalig inloggen met een Read-token). Maakt daarna een nieuwe proefpagina.
# Gebruik: sudo bash /opt/darija-src/tools/habibi_stem.sh   (STEM=F1 voor een andere spreker)
set -euo pipefail
V=/opt/darija-habibi
export HF_HOME="$V/hf"
if [ ! -s "$HF_HOME/token" ]; then
  echo "== Inloggen bij Hugging Face (plak je Read-token; het blijft alleen op deze server)"
  "$V/venv/bin/hf" auth login || "$V/venv/bin/huggingface-cli" login
fi
rm -f "$V/stem.wav" "$V/stem.txt"
bash "$(dirname "$0")/habibi_proef.sh"
echo "== Voorbeeldstem: $(cat "$V/stem.txt" 2>/dev/null || echo 'niet gevonden, Mouna gebruikt')"
