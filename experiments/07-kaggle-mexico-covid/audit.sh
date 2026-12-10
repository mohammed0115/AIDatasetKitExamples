#!/usr/bin/env bash
# Dataset audit with a derived target died = DATE_DIED != "9999-99-99". DATE_DIED is left in on purpose:
# it is the source of the target. The full file (1,048,575 x 22) is first shown against the default
# 10,000,000-cell limit; the audit itself runs on the same deterministic 200,000-row sample as run.py.
set -euo pipefail; cd "$(dirname "$0")"; D="${AIDK_DATA:-data}"; O="$D/../out"
aidatasetkit audit "$D/Covid Data.csv" --output "$O/audit-full" --fail-on never || echo "refused with exit $?"
python - "$D" <<'PY'
import sys, pandas as pd
d = sys.argv[1]; f = pd.read_csv(f"{d}/Covid Data.csv").sample(n=200_000, random_state=0)
f.assign(died=(f.DATE_DIED != "9999-99-99").map({True: "yes", False: "no"})).to_csv(f"{d}/covid_sample_with_target.csv", index=False)
PY
aidatasetkit audit "$D/covid_sample_with_target.csv" --target died --task classification --output "$O/audit" --fail-on never
