#!/usr/bin/env bash
# Dataset audit of the nine brand files concatenated as published (hyundi.csv names its tax column "tax(£)").
set -euo pipefail; cd "$(dirname "$0")"; D="${AIDK_DATA:-data}"; O="$D/../out"
python - "$D" <<'PY'
import sys, pandas as pd
d = sys.argv[1]; brands = ["audi", "bmw", "ford", "hyundi", "merc", "skoda", "toyota", "vauxhall", "vw"]
pd.concat([pd.read_csv(f"{d}/{b}.csv").assign(brand=b) for b in brands], ignore_index=True).to_csv(f"{d}/all_brands.csv", index=False)
PY
aidatasetkit audit "$D/all_brands.csv" --target price --task regression --model hist_gradient_boosting --output "$O/audit" --fail-on never
