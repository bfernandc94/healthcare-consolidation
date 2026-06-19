# 10_analysis.py
# Análisis central del proyecto: fragmentación hospitalaria, salarios reales y staffing temporal

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import statsmodels.formula.api as smf
import warnings
warnings.filterwarnings("ignore")

master = pd.read_csv("data/processed/master_panel.csv")

# =============================================================
# BLOQUE 1: ¿Cuántos MSAs perdieron poder adquisitivo real?
# Comparamos rn_real_wage entre 2014 y 2022 para cada MSA
# =============================================================
wage_2014 = master[master["year"] == 2014].set_index("cbsa5")[["msa_name", "rn_real_wage"]]
wage_2022 = master[master["year"] == 2022].set_index("cbsa5")[["rn_real_wage"]]

cambio = pd.DataFrame({
    "msa_name":      wage_2014["msa_name"],
    "wage_2014":     wage_2014["rn_real_wage"],
    "wage_2022":     wage_2022["rn_real_wage"],
}).dropna()

cambio["cambio_real"]  = cambio["wage_2022"] - cambio["wage_2014"]
cambio["cambio_pct"]   = (cambio["cambio_real"] / cambio["wage_2014"] * 100).round(1)

perdieron = (cambio["cambio_real"] < 0).sum()
ganaron   = (cambio["cambio_real"] > 0).sum()

print("=" * 60)
print("HALLAZGO 1: PÉRDIDA SALARIAL REAL 2014-2022")
print("=" * 60)
print(f"MSAs donde el salario real CAYÓ:  {perdieron} ({perdieron/len(cambio)*100:.1f}%)")
print(f"MSAs donde el salario real SUBIÓ: {ganaron}  ({ganaron/len(cambio)*100:.1f}%)")
print(f"\nCambio promedio: {cambio['cambio_pct'].mean():.1f}%")
print(f"Mediana del cambio: {cambio['cambio_pct'].median():.1f}%")
print(f"\nTop 5 MSAs con mayor pérdida:")
print(cambio.nsmallest(5, "cambio_pct")[["msa_name", "wage_2014", "wage_2022", "cambio_pct"]].to_string(index=False))
print(f"\nTop 5 MSAs con mayor ganancia:")
print(cambio.nlargest(5, "cambio_pct")[["msa_name", "wage_2014", "wage_2022", "cambio_pct"]].to_string(index=False))

# =============================================================
# BLOQUE 2: Clasificar MSAs por densidad hospitalaria (LQ 2014)
# Usamos el LQ del año base para no contaminar la clasificación
# con cambios que ocurrieron durante el período de estudio
# =============================================================
lq_base = (
    master[master["year"] == 2014]
    .set_index("cbsa5")[["lq_annual_avg_emplvl"]]
    .rename(columns={"lq_annual_avg_emplvl": "lq_2014"})
)

cambio = cambio.join(lq_base, how="left")

# Grupos: Alta densidad (LQ >= 1.2) vs Baja densidad (LQ <= 0.9)
cambio["grupo"] = "Medio"
cambio.loc[cambio["lq_2014"] >= 1.2, "grupo"] = "Alta densidad hospitalaria"
cambio.loc[cambio["lq_2014"] <= 0.9, "grupo"] = "Baja densidad hospitalaria"

print("\n" + "=" * 60)
print("HALLAZGO 2: PÉRDIDA SALARIAL POR DENSIDAD HOSPITALARIA")
print("=" * 60)
resumen = (
    cambio[cambio["grupo"] != "Medio"]
    .groupby("grupo")["cambio_pct"]
    .agg(["count", "mean", "median"])
    .round(2)
)
resumen.columns = ["n_msas", "cambio_promedio_%", "cambio_mediana_%"]
print(resumen.to_string())

