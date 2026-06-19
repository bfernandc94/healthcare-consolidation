# 03_build_panel.py
# Objetivo: construir el panel limpio y balanceado de hospitales privados por MSA (2014–2022)
# Output: data/processed/panel_qcew.csv

import pandas as pd

AÑOS   = range(2014, 2023)
N_AÑOS = 9

# --- Paso 1: Cargar y filtrar todos los años ---
fragmentos = []

for año in AÑOS:
    temp = pd.read_csv(f"data/raw/qcew/qcew_622_{año}.csv")
    temp = temp[temp["agglvl_code"] == 45].copy()
    temp["cbsa_code"] = temp["area_fips"].str.replace("C", "", regex=False)
    temp = temp[temp["disclosure_code"].isna()]
    temp = temp[["cbsa_code", "year", "annual_avg_estabs",
                 "annual_avg_emplvl", "avg_annual_pay", "lq_annual_avg_emplvl"]]
    fragmentos.append(temp)

panel = pd.concat(fragmentos, ignore_index=True)

# --- Paso 2: Quedarnos solo con MSAs que tienen los 9 años completos ---
conteo = panel.groupby("cbsa_code")["year"].count()
msas_completos = conteo[conteo == N_AÑOS].index
panel = panel[panel["cbsa_code"].isin(msas_completos)].copy()

print(f"MSAs en el panel balanceado: {panel['cbsa_code'].nunique()}")
print(f"Total de filas: {len(panel)}")

# --- Paso 3: Calcular la métrica de consolidación ---
# ratio = empleados / establecimientos
# Interpretación: si sube → los mismos o más empleados en menos establecimientos → consolidación
panel["consolidation_ratio"] = panel["annual_avg_emplvl"] / panel["annual_avg_estabs"]

# --- Paso 4: Guardar ---
panel = panel.sort_values(["cbsa_code", "year"]).reset_index(drop=True)
panel.to_csv("data/processed/panel_qcew.csv", index=False)

print("\nArchivo guardado: data/processed/panel_qcew.csv")
print("\nPrimeras filas del panel:")
print(panel.head(10).to_string())

print("\nEstadísticas del consolidation_ratio:")
print(panel["consolidation_ratio"].describe().round(1))
