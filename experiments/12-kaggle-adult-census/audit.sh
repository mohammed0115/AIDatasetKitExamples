#!/usr/bin/env bash
# Dataset audit with income as the target ("?" marks unknown values in three columns).
set -euo pipefail; cd "$(dirname "$0")"; D="${AIDK_DATA:-data}"; O="$D/../out"
aidatasetkit audit "$D/adult.csv" --target income --task classification --output "$O/audit" --fail-on never
