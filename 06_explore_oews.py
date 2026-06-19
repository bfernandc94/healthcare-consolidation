# 06_explore_oews.py
# Objetivo: explorar la estructura del ZIP de OEWS antes de automatizar la descarga
# Solo descargamos 2022 para entender qué hay adentro

import requests
import zipfile
import io
import pandas as pd

HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}
URL_2022 = "https://www.bls.gov/oes/special.requests/oesm22ma.zip"

print("Descargando ZIP de 2022 (puede tardar ~30 segundos)...")
r = requests.get(URL_2022, headers=HEADERS)
print(f"Status: {r.status_code} | Tamaño: {len(r.content) / 1_000_000:.1f} MB")

# Abrir el ZIP en memoria sin guardar en disco
z = zipfile.ZipFile(io.BytesIO(r.content))

print("\n=== ARCHIVOS DENTRO DEL ZIP ===")
for nombre in z.namelist():
    print(f"  {nombre}")

# Leer el archivo Excel principal
# Ignorar archivos ~$ (son locks temporales de Excel, no son legibles)
# El archivo de datos reales tiene "MSA_M" en el nombre
excel_files = [
    f for f in z.namelist()
    if "MSA_M" in f and f.endswith(".xlsx") and not f.split("/")[-1].startswith("~$")
]
archivo_excel = excel_files[0]
print(f"\nLeyendo: {archivo_excel}")

df = pd.read_excel(z.open(archivo_excel), dtype=str)

print(f"\n=== DIMENSIONES ===")
print(f"Filas: {df.shape[0]} | Columnas: {df.shape[1]}")

print("\n=== COLUMNAS ===")
print(df.columns.tolist())

print("\n=== PRIMERAS 3 FILAS ===")
print(df.head(3).to_string())

print("\n=== VALORES ÚNICOS: AREA_TYPE ===")
if "AREA_TYPE" in df.columns:
    print(df["AREA_TYPE"].value_counts())

print("\n=== VALORES ÚNICOS: OCC_CODE (muestra) ===")
col_occ = [c for c in df.columns if "OCC" in c.upper()][0]
print(f"  Columna detectada: {col_occ}")
print(df[col_occ].value_counts().head(10))
