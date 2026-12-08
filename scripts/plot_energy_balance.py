"""Energy Balance & Hourglass Verification Plot (Abaqus/Explicit vs. Abaqus/Standard C3D8).

Reproduces figures/energy_balance_check.png (300 DPI) verifying:
  (a) Quasi-static kinetic-to-internal energy ratio (ALLKE / ALLIE << 5% criterion)
  (b) Artificial hourglass ratio (ALLAE / ALLIE) in C3D8R vs. full-integration C3D8 (0.00% HG)
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parent.parent
DATA_PATH = BASE / "experimental_data" / "energy_balance_summary.csv"
OUT_FIG = BASE / "figures" / "energy_balance_check.png"
OUT_FIG.parent.mkdir(parents=True, exist_ok=True)


def main() -> None:
    df = pd.read_csv(DATA_PATH)
    c8r = df[df["element"] == "C3D8R"].reset_index(drop=True)
    imp = df[df["solver"] == "Abaqus/Standard"].reset_index(drop=True)

    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "DejaVu Serif"],
        "font.size": 10.5,
        "axes.linewidth": 1.15,
    })
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.7), dpi=300, facecolor="#FFFFFF")

    # Panel (a): ALLKE / ALLIE quasi-static check across C3D8R models + Implicit reference
    labels_a = ["Circle\n(C3D8R)", "Square\n(C3D8R)", "45° Cross\n(C3D8R)", "Clover\n(C3D8R)", "Implicit\nC3D8 (*Static)"]
    ke_vals = list(c8r["KE_over_IE_pct"].values) + [0.0]
    cols_a = ["#1E40AF", "#991B1B", "#B45309", "#166534", "#475569"]

    x_a = np.arange(len(labels_a))
    bars_a = ax1.bar(x_a, ke_vals, width=0.56, color=cols_a, edgecolor="#0F172A", lw=0.9, alpha=0.92)
    ax1.axhline(5.0, color="#DC2626", ls="--", lw=1.6, label="Quasi-Static Limit (5.0%)")
    for b, v in zip(bars_a, ke_vals):
        ax1.text(b.get_x() + b.get_width() / 2, v + 0.14, f"{v:.3f}%", ha="center", va="bottom", fontsize=9.2, fontweight="bold")
    ax1.set_xticks(x_a)
    ax1.set_xticklabels(labels_a, fontsize=9.5, fontweight="bold")
    ax1.set_ylim(0.0, 5.8)
    ax1.set_ylabel(r"Peak Kinetic / Internal Energy, $\mathrm{ALLKE}/\mathrm{ALLIE}$ (%)", fontsize=10.5, fontweight="bold")
    ax1.set_title(r"(a) Quasi-Static Inertia Audit ($\mathrm{ALLKE}/\mathrm{ALLIE} \ll 5\%$)", fontsize=11.5, fontweight="bold", loc="left", pad=8)
    ax1.grid(True, axis="y", ls=":", color="#CBD5E1", alpha=0.75)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="center right", fontsize=9.5, frameon=True, facecolor="#FFFFFF")

    # Panel (b): Hourglass ratio ALLAE / ALLIE in C3D8R vs paired C3D8 (0.00% HG) + Implicit ALLSD
    labels_b = ["Circle", "Square", "45° Cross", "Clover"]
    hg_c8r = c8r["AE_over_IE_pct"].values
    hg_c8 = np.zeros(len(labels_b))
    x_b = np.arange(len(labels_b))
    bw = 0.36

    b1 = ax2.bar(x_b - bw / 2, hg_c8r, bw, color="#0284C7", edgecolor="#0F172A", lw=0.9, label="Explicit C3D8R (Enhanced HG)")
    b2 = ax2.bar(x_b + bw / 2, hg_c8, bw, color="#16A34A", edgecolor="#0F172A", lw=0.9, hatch="///", label="Paired Full-Int. C3D8 (0.00% HG)")
    ax2.axhline(5.0, color="#D97706", ls="--", lw=1.5, label="5.0% C3D8R Audit Threshold")
    for b, v in zip(b1, hg_c8r):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.18, f"{v:.2f}%", ha="center", va="bottom", fontsize=9.2, fontweight="bold", color="#0369A1")
    for b in b2:
        ax2.text(b.get_x() + b.get_width() / 2, 0.18, "0.00%", ha="center", va="bottom", fontsize=8.8, fontweight="bold", color="#15803D")

    ax2.set_xticks(x_b)
    ax2.set_xticklabels(labels_b, fontsize=10.2, fontweight="bold")
    ax2.set_ylim(0.0, 9.2)
    ax2.set_ylabel(r"Artificial Hourglass / Internal Energy, $\mathrm{ALLAE}/\mathrm{ALLIE}$ (%)", fontsize=10.5, fontweight="bold")
    ax2.set_title("(b) Hourglass Control & Full-Integration C3D8 Pairing", fontsize=11.5, fontweight="bold", loc="left", pad=8)
    ax2.grid(True, axis="y", ls=":", color="#CBD5E1", alpha=0.75)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="upper left", fontsize=9.2, frameon=True, facecolor="#FFFFFF")

    max_sd = imp["SD_over_IE_pct"].max()
    ax2.text(
        0.98, 0.96, f"Implicit C3D8 (*Static):\n0.00% HG | 0× Mass Scaling\nALLSD/ALLIE ≤ {max_sd:.2f}%",
        transform=ax2.transAxes, ha="right", va="top", fontsize=8.5, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#F8FAFC", edgecolor="#94A3B8", lw=0.9),
    )

    plt.tight_layout(pad=1.2)
    plt.savefig(OUT_FIG, dpi=300)
    print(f"Saved energy balance figure to: {OUT_FIG}")


if __name__ == "__main__":
    main()
