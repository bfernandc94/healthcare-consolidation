# 04_analyze_qcew.py
# Objetivo: explorar la tendencia de consolidación hospitalaria 2014–2022
# Pregunta: ¿el consolidation_ratio promedio subió en el tiempo?

import pandas as pd

panel = pd.read_csv("data/processed/panel_qcew.csv")

# --- Tendencia agregada: promedio del ratio por año ---
tendencia = (
    panel
    .groupby("year")["consolidation_ratio"]
    .agg(["mean", "median", "std"])
    .round(1)
)
tendencia.columns = ["promedio", "mediana", "desv_std"]
tendencia["cambio_vs_2014"] = (tendencia["promedio"] - tendencia["promedio"].iloc[0]).round(1)

print("=== TENDENCIA DEL CONSOLIDATION RATIO (139 MSAs) ===")
print(tendencia.to_string())

# --- ¿Cuántos MSAs aumentaron su ratio entre 2014 y 2022? ---
ratio_2014 = panel[panel["year"] == 2014].set_index("cbsa_code")["consolidation_ratio"]
ratio_2022 = panel[panel["year"] == 2022].set_index("cbsa_code")["consolidation_ratio"]

cambio = (ratio_2022 - ratio_2014).rename("cambio_ratio")
pct_subieron = (cambio > 0).mean() * 100

print(f"\n=== ¿CUÁNTOS MSAs CONSOLIDARON? ===")
print(f"MSAs donde el ratio subió (2014→2022): {(cambio > 0).sum()} de 139 ({pct_subieron:.1f}%)")
print(f"MSAs donde el ratio bajó:               {(cambio < 0).sum()} de 139 ({100 - pct_subieron:.1f}%)")

# --- Top 10 MSAs que más consolidaron ---
top_consolidan = cambio.sort_values(ascending=False).head(10).reset_index()
top_consolidan.columns = ["cbsa_code", "aumento_ratio"]
top_consolidan["ratio_2014"] = ratio_2014[top_consolidan["cbsa_code"]].values
top_consolidan["ratio_2022"] = ratio_2022[top_consolidan["cbsa_code"]].values

print("\n=== TOP 10 MSAs CON MAYOR CONSOLIDACIÓN ===")
print(top_consolidan.to_string(index=False))

# --- Bottom 10 MSAs que más se desconcentraron ---
bottom_consolidan = cambio.sort_values(ascending=True).head(10).reset_index()
bottom_consolidan.columns = ["cbsa_code", "cambio_ratio"]

print("\n=== TOP 10 MSAs QUE MÁS SE DESCONCENTRARON ===")
print(bottom_consolidan.to_string(index=False))