print("\n¿Cuántos perdieron en cada grupo?")
for grupo in ["Alta densidad hospitalaria", "Baja densidad hospitalaria"]:
    sub = cambio[cambio["grupo"] == grupo]
    n_perdieron = (sub["cambio_real"] < 0).sum()
    total = len(sub)
    print(f"  {grupo}: {n_perdieron}/{total} perdieron ({n_perdieron/total*100:.1f}%)")

# =============================================================
# BLOQUE 3: Regresión — ¿el LQ predice el cambio salarial?
# Variable dependiente:  cambio_pct (cambio % en salario real 2014→2022)
# Variable independiente: lq_2014 (densidad hospitalaria en año base)
# =============================================================
print("\n" + "=" * 60)
print("BLOQUE 3: REGRESIÓN — LQ 2014 vs CAMBIO SALARIAL REAL")
print("=" * 60)

# Agregar tamaño de mercado (log de empleados hospitalarios en 2014)
# Proxy de PIB/tamaño del mercado — estándar cuando BEA GDP no está disponible
empleo_2014 = master[master["year"] == 2014].set_index("cbsa5")["annual_avg_emplvl"]
cambio["log_hospital_emp"] = np.log(empleo_2014.reindex(cambio.index).values)

datos_reg = cambio[cambio["grupo"] != "Medio"].dropna(subset=["cambio_pct", "lq_2014", "log_hospital_emp"])

# Modelo 1: solo LQ (simple)
m1 = smf.ols("cambio_pct ~ lq_2014", data=datos_reg).fit()

# Modelo 2: LQ + control por tamaño de mercado (log employment)
m2 = smf.ols("cambio_pct ~ lq_2014 + log_hospital_emp", data=datos_reg).fit()

print("MODELO 1 — Solo densidad hospitalaria (LQ):")
print(f"  lq_2014 coef={m1.params['lq_2014']:.3f}  p={m1.pvalues['lq_2014']:.3f}  R²={m1.rsquared:.4f}")

print("\nMODELO 2 — Controlando por tamaño de mercado (log hospital employment):")
print(f"  lq_2014          coef={m2.params['lq_2014']:.3f}  p={m2.pvalues['lq_2014']:.3f}")
print(f"  log_hospital_emp coef={m2.params['log_hospital_emp']:.3f}  p={m2.pvalues['log_hospital_emp']:.3f}")
print(f"  R²={m2.rsquared:.4f}  N={int(m2.nobs)}")

print("\nInterpretación:")
for nombre, modelo in [("M1", m1), ("M2", m2)]:
    p = modelo.pvalues["lq_2014"]
    sig = "SIGNIFICATIVO (p<0.05)" if p < 0.05 else "no significativo (p>0.05)"
    print(f"  {nombre}: lq_2014 es {sig} → p={p:.3f}")

# =============================================================
# BLOQUE 4: Hallazgo 3 — ¿Creció más el staffing temporal
#           en mercados de alta densidad hospitalaria?
# Usamos solo los 76 MSAs con panel completo (temp_panel_completo == True)
# =============================================================
print("\n" + "=" * 60)
print("HALLAZGO 3: STAFFING TEMPORAL EN MERCADOS HOSPITALARIOS")
print("=" * 60)

temp = master[master["temp_panel_completo"] == True].copy()
temp = temp.merge(cambio[["grupo", "lq_2014"]].reset_index(), on="cbsa5", how="left")

temp_resumen = (
    temp[temp["grupo"].isin(["Alta densidad hospitalaria", "Baja densidad hospitalaria"])]
    .groupby(["grupo", "year"])["temp_emplvl"]
    .mean()
    .reset_index()
)

# Indexar al año base 2014 = 100 para comparar crecimiento relativo
base = temp_resumen[temp_resumen["year"] == 2014].set_index("grupo")["temp_emplvl"]
temp_resumen["idx"] = temp_resumen.apply(
    lambda r: r["temp_emplvl"] / base[r["grupo"]] * 100, axis=1
).round(1)

print(temp_resumen.pivot(index="year", columns="grupo", values="idx").to_string())
