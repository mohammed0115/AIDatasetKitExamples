#!/usr/bin/env bash
# Dataset audit of the 2023 sales subset with actual_worth as the target. The export writes missing values
# as the word "null"; the CLI has no option for extra missing-value markers, so the file is audited as published.
set -euo pipefail; cd "$(dirname "$0")"; D="${AIDK_DATA:-data}"; O="$D/../out"
aidatasetkit audit "$D/sales_2023.csv" --target actual_worth --task regression --output "$O/audit" --fail-on never
