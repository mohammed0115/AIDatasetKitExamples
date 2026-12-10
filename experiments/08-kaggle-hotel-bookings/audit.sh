#!/usr/bin/env bash
# Dataset audit with is_canceled as the target and every published column, reservation_status included.
set -euo pipefail; cd "$(dirname "$0")"; D="${AIDK_DATA:-data}"; O="$D/../out"
aidatasetkit audit "$D/hotel_bookings.csv" --target is_canceled --task classification --output "$O/audit" --fail-on never
