#!/usr/bin/env bash
# W10 re-run for A2: the audit of the published file, with the export's "null" text declared as missing.
set -euo pipefail; cd "$(dirname "$0")"; D="${AIDK_DATA:-data}"; O="$D/../out"
aidatasetkit audit "$D/sales_2023.csv" --target actual_worth --task regression --na-values null --output "$O/audit_w10" --fail-on never
