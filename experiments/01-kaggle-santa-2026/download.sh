#!/usr/bin/env bash
# Fetch "Santa 2026: Puzzle Structure Atlas" (Kaggle, CC0) into ./data. Not committed.
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p data
curl -fsSL -o data/atlas.zip "https://www.kaggle.com/api/v1/datasets/download/pablodiegoo/santa-2026-puzzle-structure-atlas"
python3 -I -c "import zipfile;zipfile.ZipFile('data/atlas.zip').extractall('data')"
rm data/atlas.zip; ls -l data
