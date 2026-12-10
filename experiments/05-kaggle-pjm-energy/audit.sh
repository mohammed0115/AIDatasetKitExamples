#!/usr/bin/env bash
# Dataset audit of the raw hourly file with the load as a regression target (the audit has no time-series mode).
set -euo pipefail; cd "$(dirname "$0")"; D="${AIDK_DATA:-data}"; O="$D/../out"
aidatasetkit audit "$D/PJME_hourly.csv" --target PJME_MW --task regression --output "$O/audit" --fail-on never
