# 09_add_real_wages.py
# Objetivo: ajustar salarios por inflación (CPI-U) e identificar panel balanceado para temp staffing
# Output: data/processed/master_panel.csv actualizado

import pandas as pd

# =============================================================
# BLOQUE 1: CPI-U anual (BLS serie CUUR0000SA0, base 1982-84=100)
# Fuente: https://www.bls.gov/cpi/tables/supplemental-files/home.htm
# Valores = promedio anual (período M13)
# =============================================================

cpi_data = {
    2014: 236.736,
    2015: 237.017,
    2016: 240.007,
    2017: 245.120,
    2018: 251.107,
    2019: 255.657,
    2020: 258.811,
    2021: 270.970,
    2022: 292.655,
}

cpi = pd.DataFrame(list(cpi_data.items()), columns=["year", "cpi"])

# Factor de ajuste: base 2022 (todo en dólares de 2022)
cpi_2022 = cpi_data[2022]
cpi["factor"] = (cpi_2022 / cpi["cpi"]).round(4)

print("\n=== CPI-U ANUAL Y FACTOR DE AJUSTE (base = 2022) ===")
print(cpi.to_string(index=False))

# =============================================================
# BLOQUE 2: Aplicar ajuste al panel maestro
# =============================================================
master = pd.read_csv("data/processed/master_panel.csv")
master = master.merge(cpi[["year", "factor"]], on="year", how="left")

master["rn_real_wage"] = (master["rn_wage_median"] * master["factor"]).round(0)
master["avg_real_pay"] = (master["avg_annual_pay"]  * master["factor"]).round(0)
master = master.drop(columns="factor")

print("\n=== NOMINAL VS REAL — primer MSA completo (9 años) ===")
cols_ver = ["msa_name", "year", "rn_wage_median", "rn_real_wage"]
print(master[cols_ver].head(9).to_string(index=False))

# =============================================================
# BLOQUE 3: Identificar MSAs con panel balanceado en temp staffing
# (necesario para el análisis de tendencias del Hallazgo 3)
# =============================================================
conteo_temp = master.groupby("cbsa5")["temp_emplvl"].apply(lambda x: x.notna().sum())
msas_temp_completos = conteo_temp[conteo_temp == 9].index

print(f"\n=== COBERTURA TEMP STAFFING ===")
print(f"MSAs con datos en los 9 años: {len(msas_temp_completos)} de 139")
print(f"MSAs con datos parciales:     {139 - len(msas_temp_completos)}")

# Marcar cuáles tienen panel completo en temp staffing (útil para filtrar en análisis)
master["temp_panel_completo"] = master["cbsa5"].isin(msas_temp_completos)

# =============================================================
# BLOQUE 4: Guardar
# =============================================================
master.to_csv("data/processed/master_panel.csv", index=False)
print(f"\nColumnas finales: {master.columns.tolist()}")
print("Panel maestro guardado: data/processed/master_panel.csv")
