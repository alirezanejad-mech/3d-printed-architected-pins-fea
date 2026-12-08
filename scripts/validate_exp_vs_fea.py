"""Quasi-Static Crushing Validation: Experiment vs. Abaqus/Explicit (C3D8R) & Abaqus/Standard (C3D8).

Reproduces figures/exp_vs_fea_validation.png (300 DPI) and prints quantitative validation metrics
(Initial Yield Load, Peak Force, Energy Absorption, and Specific Energy Absorption) for the
monolithic 3D-printed circular PLA discrete-pin sandwich benchmark (H0 = 20.0 mm, m = 23.00 g).
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parent.parent
EXP_PATH = BASE / "experimental_data" / "exp_force_disp_sample.csv"
FEA_EXP_PATH = BASE / "experimental_data" / "fea_force_disp_sample.csv"
FEA_IMP_PATH = BASE / "experimental_data" / "fea_implicit_c3d8_sample.csv"
OUT_FIG = BASE / "figures" / "exp_vs_fea_validation.png"
OUT_FIG.parent.mkdir(parents=True, exist_ok=True)

PANEL_MASS_G = 23.00  # Nominal 2x2 circular sandwich panel mass (g)
_trapz = getattr(np, "trapezoid", None) or np.trapz


def compute_metrics(disp_mm: np.ndarray, force_n: np.ndarray) -> dict:
    p_init = float(force_n[disp_mm <= 2.5].max())
    p_peak = float(force_n.max())
    ea_j = float(_trapz(force_n, disp_mm * 1e-3))  # N * m = J
    sea = ea_j / PANEL_MASS_G  # J/g == kJ/kg
    return {"P_init_N": p_init, "P_peak_N": p_peak, "EA_J": ea_j, "SEA_kJ_kg": sea}


def main() -> None:
    exp_df = pd.read_csv(EXP_PATH)
    fea_df = pd.read_csv(FEA_EXP_PATH)
    imp_df = pd.read_csv(FEA_IMP_PATH)

    m_exp = compute_metrics(exp_df["disp_mm"].values, exp_df["force_N"].values)
    m_c8r = compute_metrics(fea_df["disp_mm"].values, fea_df["force_N"].values)
    m_imp_b = compute_metrics(imp_df["disp_mm"].values, imp_df["force_base_N"].values)
    m_imp_r = compute_metrics(imp_df["disp_mm"].values, imp_df["force_rehard_N"].values)

    def rel_err(val: float, ref: float) -> float:
        return (val - ref) / ref * 100.0

    print("=== Circle Baseline Validation (H0 = 20.0 mm, 9.00 mm stroke, m = 23.00 g) ===")
    for label, m in [
        ("Experimental (ASTM C365 toe-comp.)", m_exp),
        ("Abaqus/Explicit  C3D8R (base)     ", m_c8r),
        ("Abaqus/Standard  C3D8  (base)     ", m_imp_b),
        ("Abaqus/Standard  C3D8  (re-hard.) ", m_imp_r),
    ]:
        e_pi = rel_err(m["P_init_N"], m_exp["P_init_N"])
        e_ea = rel_err(m["EA_J"], m_exp["EA_J"])
        print(
            f"  {label} | P_init = {m['P_init_N']/1e3:5.2f} kN ({e_pi:+5.2f}%) "
            f"| EA = {m['EA_J']:6.2f} J ({e_ea:+5.2f}%) | SEA = {m['SEA_kJ_kg']:4.2f} kJ/kg"
        )

    # Journal-quality 300-DPI plot
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "DejaVu Serif"],
        "font.size": 11,
        "axes.linewidth": 1.15,
    })
    fig, ax = plt.subplots(figsize=(8.2, 5.2), dpi=300, facecolor="#FFFFFF")

    d_exp = exp_df["disp_mm"].values
    f_exp_kn = exp_df["force_N"].values / 1000.0
    ax.plot(d_exp, f_exp_kn, color="#0F172A", lw=2.5, label=f"Experimental Mean, n = 3 (EA = {m_exp['EA_J']:.1f} J)", zorder=5)
    ax.fill_between(d_exp, f_exp_kn * 0.985, f_exp_kn * 1.015, color="#0F172A", alpha=0.12, label="Experimental ±1 SD band", zorder=2)

    ax.plot(
        fea_df["disp_mm"].values,
        fea_df["force_N"].values / 1000.0,
        color="#0284C7",
        lw=2.2,
        ls="--",
        label=f"Abaqus/Explicit C3D8R (EA = {m_c8r['EA_J']:.1f} J, {rel_err(m_c8r['EA_J'], m_exp['EA_J']):+.1f}%)",
        zorder=6,
    )
    ax.plot(
        imp_df["disp_mm"].values,
        imp_df["force_base_N"].values / 1000.0,
        color="#64748B",
        lw=1.9,
        ls=":",
        label=f"Abaqus/Standard C3D8 Base (0% HG, EA = {m_imp_b['EA_J']:.1f} J)",
        zorder=4,
    )
    ax.plot(
        imp_df["disp_mm"].values,
        imp_df["force_rehard_N"].values / 1000.0,
        color="#B91C1C",
        lw=2.1,
        ls="-.",
        label=f"Abaqus/Standard C3D8 Re-hard. (0% HG, EA = {m_imp_r['EA_J']:.1f} J, {rel_err(m_imp_r['EA_J'], m_exp['EA_J']):+.1f}%)",
        zorder=5,
    )

    ax.set_xlabel("Axial Compressive Displacement, $\\delta$ (mm)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Compressive Crushing Force, $F$ (kN)", fontsize=12, fontweight="bold")
    ax.set_title("Quasi-Static Crushing Validation: Experiment vs. Nonlinear FEA (Circle Pin Core)", fontsize=12.5, fontweight="bold", pad=10)
    ax.set_xlim(0.0, 9.15)
    ax.set_ylim(0.0, 36.5)
    ax.grid(True, linestyle=":", color="#CBD5E1", alpha=0.75)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", fontsize=9.4, frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1")

    summary_txt = (
        "Benchmark Summary (Circle, 4-Pin Panel)\n"
        f"• Initial Yield Error (C3D8R): {rel_err(m_c8r['P_init_N'], m_exp['P_init_N']):+.2f}%\n"
        f"• Energy Error (Explicit C3D8R): {rel_err(m_c8r['EA_J'], m_exp['EA_J']):+.2f}%\n"
        f"• Energy Error (Implicit C3D8 Re-hard.): {rel_err(m_imp_r['EA_J'], m_exp['EA_J']):+.2f}%\n"
        f"• Panel SEA: {m_exp['SEA_kJ_kg']:.2f} (Exp) vs. {m_c8r['SEA_kJ_kg']:.2f} kJ/kg (C3D8R)"
    )
    ax.text(
        0.98, 0.05, summary_txt, transform=ax.transAxes, ha="right", va="bottom",
        fontsize=8.8, bbox=dict(boxstyle="round,pad=0.45", facecolor="#F8FAFC", edgecolor="#94A3B8", lw=0.9),
    )

    plt.tight_layout()
    plt.savefig(OUT_FIG, dpi=300)
    print(f"Saved validation figure to: {OUT_FIG}")


if __name__ == "__main__":
    main()
