#!/usr/bin/env bash
# Dataset audit of the full table with Class as the target. The CSV is 151 MB, above the 64 MiB default
# input limit, so the first call shows the refusal and the second raises the limit explicitly.
set -euo pipefail; cd "$(dirname "$0")"; D="${AIDK_DATA:-data}"; O="$D/../out"
aidatasetkit audit "$D/creditcard.csv" --target Class --task classification --output "$O/audit-default" --fail-on never || echo "refused with exit $?"
aidatasetkit audit "$D/creditcard.csv" --target Class --task classification --model hist_gradient_boosting \
  --max-input-bytes 200000000 --output "$O/audit" --fail-on never
