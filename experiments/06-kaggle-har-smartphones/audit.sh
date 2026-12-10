#!/usr/bin/env bash
# Dataset audit. The published CSV repeats 42 header names: the first call shows the refusal,
# the second audits a copy written by pandas (repeated names become name.1, name.2).
set -euo pipefail; cd "$(dirname "$0")"; D="${AIDK_DATA:-data}"; O="$D/../out"
aidatasetkit audit "$D/train.csv" --target Activity --task classification --output "$O/audit-raw" --fail-on never || echo "refused with exit $?"
python - "$D" <<'PY'
import sys, pandas as pd
d = sys.argv[1]
pd.concat([pd.read_csv(f"{d}/train.csv"), pd.read_csv(f"{d}/test.csv")], ignore_index=True).to_csv(f"{d}/har_all.csv", index=False)
PY
# The combined file is 67.6 MB, just above the 64 MiB default input limit.
aidatasetkit audit "$D/har_all.csv" --target Activity --task classification --max-input-bytes 100000000 \
  --output "$O/audit" --fail-on never
