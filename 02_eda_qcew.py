# 02_eda_qcew.py
# Objetivo: explorar la estructura de un archivo QCEW antes de procesar todos los años
# Solo cargamos 2022 para entender columnas, valores y filtros necesarios

import pandas as pd

# --- Cargar un solo año ---
df = pd.read_csv("data/raw/qcew/qcew_622_2022.csv")

# --- Pregunta 1: ¿Qué tan grande es el archivo? ---
print("=== DIMENSIONES ===")
print(f"Filas: {df.shape[0]}")
print(f"Columnas: {df.shape[1]}")

# --- Pregunta 2: ¿Cómo se ven las primeras filas? ---
print("\n=== PRIMERAS 3 FILAS ===")
print(df.head(3).to_string())

# --- Pregunta 3: ¿Qué columnas existen? ---
print("\n=== NOMBRES DE COLUMNAS ===")
print(df.columns.tolist())

# --- Pregunta 4: Valores únicos en las columnas clave de filtrado ---
print("\n=== VALORES ÚNICOS: own_code (tipo de empleador) ===")
print(df["own_code"].value_counts())

print("\n=== VALORES ÚNICOS: agglvl_code (nivel de agregación) ===")
print(df["agglvl_code"].value_counts())

# --- Aplicar filtros ---
# agglvl_code == 45: nivel MSA, sector privado
# El BLS ya filtra privados en este nivel — no se necesita filtrar own_code
df_msa = df[df["agglvl_code"] == 45].copy()

# Quitar el prefijo "C" del CBSA code para cruzar fácil con otros datasets
df_msa["cbsa_code"] = df_msa["area_fips"].str.replace("C", "", regex=False)

# Quedarnos solo con las columnas útiles
cols_utiles = [
    "cbsa_code",
    "year",
    "annual_avg_estabs",
    "annual_avg_emplvl",
    "avg_annual_pay",
    "lq_annual_avg_emplvl",
    "disclosure_code"
]
df_msa = df_msa[cols_utiles]

# Separar publicados de suprimidos
df_pub  = df_msa[df_msa["disclosure_code"].isna()]
df_sup  = df_msa[df_msa["disclosure_code"] == "N"]

print("\n=== CONTEO DESPUÉS DE FILTRAR ===")
print(f"Total MSAs en el archivo:          {len(df_msa)}")
print(f"  → Datos publicados (usables):    {len(df_pub)}")
print(f"  → Datos suprimidos (excluir):    {len(df_sup)}")

print("\n=== MUESTRA DE MSAs CON DATOS PUBLICADOS ===")
print(df_pub.head(8).to_string())

print("\n=== ESTADÍSTICAS BÁSICAS (MSAs publicados) ===")
print(df_pub[["annual_avg_estabs", "annual_avg_emplvl", "avg_annual_pay"]].describe().round(0))

# =============================================================
# SECCIÓN 2: Cargar todos los años y construir el panel
# =============================================================

print("\n" + "="*60)
print("PANEL COMPLETO: 2014–2022")
print("="*60)

años = range(2014, 2023)
fragmentos = []   # lista donde acumulamos cada año como DataFrame

for año in años:
    ruta = f"data/raw/qcew/qcew_622_{año}.csv"
    temp = pd.read_csv(ruta)

    # Aplicar los mismos filtros que ya entendimos
    temp = temp[temp["agglvl_code"] == 45].copy()
    temp["cbsa_code"] = temp["area_fips"].str.replace("C", "", regex=False)
    temp = temp[temp["disclosure_code"].isna()]   # solo datos publicados

    # Quedarnos con las columnas útiles
    temp = temp[["cbsa_code", "year", "annual_avg_estabs",
                 "annual_avg_emplvl", "avg_annual_pay", "lq_annual_avg_emplvl"]]

    fragmentos.append(temp)
    print(f"  {año}: {len(temp)} MSAs con datos publicados")

# Apilar todos los años en un solo DataFrame
panel = pd.concat(fragmentos, ignore_index=True)

print(f"\nPanel completo: {panel.shape[0]} filas × {panel.shape[1]} columnas")

# ¿Cuántos MSAs únicos aparecen en todo el panel?
msas_unicos = panel["cbsa_code"].nunique()
print(f"MSAs únicos en el panel: {msas_unicos}")

# ¿Cuántos MSAs tienen datos en los 9 años completos?
conteo_años = panel.groupby("cbsa_code")["year"].count()
msas_completos = (conteo_años == 9).sum()
print(f"MSAs con datos en los 9 años: {msas_completos}")
print(f"MSAs con datos parciales (1–8 años): {msas_unicos - msas_completos}")

# --- Diagnóstico: ¿qué área corresponde a cada agglvl_code? ---
print("\n=== MUESTRA DE area_fips POR CADA agglvl_code ===")
for code in [15, 45, 55, 75]:
    muestra = df[df["agglvl_code"] == code]["area_fips"].head(5).tolist()
    print(f"  agglvl_code={code}: {muestra}")

# --- ¿Qué own_code tiene agglvl_code=45? ---
print("\n=== own_code DENTRO DE agglvl_code=45 (posible MSA) ===")
print(df[df["agglvl_code"] == 45]["own_code"].value_counts())

print("\n=== FILAS DE agglvl_code=45 (primeras 5) ===")
cols_ver = ["area_fips", "own_code", "agglvl_code", "annual_avg_estabs", "annual_avg_emplvl", "avg_annual_pay", "disclosure_code"]
print(df[df["agglvl_code"] == 45][cols_ver].head(5).to_string())
