# 11_visualizations.py
# Portfolio visualizations — Healthcare Consolidation & Nursing Wages (2014–2022)

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import warnings
warnings.filterwarnings("ignore")

# ── Global style ───────────────────────────────────────────────────────────────
ROJO    = "#C0392B"
ROJO_L  = "#FADBD8"
GRIS    = "#95A5A6"
AZUL    = "#2471A3"
NARANJA = "#D35400"
OSCURO  = "#1C2833"
BLANCO  = "#FDFEFE"

plt.rcParams.update({
    "font.family":        "DejaVu Sans",
    "axes.facecolor":     BLANCO,
    "figure.facecolor":   BLANCO,
    "axes.spines.top":    False,
    "axes.spines.right":  False,
    "axes.edgecolor":     "#BDC3C7",
    "axes.grid":          True,
    "grid.color":         "#E8EAED",
    "grid.linewidth":     0.6,
    "xtick.color":        "#7F8C8D",
    "ytick.color":        "#7F8C8D",
    "figure.dpi":         150,
})

def add_footnote(fig, text, y=0.01):
    fig.text(0.5, y, text, ha="center", va="bottom",
             fontsize=7.5, color="#7F8C8D", transform=fig.transFigure)

def add_header(fig, title, subtitle, y_title=0.96, y_sub=0.89):
    fig.text(0.5, y_title, title, ha="center", va="top",
             fontsize=13.5, fontweight="bold", color=OSCURO, transform=fig.transFigure)
    fig.text(0.5, y_sub, subtitle, ha="center", va="top",
             fontsize=9.5, color="#566573", style="italic", transform=fig.transFigure)

# ── Load data ─────────────────────────────────────────────────────────────────
master = pd.read_csv("data/processed/master_panel.csv")

w2014 = master[master["year"] == 2014].set_index("cbsa5")[["msa_name", "rn_real_wage", "annual_avg_emplvl"]]
w2022 = master[master["year"] == 2022].set_index("cbsa5")[["rn_real_wage"]]

cambio = pd.DataFrame({
    "msa_name":  w2014["msa_name"],
    "wage_2014": w2014["rn_real_wage"],
    "wage_2022": w2022["rn_real_wage"],
    "log_emp":   np.log(w2014["annual_avg_emplvl"]),
}).dropna()

cambio["pct_change"]    = ((cambio["wage_2022"] - cambio["wage_2014"]) / cambio["wage_2014"] * 100).round(2)
cambio["state"]         = cambio["msa_name"].str.extract(r',\s+([\w]{2})(?:-|$)')[0]
cambio["is_california"] = cambio["state"] == "CA"

n_total    = len(cambio)
n_lost     = (cambio["pct_change"] < 0).sum()
pct_lost   = n_lost / n_total * 100
avg_change = cambio["pct_change"].mean()


# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 1 — Distribution of real wage change
# ══════════════════════════════════════════════════════════════════════════════
fig1, ax1 = plt.subplots(figsize=(11, 6.2))
fig1.subplots_adjust(top=0.82, bottom=0.19, left=0.09, right=0.97)

bins = np.linspace(cambio["pct_change"].min() - 1, cambio["pct_change"].max() + 1, 26)
neg  = cambio[cambio["pct_change"] <  0]["pct_change"]
pos  = cambio[cambio["pct_change"] >= 0]["pct_change"]

ax1.hist(neg, bins=bins, color=ROJO, alpha=0.88, zorder=2,
         label=f"Lost purchasing power  ({n_lost} metros — {pct_lost:.0f}%)")
ax1.hist(pos, bins=bins, color=GRIS, alpha=0.75, zorder=2,
         label=f"Gained purchasing power  ({n_total - n_lost} metros — {100-pct_lost:.0f}%)")
ax1.axvline(0, color=OSCURO, linewidth=2, linestyle="--", zorder=3,
            label="Break-even line (0% real change)")

ylim = ax1.get_ylim()[1]
ax1.fill_betweenx([0, ylim], cambio["pct_change"].min() - 2, 0,
                  color=ROJO, alpha=0.05, zorder=1)
ax1.annotate(
    f"{pct_lost:.0f}% of hospital\nmarkets left nurses\npoorer than in 2014",
    xy=(-7, ylim * 0.62), fontsize=9.5, color=ROJO, fontweight="bold", ha="center",
    bbox=dict(boxstyle="round,pad=0.5", facecolor=ROJO_L, edgecolor=ROJO, linewidth=1.2))
