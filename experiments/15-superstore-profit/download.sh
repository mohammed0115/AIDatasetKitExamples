#!/usr/bin/env bash
# SampleSuperstore.csv was supplied locally (the public Tableau "Sample - Superstore" orders table).
# Place it in $AIDK_DATA. Not committed.
set -euo pipefail; D="${AIDK_DATA:-data}"; ls -l "$D"
