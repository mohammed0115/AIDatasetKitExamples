#!/usr/bin/env bash
# Dataset audit of the raw file plus one parsed column: price_aed = lower bound of "Approx Cost" (rows without a price dropped).
set -euo pipefail; cd "$(dirname "$0")"; D="${AIDK_DATA:-data}"; O="$D/../out"
python - "$D" <<'PY'
import sys, pandas as pd
d = sys.argv[1]; f = pd.read_csv(f"{d}/DriveArabia_All_uae.csv", keep_default_na=False, na_values=[""])
f["price_aed"] = pd.to_numeric(f["Approx Cost"].str.extract(r"^AED ([\d,]+)")[0].str.replace(",", ""), errors="coerce")
f[f.price_aed.notna()].to_csv(f"{d}/uae_with_price.csv", index=False)
PY
aidatasetkit audit "$D/uae_with_price.csv" --target price_aed --task regression --output "$O/audit" --fail-on never