ax1.axvline(avg_change, color=AZUL, linewidth=1.4, linestyle=":", alpha=0.8)
ax1.annotate(f"National avg: {avg_change:+.1f}%",
             xy=(avg_change, ylim * 0.91), xytext=(8, 0),
             textcoords="offset points", fontsize=8.5, color=AZUL, fontweight="bold")

ax1.set_xlabel("% Change in Real RN Median Wage  (constant 2022 USD)", color="#566573", fontsize=10)
ax1.set_ylabel("Number of Metropolitan Areas", color="#566573", fontsize=10)
ax1.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:+.0f}%"))
ax1.legend(frameon=False, fontsize=9, loc="upper right")

add_header(fig1,
    "4 in 10 Hospital Markets Left Registered Nurses with Less Purchasing Power in 2022 Than in 2014",
    f"National average real gain of +{avg_change:.1f}% over 8 years — less than 0.3% per year, effectively zero.")

add_footnote(fig1,
    "Source: BLS Occupational Employment & Wage Statistics (OEWS), SOC 29-1141 (Registered Nurses), 2014–2022.  "
    "Wages deflated by CPI-U All Items (BLS Series CUUR0000SA0), base year 2022.  "
    f"Sample: {n_total} MSAs with complete 9-year balanced panel.  "
    "Inspired by: The Daily / NYT — 'The Young Economic Populists Reshaping the Left' (June 11, 2026).  "
    "Analysis by Samara Fernandez · github.com/bfernandc94/healthcare-consolidation")

plt.savefig("output/figures/fig1_wage_distribution.png", bbox_inches="tight", facecolor=BLANCO)
print("✓ Figure 1 saved")
plt.close()


# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 2 — The California Effect
# ══════════════════════════════════════════════════════════════════════════════
fig2, ax2 = plt.subplots(figsize=(11, 6.5))
fig2.subplots_adjust(top=0.82, bottom=0.19, left=0.09, right=0.97)

no_ca = cambio[~cambio["is_california"]]
si_ca = cambio[cambio["is_california"]]

ax2.scatter(no_ca["log_emp"], no_ca["pct_change"],
            color=GRIS, alpha=0.55, s=52, zorder=2,
            label=f"Rest of U.S. ({len(no_ca)} metros)")
ax2.scatter(si_ca["log_emp"], si_ca["pct_change"],
            color=NARANJA, s=85, edgecolors="white", linewidth=0.9, zorder=4,
            label=f"California — mandatory staffing ratios + strong unions ({len(si_ca)} metros)")

for _, row in si_ca.nlargest(4, "pct_change").iterrows():
    name = row["msa_name"].split(",")[0].split("-")[0]
    ax2.annotate(name, xy=(row["log_emp"], row["pct_change"]),
                 xytext=(7, 2), textcoords="offset points",
                 fontsize=8, color=NARANJA, fontweight="bold",
                 arrowprops=dict(arrowstyle="-", color=NARANJA, lw=0.8))

ax2.axhline(0, color=ROJO, linewidth=1.5, linestyle="--", alpha=0.85, zorder=3)
ax2.fill_between(
    [cambio["log_emp"].min() - 0.2, cambio["log_emp"].max() + 0.2],
    0, cambio["pct_change"].min() - 2,
    color=ROJO, alpha=0.04, zorder=1)
ax2.text(cambio["log_emp"].min() + 0.1, cambio["pct_change"].min() + 1,
         "← Real wage loss zone", fontsize=8, color=ROJO, alpha=0.7, style="italic")

ax2.set_xlabel("Hospital Market Size (log of private hospital employees, 2014)", color="#566573", fontsize=10)
ax2.set_ylabel("% Change in Real RN Wage  (2014–2022)", color="#566573", fontsize=10)
ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda y, _: f"{y:+.0f}%"))
ax2.legend(frameon=False, fontsize=9, loc="upper left")

add_header(fig2,
    "California's Labor Protections Drove Real Wage Gains; Market Size Alone Did Not",
    "Where institutional protections exist, wages grew. Elsewhere, stagnation was the norm regardless of hospital market size.")

add_footnote(fig2,
    "Source: OEWS/BLS (SOC 29-1141) and QCEW/BLS (NAICS 622), 2014–2022.  "
    "X-axis: natural log of avg private hospital employees per MSA (2014) — market size proxy.  "
    "Wages in constant 2022 USD.  CA AB 394: mandatory nurse-to-patient ratios in effect since 2004. CNA: California Nurses Association.  "
    "Analysis by Samara Fernandez · github.com/bfernandc94/healthcare-consolidation")

