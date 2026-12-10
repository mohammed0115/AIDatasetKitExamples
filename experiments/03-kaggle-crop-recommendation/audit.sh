#!/usr/bin/env bash
# Dataset audit with the crop label as the target.
set -euo pipefail; cd "$(dirname "$0")"; D="${AIDK_DATA:-data}"; O="$D/../out"
aidatasetkit audit "$D/Crop_recommendation.csv" --target label --task classification --model random_forest \
  --output "$O/audit" --fail-on never
