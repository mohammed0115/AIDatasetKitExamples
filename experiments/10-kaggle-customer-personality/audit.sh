#!/usr/bin/env bash
# Dataset audit (tab-separated file under a .csv name) with the last-campaign response as the target.
set -euo pipefail; cd "$(dirname "$0")"; D="${AIDK_DATA:-data}"; O="$D/../out"
aidatasetkit audit "$D/marketing_campaign.csv" --target Response --task classification --output "$O/audit" --fail-on never
