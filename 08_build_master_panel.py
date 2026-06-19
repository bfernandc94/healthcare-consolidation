# 08_build_master_panel.py
# Objetivo: unir los 3 datasets en un panel maestro listo para análisis
# Output: data/processed/master_panel.csv

import pandas as pd

AÑOS = range(2014, 2023)

# =============================================================
# BLOQUE 1: Panel de hospitales (ya construido)
# =============================================================
hosp = pd.read_csv("data/processed/panel_qcew.csv", dtype={"cbsa_code": str})

# Crear clave de merge: multiplicar por 10 para obtener código CBSA de 5 dígitos
hosp["cbsa5"] = (hosp["cbsa_code"].astype(int) * 10).astype(str)

print(f"Hospitales (QCEW 622):  {hosp['cbsa5'].nunique()} MSAs × {hosp['year'].nunique()} años = {len(hosp)} filas")

# =============================================================
# BLOQUE 2: Panel de staffing temporal (QCEW 561320)
# =============================================================
fragmentos_temp = []

for año in AÑOS:
    temp = pd.read_csv(f"data/raw/qcew/qcew_561320_{año}.csv")
    temp = temp[temp["agglvl_code"] == 48].copy()   # 561320 es NAICS 6 dígitos → MSA usa agglvl 48
    temp["cbsa_code"] = temp["area_fips"].str.replace("C", "", regex=False)
    temp = temp[temp["disclosure_code"].isna()]
    temp = temp[["cbsa_code", "year", "annual_avg_emplvl"]].copy()
    temp = temp.rename(columns={"annual_avg_emplvl": "temp_emplvl"})
    fragmentos_temp.append(temp)

temp_panel = pd.concat(fragmentos_temp, ignore_index=True)
temp_panel["cbsa5"] = (temp_panel["cbsa_code"].astype(int) * 10).astype(str)
temp_panel = temp_panel.drop(columns="cbsa_code")

print(f"Staffing temporal (561320): {temp_panel['cbsa5'].nunique()} MSAs × {temp_panel['year'].nunique()} años = {len(temp_panel)} filas")

# =============================================================
# BLOQUE 3: Panel de salarios RN (OEWS)
# =============================================================
fragmentos_oews = []

for año in AÑOS:
    df = pd.read_csv(f"data/raw/oews/oews_rn_{año}.csv", dtype={"AREA": str})
    df = df.rename(columns={
        "AREA":       "cbsa5",
        "AREA_TITLE": "msa_name",
        "TOT_EMP":    "rn_employment",
        "A_MEDIAN":   "rn_wage_median"
    })
    df["year"] = año
    fragmentos_oews.append(df[["cbsa5", "msa_name", "year", "rn_employment", "rn_wage_median"]])

oews = pd.concat(fragmentos_oews, ignore_index=True)

# A_MEDIAN usa "*" para datos suprimidos — convertir a número (suprimidos → NaN)
oews["rn_wage_median"] = pd.to_numeric(oews["rn_wage_median"], errors="coerce")
oews["rn_employment"]  = pd.to_numeric(oews["rn_employment"],  errors="coerce")

print(f"Salarios RN (OEWS):         {oews['cbsa5'].nunique()} MSAs × {oews['year'].nunique()} años = {len(oews)} filas")

# =============================================================
# BLOQUE 4: Merge de los 3 datasets
# =============================================================
master = (
    hosp
    .merge(temp_panel, on=["cbsa5", "year"], how="left")
    .merge(oews,       on=["cbsa5", "year"], how="left")
)

# Reordenar columnas para claridad
master = master[[
    "cbsa5", "msa_name", "year",
    "annual_avg_estabs", "annual_avg_emplvl", "consolidation_ratio", "lq_annual_avg_emplvl",
    "temp_emplvl",
    "rn_wage_median", "rn_employment",
    "avg_annual_pay"
]]

print(f"\nPanel maestro: {master.shape[0]} filas × {master.shape[1]} columnas")
print(f"MSAs únicos: {master['cbsa5'].nunique()}")
print(f"Filas con salario RN disponible: {master['rn_wage_median'].notna().sum()}")
print(f"Filas con temp staffing disponible: {master['temp_emplvl'].notna().sum()}")

print("\nPrimeras filas:")
print(master.head(5).to_string())

master.to_csv("data/processed/master_panel.csv", index=False)
print("\nGuardado: data/processed/master_panel.csv")