plt.savefig("output/figures/fig2_california_effect.png", bbox_inches="tight", facecolor=BLANCO)
print("✓ Figure 2 saved")
plt.close()


# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 3 — The Money Illusion
# ══════════════════════════════════════════════════════════════════════════════
tendencia = master.groupby("year")[["rn_wage_median", "rn_real_wage"]].mean().dropna()
base_nom  = tendencia["rn_wage_median"].iloc[0]
base_real = tendencia["rn_real_wage"].iloc[0]
tendencia["idx_nom"]  = tendencia["rn_wage_median"] / base_nom  * 100
tendencia["idx_real"] = tendencia["rn_real_wage"]   / base_real * 100
años = tendencia.index.tolist()

fig3, ax3 = plt.subplots(figsize=(11, 6.2))
fig3.subplots_adjust(top=0.82, bottom=0.19, left=0.09, right=0.97)

ax3.plot(años, tendencia["idx_nom"],  color=GRIS, linewidth=2.8, marker="o", ms=5,
         label="Nominal wage (as it appears on the paycheck)")
ax3.plot(años, tendencia["idx_real"], color=ROJO,  linewidth=2.8, marker="o", ms=5,
         label="Real wage (actual purchasing power, 2022 USD)")
ax3.fill_between(años, tendencia["idx_nom"], tendencia["idx_real"],
                 where=(tendencia["idx_nom"] >= tendencia["idx_real"]),
                 alpha=0.15, color=ROJO, label="Gap: inflation not offset by raises")

for año in [2014, 2022]:
    ax3.annotate(f"{tendencia.loc[año,'idx_nom']:.1f}",
                 xy=(año, tendencia.loc[año,"idx_nom"]),
                 xytext=(0, 9), textcoords="offset points",
                 ha="center", fontsize=8.5, color=GRIS, fontweight="bold")
    ax3.annotate(f"{tendencia.loc[año,'idx_real']:.1f}",
                 xy=(año, tendencia.loc[año,"idx_real"]),
                 xytext=(0, -15), textcoords="offset points",
                 ha="center", fontsize=8.5, color=ROJO, fontweight="bold")

gap_2022 = tendencia.loc[2022,"idx_nom"] - tendencia.loc[2022,"idx_real"]
mid_2022 = (tendencia.loc[2022,"idx_nom"] + tendencia.loc[2022,"idx_real"]) / 2
ax3.annotate(
    f"2022 gap: {gap_2022:.1f} pts\n= purchasing power\nnever recovered",
    xy=(2022, mid_2022), xytext=(-85, 0), textcoords="offset points",
    fontsize=8.5, color=ROJO, ha="right",
    bbox=dict(boxstyle="round,pad=0.4", facecolor=ROJO_L, edgecolor=ROJO, linewidth=1),
    arrowprops=dict(arrowstyle="->", color=ROJO, lw=1.2))

nom_gain  = tendencia["idx_nom"].iloc[-1]  - 100
real_gain = tendencia["idx_real"].iloc[-1] - 100

ax3.set_xlabel("Year", color="#566573", fontsize=10)
ax3.set_ylabel("Wage Index  (2014 = 100)", color="#566573", fontsize=10)
ax3.set_xticks(años)
ax3.set_xticklabels(años, fontsize=9)
ax3.legend(frameon=False, fontsize=9, loc="upper left")
ax3.set_ylim(bottom=90)

add_header(fig3,
    "Nominal Raises Masked Real Stagnation: Inflation Quietly Eroded Hospital Workers' Purchasing Power",
    f"Nominal wages rose ~{nom_gain:.0f}% from 2014 to 2022 — but real purchasing power grew only ~{real_gain:.0f}%. The shaded gap is the invisible tax.")

add_footnote(fig3,
    "Source: BLS OEWS (SOC 29-1141 — Registered Nurses), 2014–2022.  "
    "Nominal = annual median in current dollars. Real = deflated by CPI-U All Items (CUUR0000SA0), base 2022.  "
    f"National average across {n_total} MSAs with complete 9-year panel. Index: 2014 average = 100.  "
    "Excludes non-wage benefits. Inspired by: The Daily/NYT — 'The Young Economic Populists Reshaping the Left' (June 11, 2026).  "
    "Analysis by Samara Fernandez · github.com/bfernandc94/healthcare-consolidation")

plt.savefig("output/figures/fig3_money_illusion.png", bbox_inches="tight", facecolor=BLANCO)
print("✓ Figure 3 saved")
plt.close()

print("\nAll figures saved to output/figures/")
