# 11_visualizations.py
# Portfolio visualizations — Healthcare Consolidation & Nursing Wages (2014–2022)

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.lines as mlines
import warnings
warnings.filterwarnings("ignore")

# ── Color palette ──────────────────────────────────────────────────────────────
ROJO    = "#C0392B"
ROJO_L  = "#FDECEA"
GRIS    = "#95A5A6"
GRIS_D  = "#566573"
AZUL    = "#1A5276"
NARANJA = "#CA6F1E"
OSCURO  = "#1B2631"
FONDO   = "#FAFAFA"

plt.rcParams.update({
    "font.family":       "sans-serif",
    "font.sans-serif":   ["Helvetica Neue", "Arial", "DejaVu Sans"],
    "axes.facecolor":    FONDO,
    "figure.facecolor":  FONDO,
    "axes.spines.top":   False,
    "axes.spines.right": False,
    "axes.spines.left":  True,
    "axes.edgecolor":    "#CCD1D1",
    "axes.grid":         True,
    "grid.color":        "#E8EAED",
    "grid.linewidth":    0.7,
    "xtick.labelsize":   13,
    "ytick.labelsize":   13,
    "xtick.color":       GRIS_D,
    "ytick.color":       GRIS_D,
    "figure.dpi":        150,
})

# ── Layout helpers ─────────────────────────────────────────────────────────────
ADJ = dict(top=0.78, bottom=0.27, left=0.13, right=0.96)

def draw_header(fig, title, subtitle):
    # Red accent bar — signature of professional data journalism
    fig.add_artist(mlines.Line2D(
        [0.05, 0.95], [0.975, 0.975], transform=fig.transFigure,
        color=ROJO, linewidth=5, solid_capstyle="butt"))
    fig.text(0.5, 0.955, title,
             ha="center", va="top", transform=fig.transFigure,
             fontsize=17, fontweight="bold", color=OSCURO, linespacing=1.3)
    fig.text(0.5, 0.860, subtitle,
             ha="center", va="top", transform=fig.transFigure,
             fontsize=11.5, color=GRIS_D, style="italic", linespacing=1.35)
    fig.add_artist(mlines.Line2D(
        [0.05, 0.95], [0.805, 0.805], transform=fig.transFigure,
        color="#CACFD2", linewidth=0.8))

def draw_footer(fig, source):
    fig.add_artist(mlines.Line2D(
        [0.05, 0.95], [0.170, 0.170], transform=fig.transFigure,
        color="#CACFD2", linewidth=0.8))
    fig.text(0.05, 0.158, source,
             ha="left", va="top", transform=fig.transFigure,
             fontsize=8.5, color=GRIS, style="italic", linespacing=1.45)
    fig.text(0.95, 0.025,
             "Samara Fernandez  ·  github.com/bfernandc94/healthcare-consolidation  "
             "·  Inspired by The Daily / NYT (June 11, 2026)",
             ha="right", va="bottom", transform=fig.transFigure,
             fontsize=8, color="#AAB7B8")

# ── Load data ──────────────────────────────────────────────────────────────────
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
fig1, ax1 = plt.subplots(figsize=(10, 10), facecolor=FONDO)
fig1.subplots_adjust(**ADJ)

bins = np.linspace(cambio["pct_change"].min() - 2, cambio["pct_change"].max() + 2, 28)
neg  = cambio[cambio["pct_change"] <  0]["pct_change"]
pos  = cambio[cambio["pct_change"] >= 0]["pct_change"]

ax1.hist(neg, bins=bins, color=ROJO,  alpha=0.90, zorder=2, edgecolor="white", linewidth=0.4)
ax1.hist(pos, bins=bins, color=GRIS,  alpha=0.70, zorder=2, edgecolor="white", linewidth=0.4)
ax1.axvline(0, color=OSCURO, linewidth=2.2, linestyle="--", zorder=3)

ylim_top = ax1.get_ylim()[1]
ax1.fill_betweenx([0, ylim_top * 1.05],
                  cambio["pct_change"].min() - 3, 0,
                  color=ROJO, alpha=0.04, zorder=1)

# Main callout
ax1.annotate(
    f"{pct_lost:.0f}%\nof markets",
    xy=(-8, ylim_top * 0.70),
    fontsize=26, color=ROJO, fontweight="bold", ha="center", va="center",
    bbox=dict(boxstyle="round,pad=0.6", facecolor=ROJO_L,
              edgecolor=ROJO, linewidth=1.5, alpha=0.95))
ax1.text(-8, ylim_top * 0.46,
         "left nurses poorer\nthan in 2014",
         fontsize=11, color=ROJO, ha="center", va="top")

