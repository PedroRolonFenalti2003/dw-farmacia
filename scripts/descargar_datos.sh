#!/usr/bin/env bash
# Descarga los datos crudos de CMS (Medicare Part D, 2024) a data/raw/
set -euo pipefail
DEST="$(dirname "$0")/../data/raw"; mkdir -p "$DEST"; cd "$DEST"
curl -fSL --retry 3 -o partd_spending_by_drug_2024.csv \
  "https://data.cms.gov/sites/default/files/2026-06/98218f98-166c-4723-8438-c344a4ef96a6/DSD_PTD_RY26_P04_V10_DY24_BGM.csv"
curl -fSL --retry 3 -o partd_prescribers_provider_drug_2024.csv \
  "https://data.cms.gov/sites/default/files/2026-05/0ae165f4-eb44-495d-8cac-67f4571b6b83/MUP_DPR_RY26_P04_V10_DY24_NPIBN.csv"
