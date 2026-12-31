# Experimental & Nonlinear FEA Validation of 3D-Printed Architected Pin Sandwich Cores

![Abaqus](https://img.shields.io/badge/FEA-Abaqus%2FExplicit%20%26%20Standard-0284c7?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.10%2B-1e40af?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-16a34a?style=flat-square)
![Status](https://img.shields.io/badge/Publication-Manuscript%20Under%20Review-d97706?style=flat-square)

## Overview
This repository provides a reproducible **experimental–numerical validation benchmark** for monolithic 3D-printed (FFF PLA) discrete-pin sandwich cores subjected to quasi-static flatwise compression (`45%` nominal core strain, `H0 = 20.0 mm`).

It accompanies an ongoing research manuscript investigating flatwise crushing mechanics, cross-shape calibration transfer, deformable-facesheet energy partitioning, analytical energy bounds, and post-yield torsional buckling across four equal-area FFF-printed PLA pin sandwich cores (`Circle`, `Square`, `45° Cross`, and `Clover`).

- **Tools & Stack:** Abaqus/Explicit, Abaqus/Standard (`*Static, nlgeom=YES`), Python (`NumPy`, `Pandas`, `Matplotlib`), SolidWorks, WDW-300E Universal Testing Machine (300 kN Class 1, Transcell DBSL-SJ-30t load cell)
- **Key Mechanics:** Large-strain J2 plasticity & softening/re-hardening, reduced- vs. full-integration element audits (`C3D8R` vs. `C3D8`), general self-contact, quasi-static energy balance (`ALLKE/ALLIE`), and specific energy absorption (`SEA`)

> **Publication Notice:** The accompanying journal manuscript is currently under peer review. This repository releases the **representative circular-pin validation benchmark**, datacheck-verified runnable Abaqus input decks, material calibration cards, and reproducible Python post-processing scripts. The complete 12-specimen experimental dataset and full parametric FE suites will be released upon publication.

---

## Repository Structure
```text
3d-printed-architected-pins-fea/
├── README.md                              # Project overview, methodology, and validation summary
├── LICENSE                                # MIT License
├── requirements.txt                       # Python dependencies (numpy, pandas, matplotlib)
├── abaqus_models/
│   ├── pin_quasistatic_explicit.inp       # Runnable Abaqus/Explicit deck (C3D8R, Enhanced HG, Smooth Step)
│   ├── pin_quasistatic_implicit_c3d8.inp  # Runnable Abaqus/Standard deck (*Static, C3D8, 0.00% HG, 0x MS)
│   └── material_calibration.txt           # Elastic + piecewise-linear true stress–plastic strain J2 cards
├── experimental_data/
│   ├── exp_force_disp_sample.csv          # Circle baseline ASTM C365 toe-compensated F–δ curve (N, mm)
│   ├── fea_force_disp_sample.csv          # Abaqus/Explicit (C3D8R) Circle F–δ curve (N, mm)
│   ├── fea_implicit_c3d8_sample.csv       # Abaqus/Standard (C3D8) base & re-hardening F–δ curves (N, mm)
│   └── energy_balance_summary.csv         # ALLWK, ALLIE, ALLPD, ALLAE, ALLKE/ALLIE, ALLAE/ALLIE audit
├── scripts/
│   ├── validate_exp_vs_fea.py             # Generates 300-DPI validation plot & computes P_init / EA / SEA errors
│   └── plot_energy_balance.py             # Generates 300-DPI quasi-static & hourglass energy audit plot
└── figures/
    ├── exp_vs_fea_validation.png          # Experimental vs. Explicit & Implicit FEA validation (300 DPI)
    └── energy_balance_check.png           # ALLKE/ALLIE << 5% & C3D8R vs. C3D8 0%-HG audit (300 DPI)
```

---

## Methodology
1. **Additive Manufacturing & Quasi-Static Compression:**
   - Monolithic `2 × 2` pin-core sandwich panels (`40.0 × 40.0 × 3.0 mm` facesheets, `H0 = 20.0 mm` core, equal pin area `A_pin = 113.10 mm²`) fabricated via FFF in neat PLA (`0.40 mm` nozzle, `210 °C`, `0.20 mm` layer height, `100% [±45°]` infill).
   - Tested flatwise at `2.0 mm/min` between PTFE-lubricated steel platens over a uniform `9.00 mm` ASTM C365 toe-compensated stroke (`ε_nom = 45.0%`).
2. **Nonlinear Quasi-Static FEA (`Abaqus/Explicit` & `Abaqus/Standard`):**
   - **Explicit (`C3D8R`):** 8-node linear hexahedra with **Enhanced Hourglass Control**, **General Contact** (`μ = 0.20`, hard normal behavior), **Smooth-Step** velocity ramp over `1.0 s`, and selective **Fixed Mass Scaling** (`dt = 1.0e-5 s`, `Below min`).
   - **Implicit Cross-Check (`C3D8`):** Full-integration selectively reduced B-bar hexahedra (`*Static, nlgeom=YES`, `0.00%` hourglass energy, `0×` mass scaling, `ALLSD/ALLIE ≤ 0.34%`) confirming dynamic-inertia invariance and isolating hourglass-vs-hardening effects.
3. **Energy Balance & Mesh Verification:**
   - Peak kinetic-to-internal energy ratio stays **200× below** the 5% quasi-static ceiling (`ALLKE/ALLIE ≤ 0.024%` across all baseline explicit runs).
   - Artificial hourglass energy stays at `3.67%` for circular `C3D8R` and is explicitly bounded by `0.00%`-HG `C3D8` pairings across every baseline topology (`Circle`, `Square`, `45° Cross`, `Clover`).

---

## Key Validation Results

### 1. Force–Displacement Validation (Circle Benchmark)
![Experimental vs FEA Validation](figures/exp_vs_fea_validation.png)

| Model / Topology (2×2 Panel, 9.00 mm Stroke) | Initial Yield, `P_init` (kN) | Absorbed Energy, `EA` (J) | Panel `SEA` (kJ/kg) | Relative `EA` Error vs. Exp |
| :--- | :---: | :---: | :---: | :---: |
| **Circle — Experimental Mean (`n = 3`, ASTM C365)** | `23.46 ± 0.11` | `202.24 ± 0.89` | `8.79 ± 0.04` | — |
| **Circle — Abaqus/Explicit (`C3D8R`, Base)** | `24.04` (`+2.46%`) | `197.38` | `8.58` | **`−2.40%`** |
| **Circle — Abaqus/Standard (`C3D8`, 0% HG Base)** | `24.01` (`+2.36%`) | `187.93` | `8.17` | `−7.08%` |
| **Circle — Abaqus/Standard (`C3D8`, 0% HG Re-hard.)** | `24.01` (`+2.36%`) | `205.44` | `8.93` | **`+1.58%`** |
| **Square — Blind Transfer (`C3D8R` / Imp. `C3D8` Re-hard.)** | `24.09` / `24.06` | `203.13` / `207.68` | `8.83` / `9.03` | **`−4.02%` / `−1.88%`** |
| **45° Cross — Blind Transfer (`C3D8R`)** | `23.93` (`−5.56%`) | `207.91` | `9.04` | **`−0.91%`** |

### 2. Quasi-Static Inertia & Hourglass Energy Audit
![Energy Balance Audit](figures/energy_balance_check.png)

---

## How to Reproduce

### 1. Reproduce the Validation & Energy-Audit Plots (Python)
```bash
pip install -r requirements.txt
python scripts/validate_exp_vs_fea.py
python scripts/plot_energy_balance.py
```

### 2. Run the Abaqus Single-Pin Unit-Cell Models
Both `.inp` decks are datacheck-verified for Abaqus 2024 (consistent `mm–N–MPa–tonne` unit system; multiply single-pin `RF3` and `ALLWK` by `4` for the 4-pin panel):
```bash
# Abaqus/Explicit (C3D8R, Enhanced Hourglass, Smooth Step, Selective Mass Scaling)
abaqus job=pin_explicit input=abaqus_models/pin_quasistatic_explicit.inp cpus=4 interactive

# Abaqus/Standard Implicit (C3D8, 0.00% Hourglass, 0x Mass Scaling)
abaqus job=pin_implicit input=abaqus_models/pin_quasistatic_implicit_c3d8.inp cpus=4 interactive
```

---

## Author
**Ali Rezanejad** — Mechanical Engineering | Computational Mechanics, Nonlinear FEA & Additive Manufacturing  
- **LinkedIn:** [linkedin.com/in/ali-rezanejad-565b72240](https://www.linkedin.com/in/ali-rezanejad-565b72240)  
- **Google Scholar:** [Google Scholar Profile](https://scholar.google.com/citations?user=9dMtVdYAAAAJ&hl=fa)  
- **Email:** `alirezanejad20@outlook.com`

## License
Released under the [MIT License](LICENSE).