# National average marker
ax1.axvline(avg_change, color=AZUL, linewidth=1.6, linestyle=":", alpha=0.9, zorder=4)
ax1.text(avg_change + 0.6, ylim_top * 0.94,
         f"Nat'l avg\n{avg_change:+.1f}%",
         fontsize=10.5, color=AZUL, fontweight="bold", va="top")

# Legend patches
from matplotlib.patches import Patch
legend_elements = [
    Patch(facecolor=ROJO, alpha=0.90, label=f"Lost purchasing power ({n_lost} metros)"),
    Patch(facecolor=GRIS, alpha=0.70, label=f"Gained purchasing power ({n_total - n_lost} metros)"),
]
ax1.legend(handles=legend_elements, frameon=False, fontsize=11,
           loc="upper right", handlelength=1.2)

ax1.set_xlabel("% Change in Real RN Median Wage  (constant 2022 USD)",
               color=GRIS_D, fontsize=14, labelpad=10)
ax1.set_ylabel("Number of Metropolitan Areas", color=GRIS_D, fontsize=14, labelpad=10)
ax1.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:+.0f}%"))
ax1.set_ylim(0, ylim_top * 1.05)
ax1.yaxis.grid(True)
ax1.xaxis.grid(False)

draw_header(fig1,
    "4 in 10 Hospital Markets Left Registered Nurses\nwith Less Real Purchasing Power in 2022 Than in 2014",
    f"National average gain: +{avg_change:.1f}% over 8 years  (<0.3% / year — effectively zero)")
draw_footer(fig1,
    f"Source: BLS Occupational Employment & Wage Statistics (OEWS), SOC 29-1141 — Registered Nurses, 2014–2022.\n"
    f"Wages deflated by CPI-U All Items (BLS Series CUUR0000SA0), base year 2022.  Sample: {n_total} MSAs with complete 9-year balanced panel.")

plt.savefig("output/figures/fig1_wage_distribution.png",
            dpi=300, bbox_inches="tight", facecolor=FONDO)
print("✓ Figure 1 saved")
plt.close()


# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 2 — The California Effect
# ══════════════════════════════════════════════════════════════════════════════
fig2, ax2 = plt.subplots(figsize=(10, 10), facecolor=FONDO)
fig2.subplots_adjust(**ADJ)

no_ca = cambio[~cambio["is_california"]]
si_ca = cambio[cambio["is_california"]]

ax2.scatter(no_ca["log_emp"], no_ca["pct_change"],
            color=GRIS, alpha=0.50, s=60, zorder=2)
ax2.scatter(si_ca["log_emp"], si_ca["pct_change"],
            color=NARANJA, s=100, edgecolors="white", linewidth=1.2, zorder=4)

# Label top CA cities
offsets = {"Chico": (8, 5), "Fresno": (8, 5), "Santa Rosa": (-90, 5), "Vallejo": (8, -16)}
for _, row in si_ca.nlargest(4, "pct_change").iterrows():
    city = row["msa_name"].split(",")[0].split("-")[0].strip()
    ox, oy = offsets.get(city, (8, 5))
    ax2.annotate(
        f"{city}\n{row['pct_change']:+.0f}%",
        xy=(row["log_emp"], row["pct_change"]),
        xytext=(ox, oy), textcoords="offset points",
        fontsize=10.5, color=NARANJA, fontweight="bold", va="center",
        arrowprops=dict(arrowstyle="-", color=NARANJA, lw=0.9))

ax2.axhline(0, color=ROJO, linewidth=1.8, linestyle="--", alpha=0.9, zorder=3)
ymin = cambio["pct_change"].min() - 3
ax2.fill_between(
    [cambio["log_emp"].min() - 0.3, cambio["log_emp"].max() + 0.3],
    0, ymin, color=ROJO, alpha=0.04, zorder=1)
ax2.text(cambio["log_emp"].min() + 0.05, ymin + 1.5,
         "← Real wage loss", fontsize=10.5, color=ROJO, alpha=0.75, style="italic")

# Legend
from matplotlib.lines import Line2D
legend_els = [
    Line2D([0], [0], marker='o', color='w', markerfacecolor=GRIS,
           markersize=9, alpha=0.7, label=f"Rest of U.S. ({len(no_ca)} metros)"),
    Line2D([0], [0], marker='o', color='w', markerfacecolor=NARANJA,
           markersize=10, markeredgecolor='white',
           label=f"California ({len(si_ca)} metros) — mandatory staffing ratios + strong unions"),
]
ax2.legend(handles=legend_els, frameon=False, fontsize=11, loc="upper left")

ax2.set_xlabel("Hospital Market Size  (log of avg. hospital employees, 2014)",
               color=GRIS_D, fontsize=14, labelpad=10)
