# 05_download_temp_staffing.py
# Objetivo: descargar QCEW para NAICS 561320 (Temporary Help Services) por MSA
# Proxy para agencias de enfermería temporal (travel nurses)
# Misma fuente y mecanismo que 01_download_qcew.py — solo cambia el industry code

import requests
import os

INDUSTRY_CODE = "561320"
YEARS         = range(2014, 2023)
OUTPUT_DIR    = "data/raw/qcew"
URL_TEMPLATE  = "https://data.bls.gov/cew/data/api/{year}/a/industry/{industry}.csv"

for year in YEARS:
    url      = URL_TEMPLATE.format(year=year, industry=INDUSTRY_CODE)
    filename = f"qcew_{INDUSTRY_CODE}_{year}.csv"
    filepath = os.path.join(OUTPUT_DIR, filename)

    print(f"Descargando {year}...")
    response = requests.get(url)

    if response.status_code == 200:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(response.text)
        print(f"  Guardado: {filepath}")
    else:
        print(f"  ERROR en {year}: status {response.status_code}")

print("Descarga completa.")
