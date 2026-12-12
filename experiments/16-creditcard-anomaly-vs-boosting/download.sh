#!/usr/bin/env bash
# Fetch "Credit Card Fraud Detection" (Kaggle, Database: Open Database, Contents: Database Contents) into $AIDK_DATA (default ./data). Not committed.
set -euo pipefail
cd "$(dirname "$0")"; D="${AIDK_DATA:-data}"; mkdir -p "$D"
curl -fsSL -o "$D/raw.zip" "https://www.kaggle.com/api/v1/datasets/download/mlg-ulb/creditcardfraud"
# The zip is untrusted: refuse absolute or escaping paths, extract only the named members (all if none).
python3 -I - "$D/raw.zip" "$D"  <<'PY'
import os, sys, zipfile
z = zipfile.ZipFile(sys.argv[1]); d = os.path.realpath(sys.argv[2]); keep = sys.argv[3:]
names = [n for n in z.namelist() if not keep or n in keep]
for n in names:
    if not os.path.realpath(os.path.join(d, n)).startswith(d + os.sep): sys.exit(f"unsafe path in zip: {n}")
z.extractall(d, members=names)
PY
rm "$D/raw.zip"; ls -l "$D"
