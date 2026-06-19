# 07_download_oews.py
# Objetivo: descargar OEWS para SOC 29-1141 (Registered Nurses) por MSA, 2014–2022
# Output: data/raw/oews/oews_rn_{year}.csv

import requests
import zipfile
import io
import pandas as pd
import os

YEARS      = range(2014, 2023)
OUTPUT_DIR = "data/raw/oews"
OCC_CODE   = "29-1141"
COLS_BASE  = ["AREA", "OCC_CODE", "TOT_EMP", "A_MEDIAN"]   # columnas siempre presentes
HEADERS    = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}

for year in YEARS:
    yy  = str(year)[2:]   # "2022" → "22"
    url = f"https://www.bls.gov/oes/special.requests/oesm{yy}ma.zip"

    print(f"Descargando {year}...")
    r = requests.get(url, headers=HEADERS)

    if r.status_code != 200:
        print(f"  ERROR: status {r.status_code}")
        continue

    # Abrir el ZIP en memoria
    z = zipfile.ZipFile(io.BytesIO(r.content))

    # Encontrar el archivo de datos MSA (ignorar archivos ~$ de Excel)
    excel_files = [
        f for f in z.namelist()
        if f.endswith(".xlsx") and f.split("/")[-1].startswith("MSA_M")
    ]

    if not excel_files:
        print(f"  ERROR: no se encontró archivo MSA en el ZIP de {year}")
        continue

    # Leer el Excel y normalizar nombres de columna
    # (archivos pre-2018 usan minúsculas, post-2018 usan mayúsculas)
    df = pd.read_excel(z.open(excel_files[0]), dtype=str)
    df.columns = df.columns.str.upper().str.strip()

    # El nombre de la columna con el nombre del área cambió entre años
    # 2014–2018: AREA_NAME  |  2019–2022: AREA_TITLE
    area_name_col = "AREA_TITLE" if "AREA_TITLE" in df.columns else "AREA_NAME"
    cols_a_usar = COLS_BASE + [area_name_col]

    df = df[df["OCC_CODE"] == OCC_CODE][cols_a_usar].copy()
    df = df.rename(columns={area_name_col: "AREA_TITLE"})  # nombre consistente
    df["year"] = year

    # Guardar
    filepath = os.path.join(OUTPUT_DIR, f"oews_rn_{year}.csv")
    df.to_csv(filepath, index=False)
    print(f"  Guardado: {len(df)} MSAs → {filepath}")

print("\nDescarga completa.")
