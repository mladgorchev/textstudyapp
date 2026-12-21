#!/usr/bin/env bash
# Download the Tibetan–English dictionaries used for glosses (not stored in git:
# copyright stays with their authors; personal study use).
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
git clone --depth 1 https://github.com/christiansteinert/tibetan-dictionary.git "$tmp/td"
mkdir -p dictionaries
for d in 02-RangjungYeshe 08-IvesWaldo 43-84000Dict 01-Hopkins2015 07-JimValby 03-Berzin 26-Verbinator; do
  cp "$tmp/td/_input/dictionaries/public/$d" dictionaries/
done
rm -rf "$tmp"
# botok (word segmenter) data pack
mkdir -p ~/Documents/pybo/dialect_packs
if [ ! -d ~/Documents/pybo/dialect_packs/general ]; then
  git clone --depth 1 https://github.com/Esukhia/botok-data.git "$tmp/bd" 2>/dev/null || true
  cp -r "$tmp/bd/dialect_packs/general" ~/Documents/pybo/dialect_packs/ && rm -rf "$tmp/bd"
fi
