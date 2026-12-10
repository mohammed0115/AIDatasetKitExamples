#!/usr/bin/env bash
# Dataset audit with AQI_Bucket as the target and AQI still in the table (AQI_Bucket is a binning of AQI).
set -euo pipefail; cd "$(dirname "$0")"; D="${AIDK_DATA:-data}"; O="$D/../out"
aidatasetkit audit "$D/city_day.csv" --target AQI_Bucket --task classification --output "$O/audit" --fail-on never
