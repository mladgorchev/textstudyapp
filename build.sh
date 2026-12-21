#!/usr/bin/env bash
# Rebuild the deck and the site. Usage: ./build.sh
# Re-extracts the text only if the PDF is present in source/ (it is not in git);
# otherwise the committed data/pages.json is used.
set -euo pipefail
cd "$(dirname "$0")"
if [ -f source/kunzang_lamai_shelung.pdf ]; then python3 scripts/extract.py; fi
python3 scripts/build_vocab.py
python3 scripts/build_plan.py
python3 scripts/build_anki.py
python3 scripts/build_app.py
