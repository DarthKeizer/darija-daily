#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHON="${PYTHON:-python3}"

"$PYTHON" - <<'PY'
from pathlib import Path
for name in ("app/server.py", "tools/pregenerate.py", "tools/users.py", *map(str, sorted(Path("tests").glob("test_*.py")))):
    source = Path(name).read_text(encoding="utf-8")
    compile(source, name, "exec")
    print(f"Python syntax OK: {name}")
PY

if ! command -v node >/dev/null 2>&1; then
  echo "Node.js ontbreekt: JavaScript-tests overgeslagen. Gebruik de GitHub Actions-controle of installeer Node.js."
  exit 0
fi

bash -n install.sh update.sh tests/check.sh tools/backup.sh
"$PYTHON" -m unittest discover -s tests -p "test_*.py"
node tests/check_course.js
# App-tests in jsdom (voortgang, synchronisatie, uitloggen). Eenmalig: npm ci
if [ ! -d node_modules/jsdom ]; then
  echo "jsdom ontbreekt: draai eerst 'npm ci' (alleen nodig voor de tests)." >&2
  exit 1
fi
node --test tests/app/test_*.js
for file in app/web/course*.js app/web/gesprek.js; do
  node --check "$file"
done
git diff --check origin/main...HEAD
echo "Alle lokale controles geslaagd."
