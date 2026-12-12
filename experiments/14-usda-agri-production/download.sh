#!/usr/bin/env bash
# The six production tables and state_lookup.csv were supplied locally (USDA NASS state statistics, public
# domain). Place honey/milk/cheese/egg/yogurt/coffee_production.csv and state_lookup.csv in $AIDK_DATA. Not committed.
set -euo pipefail; D="${AIDK_DATA:-data}"; ls -l "$D"
