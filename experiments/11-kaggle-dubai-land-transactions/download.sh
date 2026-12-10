#!/usr/bin/env bash
# Fetch "Dubai Real Estate Transactions Dataset" (Kaggle, CC0; Dubai Land Department open data)
# into $AIDK_DATA (default ./data). Not committed.
# The full CSV is ~640 MB, so it is streamed out of the zip and only a deterministic subset is kept:
# sales ("trans_group_en" == "Sales") registered in 2023 (dd-mm-yyyy dates). Nothing else is written.
set -euo pipefail
cd "$(dirname "$0")"; D="${AIDK_DATA:-data}"; mkdir -p "$D"
curl -fsSL -o "$D/raw.zip" "https://www.kaggle.com/api/v1/datasets/download/alexefimik/dubai-real-estate-transactions-dataset"
python3 -I - "$D/raw.zip" "$D/sales_2023.csv" <<'PY'
import csv, io, sys, zipfile
z = zipfile.ZipFile(sys.argv[1])
assert z.namelist() == ["Transactions.csv"], z.namelist()   # untrusted zip: expect exactly one member
with z.open("Transactions.csv") as raw, open(sys.argv[2], "w", newline="", encoding="utf-8") as out:
    rows = csv.reader(io.TextIOWrapper(raw, encoding="utf-8", newline=""))
    header = next(rows); w = csv.writer(out); w.writerow(header)
    g, d = header.index("trans_group_en"), header.index("instance_date")
    kept = seen = 0
    for r in rows:
        seen += 1
        if r[g] == "Sales" and r[d].endswith("-2023"):
            w.writerow(r); kept += 1
print(f"kept {kept} of {seen} rows")
PY
rm "$D/raw.zip"; ls -l "$D"
