#!/usr/bin/env bash
# Descarga los datos crudos de CMS (Medicare Part D, 2024) a data/raw/
set -euo pipefail
DEST="$(dirname "$0")/../data/raw"; mkdir -p "$DEST"; cd "$DEST"
curl -fSL --retry 3 -o partd_spending_by_drug_2024.csv \
  "https://data.cms.gov/sites/default/files/2026-06/98218f98-166c-4723-8438-c344a4ef96a6/DSD_PTD_RY26_P04_V10_DY24_BGM.csv"
curl -fSL --retry 3 -o partd_prescribers_provider_drug_2024.csv \
  "https://data.cms.gov/sites/default/files/2026-05/0ae165f4-eb44-495d-8cac-67f4571b6b83/MUP_DPR_RY26_P04_V10_DY24_NPIBN.csv"
curl -fSL --retry 3 -o partd_prescribers_provider_2024.csv \
  "https://data.cms.gov/sites/default/files/2026-08/373e45e5-33ec-452c-9302-a4bdbc203459/mup_dpr_ry26_p04_v20_dy24_npi.csv"
curl -fSL --retry 3 -o partd_prescribers_geography_drug_2024.csv \
  "https://data.cms.gov/sites/default/files/2026-05/3e80b44e-5a87-4414-959a-b6a7c8c18720/MUP_DPR_RY26_P04_V10_DY24_Geo.csv"
# Años 2021–2023 (alcance 2021–2024)
curl -fSL --retry 3 -o partd_prescribers_geography_drug_2021.csv "https://data.cms.gov/sites/default/files/2023-04/3d3ebd5b-b4bf-45b4-876d-afa7916d1b72/MUP_DPR_RY23_P04_V10_DY21_Geo.csv"
curl -fSL --retry 3 -o partd_prescribers_geography_drug_2022.csv "https://data.cms.gov/sites/default/files/2024-05/410ed206-d782-4dba-b442-6bcd45ae2016/MUP_DPR_RY24_P04_V10_DY22_Geo.csv"
curl -fSL --retry 3 -o partd_prescribers_geography_drug_2023.csv "https://data.cms.gov/sites/default/files/2025-04/9fe6b8a6-0cb9-4b7c-9760-87800da010a8/MUP_DPR_RY25_P04_V10_DY23_Geo.csv"
curl -fSL --retry 3 -o partd_prescribers_provider_2021.csv "https://data.cms.gov/sites/default/files/2026-08/a8cb773f-4a79-42de-b7ad-83da254416bf/mup_dpr_ry23_p04_v20_dy21_npi.csv"
curl -fSL --retry 3 -o partd_prescribers_provider_2022.csv "https://data.cms.gov/sites/default/files/2026-08/0cdbfc0d-257d-4eb0-bcc8-71e5462ec320/mup_dpr_ry24_p04_v20_dy22_npi.csv"
curl -fSL --retry 3 -o partd_prescribers_provider_2023.csv "https://data.cms.gov/sites/default/files/2026-08/7f74c86e-ca81-4255-8951-3275c4361241/mup_dpr_ry25_p04_v20_dy23_npi.csv"
curl -fSL --retry 3 -o partd_prescribers_provider_drug_2021.csv "https://data.cms.gov/sites/default/files/2024-05/43359391-e7fa-40b9-9bd4-5dc295e18712/MUP_DPR_RY24_P04_V10_DY21_NPIBN.csv"
curl -fSL --retry 3 -o partd_prescribers_provider_drug_2022.csv "https://data.cms.gov/sites/default/files/2024-05/18f82097-61a6-4889-9941-9a0b6ad7523c/MUP_DPR_RY24_P04_V10_DY22_NPIBN.csv"
curl -fSL --retry 3 -o partd_prescribers_provider_drug_2023.csv "https://data.cms.gov/sites/default/files/2025-04/0d5915ce-002c-4d87-bde8-24ffb08bb6cc/MUP_DPR_RY25_P04_V10_DY23_NPIBN.csv"