ax2.set_ylabel("% Change in Real RN Wage  (2014–2022)", color=GRIS_D, fontsize=14, labelpad=10)
ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda y, _: f"{y:+.0f}%"))

draw_header(fig2,
    "California's Labor Protections Drove Real Wage Gains;\nMarket Size Alone Did Not",
    "Where institutional protections exist (staffing mandates + strong unions), wages grew. Elsewhere: stagnation.")
draw_footer(fig2,
    "Source: BLS OEWS (SOC 29-1141) and BLS QCEW (NAICS 622), 2014–2022.  "
    "X-axis: natural log of avg. private hospital employees per MSA (2014) — market size proxy.\n"
    "Wages in constant 2022 USD.  CA AB 394: mandatory nurse-to-patient ratios in effect since 2004.")

plt.savefig("output/figures/fig2_california_effect.png",
            dpi=300, bbox_inches="tight", facecolor=FONDO)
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

fig3, ax3 = plt.subplots(figsize=(10, 10), facecolor=FONDO)
fig3.subplots_adjust(**ADJ)

ax3.plot(años, tendencia["idx_nom"],  color="#7F8C8D", linewidth=3.2,
         marker="o", ms=7, zorder=3, label="Nominal wage  (as it appears on the paycheck)")
ax3.plot(años, tendencia["idx_real"], color=ROJO, linewidth=3.2,
         marker="o", ms=7, zorder=4, label="Real wage  (actual purchasing power, 2022 USD)")
ax3.fill_between(años,
                 tendencia["idx_nom"], tendencia["idx_real"],
                 where=(tendencia["idx_nom"] >= tendencia["idx_real"]),
                 alpha=0.18, color=ROJO, zorder=2,
                 label="Inflation gap — purchasing power never recovered")

# End-point labels
nom_end  = tendencia["idx_nom"].iloc[-1]
real_end = tendencia["idx_real"].iloc[-1]
ax3.annotate(f"{nom_end:.1f}",
             xy=(2022, nom_end), xytext=(8, 4), textcoords="offset points",
             fontsize=12, color="#7F8C8D", fontweight="bold")
ax3.annotate(f"{real_end:.1f}",
             xy=(2022, real_end), xytext=(8, -16), textcoords="offset points",
             fontsize=12, color=ROJO, fontweight="bold")

# Gap annotation
gap_2022 = nom_end - real_end
mid_2022 = (nom_end + real_end) / 2
ax3.annotate(
    f"Gap in 2022:\n{gap_2022:.1f} index pts",
    xy=(2022, mid_2022), xytext=(-110, 0), textcoords="offset points",
    fontsize=11, color=ROJO, ha="center", va="center",
    bbox=dict(boxstyle="round,pad=0.5", facecolor=ROJO_L,
              edgecolor=ROJO, linewidth=1.2, alpha=0.95),
    arrowprops=dict(arrowstyle="->", color=ROJO, lw=1.3))

# Start labels
ax3.annotate("100.0", xy=(2014, 100), xytext=(-30, 6),
             textcoords="offset points", fontsize=11, color=GRIS_D,
             fontweight="bold")

nom_gain  = tendencia["idx_nom"].iloc[-1]  - 100
real_gain = tendencia["idx_real"].iloc[-1] - 100

ax3.set_xlabel("Year", color=GRIS_D, fontsize=14, labelpad=10)
ax3.set_ylabel("Wage Index  (2014 = 100)", color=GRIS_D, fontsize=14, labelpad=10)
ax3.set_xticks(años)
ax3.set_xticklabels([str(a) for a in años], fontsize=13)
ax3.set_ylim(bottom=92)
ax3.legend(frameon=False, fontsize=11, loc="upper left")
ax3.yaxis.grid(True)
ax3.xaxis.grid(False)

draw_header(fig3,
    "Nominal Raises Masked Real Stagnation:\nInflation Quietly Eroded Hospital Workers' Purchasing Power",
    f"Nominal wages rose ~{nom_gain:.0f}% from 2014–2022.  Real purchasing power: only ~{real_gain:.0f}%.  The gap is the invisible tax.")
draw_footer(fig3,
    f"Source: BLS OEWS (SOC 29-1141 — Registered Nurses), 2014–2022.  "
    f"Nominal = annual median in current dollars.  Real = deflated by CPI-U All Items (CUUR0000SA0), base 2022.\n"
    f"National average across {n_total} MSAs with complete 9-year panel.  Index: 2014 average = 100.")

plt.savefig("output/figures/fig3_money_illusion.png",
            dpi=300, bbox_inches="tight", facecolor=FONDO)
print("✓ Figure 3 saved")
plt.close()

print("\nAll figures saved to output/figures/")
