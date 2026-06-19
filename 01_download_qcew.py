# 01_download_qcew.py
# El obj es descargar los archivos CSV del QCEW para la industria 622 (Hospitals)
# Los vamos a descargar de aquí: https://www.bls.gov/cew/additional-resources/open-data/csv-data-slices.htm
# Años: 2010–2022 | Nivel: national + MSA | Frecuencia: annual average

import requests   # para hacer peticiones HTTP (descargar archivos desde URLs)
import os         # para crear carpetas y construir rutas de archivos

# --- Configuración ---
INDUSTRY_CODE = "622"          # NAICS 622 = Hospitals
YEARS = range(2014, 2023)      # 2014 hasta 2022 inclusive (2010-2013 no disponibles vía API)
OUTPUT_DIR = "data/raw/qcew"   # carpeta donde se guardan los archivos descargados

# Patrón de URL del BLS para industry slices, annual average ("a")
URL_TEMPLATE = "https://data.bls.gov/cew/data/api/{year}/a/industry/{industry}.csv"

# --- Descarga ---
for year in YEARS:

    # 1. Construir la URL para este año
    url = URL_TEMPLATE.format(year=year, industry=INDUSTRY_CODE)

    # 2. Construir la ruta donde se va a guardar el archivo
    filename = f"qcew_{INDUSTRY_CODE}_{year}.csv"
    filepath = os.path.join(OUTPUT_DIR, filename)

    # 3. Descargar el archivo
    print(f"Descargando {year}...")
    response = requests.get(url)

    # 4. Verificar que la descarga fue exitosa antes de guardar
    if response.status_code == 200:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(response.text)
        print(f"  Guardado: {filepath}")
    else:
        print(f"  ERROR en {year}: status {response.status_code}")

print("Descarga completa.")
