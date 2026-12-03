"""
Stage 5 Reproducible Computational Pipeline.

Runs:
  1. Solver cross-check (RK4 vs DOP853 precision & conservation verification).
  2. Multi-start Negative Binomial MLE calibration across nested model suite:
       - M3_SV1V2EIR ablation ladder: B0 -> B1 -> B2 -> B3_R1 & B3_R2
       - Structural comparison: M2_SEIR (B3_R1, B3_R2) and M1_SIR (B3_R1, B3_R2)
  3. Residual diagnostics & model selection ranking (AICc, AIC, BIC, RMSE, MAE).
  4. Prospective policy scenario simulations (2022-2026) & Rc contour boundary.
  5. Exports structured CSV/JSON tables and 300-dpi figures to 05_COMPUTATIONAL/results/.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import nbinom

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from importlib import import_module
dl = import_module("05_COMPUTATIONAL.src.data_loader")
md = import_module("05_COMPUTATIONAL.src.models")
est = import_module("05_COMPUTATIONAL.src.estimation")

RES_DIR = ROOT / "05_COMPUTATIONAL" / "results"
RES_DIR.mkdir(parents=True, exist_ok=True)

SEED = 20261202


def configure_plot_style() -> None:
    sns.set_theme(style="whitegrid", context="paper")
    plt.rcParams.update({
        "figure.dpi": 300,
        "savefig.dpi": 300,
        "font.size": 9.5,
        "axes.titlesize": 10.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 9.5,
        "legend.fontsize": 8.5,
        "xtick.labelsize": 8.5,
        "ytick.labelsize": 8.5,
        "figure.titlesize": 12.0,
        "figure.titleweight": "bold",
    })


def build_model_suite() -> list[est.ModelSpec]:
    return [
        est.ModelSpec("M3_B0", "M3_SV1V2EIR", "B0", "R0", "SV1V2EIR baseline konstan (tanpa musiman, SIA, COVID)"),
        est.ModelSpec("M3_B1", "M3_SV1V2EIR", "B1", "R0", "SV1V2EIR + musiman tahunan"),
        est.ModelSpec("M3_B2", "M3_SV1V2EIR", "B2", "R0", "SV1V2EIR + musiman + SIA 2017–2018"),
        est.ModelSpec("M3_B3_R1", "M3_SV1V2EIR", "B3", "R1", "SV1V2EIR penuh (pandemi supresi transmisi beta)"),
        est.ModelSpec("M3_B3_R2", "M3_SV1V2EIR", "B3", "R2", "SV1V2EIR penuh (pandemi supresi pelaporan rho)"),
        est.ModelSpec("M2_B3_R1", "M2_SEIR", "B3", "R1", "SEIR teragregasi penuh (pandemi supresi beta)"),
        est.ModelSpec("M2_B3_R2", "M2_SEIR", "B3", "R2", "SEIR teragregasi penuh (pandemi supresi rho)"),
        est.ModelSpec("M1_B3_R1", "M1_SIR", "B3", "R1", "SIR teragregasi tanpa laten E (pandemi supresi beta)"),
        est.ModelSpec("M1_B3_R2", "M1_SIR", "B3", "R2", "SIR teragregasi tanpa laten E (pandemi supresi rho)"),
    ]


def negbin_predictive_intervals(mu: np.ndarray, k_disp: float, alpha: float = 0.05) -> tuple[np.ndarray, np.ndarray]:
    """Return lower and upper predictive quantiles of NegBin(mu, k_disp)."""
    p = k_disp / (k_disp + np.maximum(mu, 1e-12))
    lo = nbinom.ppf(alpha / 2.0, k_disp, p)
    hi = nbinom.ppf(1.0 - alpha / 2.0, k_disp, p)
    return lo, hi


def plot_model_comparison(fits: dict[str, est.FitResult], data: dl.IndonesiaMeaslesData) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 5.0), gridspec_kw={"width_ratios": [1.35, 1.0]})

    # Left: Monthly fits comparing M1, M2, M3 winning regime and M3_B0
    ax = axes[0]
    t_idx = np.arange(len(data.year_month))
    ax.plot(t_idx, data.observed_cases, "o-", color="#1f2937", lw=1.6, ms=3.2, label="Observasi Kemenkes (Suspek)", zorder=5)

    best_r2 = min([fits["M1_B3_R2"], fits["M2_B3_R2"], fits["M3_B3_R2"]], key=lambda f: f.aicc)
    compare_list = [
        ("M3_B0", "M3 Baseline Konstan (B0)", "#9ca3af", "--", 1.3),
        ("M3_B3_R1", "M3 Pandemi Supresi beta (R1)", "#d97706", "-.", 1.5),
        ("M1_B3_R2", "M1 SIR (R2)", "#2563eb", ":", 1.5),
        ("M2_B3_R2", "M2 SEIR (R2)", "#059669", "--", 1.6),
        ("M3_B3_R2", "M3 SV1V2EIR (R2)", "#dc2626", "-", 2.0),
    ]
    for key, lbl, col, ls, lw in compare_list:
        f = fits[key]
        ax.plot(t_idx, f.sim_dop853.expected_cases_monthly, linestyle=ls, color=col, lw=lw, label=f"{lbl} (AICc={f.aicc:.1f})")

    ax.axvspan(39, 56, color="#fee2e2", alpha=0.45, label="Disrupsi COVID-19 (Apr 2020–Sep 2021)")
    ax.set_xticks([0, 12, 24, 36, 48, 59])
    ax.set_xticklabels(["2017-01", "2018-01", "2019-01", "2020-01", "2021-01", "2021-12"])
    ax.set_ylabel("Kasus Suspek Campak / Bulan (Jiwa)")
    ax.set_xlabel("Bulan Pengamatan")
    ax.set_title("A. Kecocokan Deret Waktu Lintas Struktur & Rezim (2017–2021)")
    ax.legend(loc="upper right", frameon=True, fontsize=7.6)

    # Right: AICc bar chart ranked
    ax2 = axes[1]
    ordered = sorted(fits.values(), key=lambda f: f.aicc)
    ids = [f.spec.spec_id for f in ordered]
    aiccs = [f.aicc for f in ordered]
    min_aicc = min(aiccs)
    delta_aicc = [val - min_aicc for val in aiccs]
    colors = ["#dc2626" if d == 0.0 else ("#2563eb" if "R2" in sid else "#9ca3af") for sid, d in zip(ids, delta_aicc)]

    y_pos = np.arange(len(ids))
    bars = ax2.barh(y_pos, delta_aicc, color=colors, edgecolor="#374151", linewidth=0.5)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(ids)
    ax2.invert_yaxis()
    ax2.set_xlabel("ΔAICc terhadap Model Terbaik (0 = Terbaik)")
    ax2.set_title("B. Peringkat Parsimoni Model (AICc)")
    for bar, da, aicc_val in zip(bars, delta_aicc, aiccs):
        ax2.text(da + 0.5, bar.get_y() + bar.get_height() / 2.0, f"+{da:.1f} ({aicc_val:.1f})", va="center", fontsize=7.8)
    ax2.set_xlim(0, max(delta_aicc) * 1.35 + 2.0)

    fig.suptitle("Perbandingan Model Matematis Bertingkat & Tangga Ablasi Indonesia (Stage 5)", y=1.02)
    fig.tight_layout()
    fig.savefig(RES_DIR / "fig_s5_01_model_comparison_aicc_fit.png", bbox_inches="tight")
    plt.close(fig)


def plot_selected_fit_diagnostics(best: est.FitResult, data: dl.IndonesiaMeaslesData) -> None:
    fig, axes = plt.subplots(3, 1, figsize=(11.5, 9.5), sharex=True, gridspec_kw={"height_ratios": [1.4, 0.85, 0.95]})
    t_idx = np.arange(len(data.year_month))
    mu = best.sim_dop853.expected_cases_monthly
    obs = data.observed_cases.astype(float)
    lo95, hi95 = negbin_predictive_intervals(mu, best.params.k_disp, alpha=0.05)

    # Panel A: Observed vs Expected + 95% NegBin PI
    ax = axes[0]
    ax.fill_between(t_idx, lo95, hi95, color="#bfdbfe", alpha=0.55, label="Interval Prediktif 95% Negative Binomial")
    ax.plot(t_idx, obs, "ko-", lw=1.4, ms=3.5, label="Kasus Suspek Terlapor (Kemenkes)")
    ax.plot(t_idx, mu, color="#dc2626", lw=2.0, label=f"Ekspektasi Model ({best.spec.spec_id}: LL={best.log_likelihood:.1f})")
    ax.axvspan(7, 8.9, color="#dcfce7", alpha=0.6, label="Kampanye MR Jawa (Ags–Sep 2017)")
    ax.axvspan(19, 23.9, color="#bbf7d0", alpha=0.5, label="Kampanye MR Luar Jawa (Ags–Des 2018)")
    ax.axvspan(39, 56.9, color="#fee2e2", alpha=0.45, label="Disrupsi Pandemi COVID-19 (Apr 2020–Sep 2021)")
    ax.set_ylabel("Kasus Bulanan (Jiwa)")
    ax.set_title(f"A. Kecocokan Kalibrasi Model Terpilih ({best.spec.spec_id}) pada 60 Bulan Nasional")
    ax.legend(loc="upper right", ncol=2, fontsize=7.8, frameon=True)

    # Panel B: Pearson standardized residuals
    ax = axes[1]
    sd_nb = np.sqrt(mu + (mu ** 2) / best.params.k_disp)
    pearson_res = (obs - mu) / sd_nb
    colors_res = ["#dc2626" if r > 0 else "#2563eb" for r in pearson_res]
    ax.bar(t_idx, pearson_res, color=colors_res, width=0.72, alpha=0.82)
    ax.axhline(0.0, color="#111827", lw=1.0)
    ax.axhline(2.0, color="#6b7280", ls="--", lw=0.9)
    ax.axhline(-2.0, color="#6b7280", ls="--", lw=0.9, label="Batas ±2 SD Pearson")
    ax.set_ylabel("Residual Pearson")
    ax.set_title(f"B. Diagnostik Residual Terstandar (Pearson chi2/df = {best.pearson_chi2_over_df:.2f}, RMSE = {best.rmse:.1f})")
    ax.legend(loc="upper right", fontsize=8.0)

    # Panel C: Instantaneous Rt(t)
    ax = axes[2]
    ax.plot(t_idx, best.sim_dop853.rt_monthly, color="#7c3aed", lw=2.0, label="Rt(t) Instan Terkalibrasi")
    ax.axhline(1.0, color="#dc2626", ls="--", lw=1.3, label="Ambang Kritis R = 1")
    ax.axvspan(39, 56.9, color="#fee2e2", alpha=0.35)
    ax.set_ylabel("Rt(t)")
    ax.set_xlabel("Periode Pengamatan (Bulan)")
    ax.set_title(f"C. Dinamika Bilangan Reproduksi Efektif Rt(t) (R0 Intrinsik = {best.r0_intrinsic:.2f}; Rc 2019 = {best.rc_2019:.2f})")
    ax.legend(loc="lower right", fontsize=8.2)
    ax.set_xticks([0, 6, 12, 18, 24, 30, 36, 42, 48, 54, 59])
    ax.set_xticklabels([data.year_month[idx] for idx in [0, 6, 12, 18, 24, 30, 36, 42, 48, 54, 59]], rotation=20)

    fig.tight_layout()
    fig.savefig(RES_DIR / "fig_s5_02_best_model_fit_and_rt.png", bbox_inches="tight")
    plt.close(fig)


def plot_compartment_dynamics(best: est.FitResult, data: dl.IndonesiaMeaslesData) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(12.8, 4.8))
    t_bounds = best.sim_dop853.t_boundaries
    states = best.sim_dop853.states_at_boundaries

    # Panel A: Susceptible & Vaccinated pool fractions (S, V1, V2, effective susceptibility)
    ax = axes[0]
    if best.spec.family == "M3_SV1V2EIR":
        s_arr, v1_arr, v2_arr, e_arr, i_arr, _ = [states[:, j] for j in range(6)]
        theta1 = 1.0 - float(data.anchored["eps1"])
        theta2 = 1.0 - float(data.anchored["eps2"])
        s_eff = s_arr + theta1 * v1_arr + theta2 * v2_arr
        ax.plot(t_bounds, 100.0 * s_arr, lw=1.8, color="#dc2626", label="s(t): Rentan Tanpa Vaksin")
        ax.plot(t_bounds, 100.0 * v1_arr, lw=1.8, color="#f59e0b", label="v1(t): MCV1 Saja (Dropout MCV2)")
        ax.plot(t_bounds, 100.0 * v2_arr, lw=1.8, color="#059669", label="v2(t): 2 Dosis Lengkap / SIA")
        ax.plot(t_bounds, 100.0 * s_eff, lw=2.2, ls="--", color="#111827", label="s_eff(t): Total Kerentanan Efektif")
    else:
        s_arr = states[:, 0]
        i_arr = states[:, 1] if best.spec.family == "M1_SIR" else states[:, 2]
        e_arr = None if best.spec.family == "M1_SIR" else states[:, 1]
        ax.plot(t_bounds, 100.0 * s_arr, lw=2.0, color="#dc2626", label="s_eff(t): Kerentanan Efektif")

    ax.set_xticks([0, 12, 24, 36, 48, 60])
    ax.set_xticklabels(["2017", "2018", "2019", "2020", "2021", "2022"])
    ax.set_ylabel("Persentase Populasi Nasional (%)")
    ax.set_xlabel("Tahun")
    ax.set_title("A. Evolusi Fraksi Rentan & Terproteksi Vaksin (2017–2021)")
    ax.legend(loc="best", fontsize=8.0)

    # Panel B: True active prevalence N(t)*I(t) + monthly new latent infections vs reported cases
    ax2 = axes[1]
    t_mid = np.arange(60) + 0.5
    pop_bounds = data.population_at(t_bounds)
    prev_active = pop_bounds * i_arr
    ax2.plot(t_bounds, prev_active, color="#7c3aed", lw=1.8, label="Prevalensi Infeksius Aktif N(t)*i(t)")
    ax2.plot(t_mid, best.sim_dop853.true_new_cases_monthly, color="#0284c7", lw=1.8, ls="--", label="Insidensi Laten Sejati/Bln (sebelum rho)")
    ax2.plot(t_mid, data.observed_cases, "o", color="#111827", ms=3.2, label="Suspek Terlapor C_obs (Kemenkes)")
    ax2.set_yscale("log")
    ax2.set_xticks([0, 12, 24, 36, 48, 60])
    ax2.set_xticklabels(["2017", "2018", "2019", "2020", "2021", "2022"])
    ax2.set_ylabel("Jumlah Individu (Skala Log)")
    ax2.set_xlabel("Tahun")
    ax2.set_title(f"B. Pemisahan Prevalensi Aktif, Insidensi Sejati, & Suspek (rho_eff={best.params.rho_eff:.3f})")
    ax2.legend(loc="best", fontsize=7.8)

    fig.tight_layout()
    fig.savefig(RES_DIR / "fig_s5_03_latent_compartments_and_states.png", bbox_inches="tight")
    plt.close(fig)


def plot_policy_scenarios(best: est.FitResult, data: dl.IndonesiaMeaslesData) -> dict:
    """Simulate 2022-2026 policy scenarios (prospective only) and Rc(MCV1, MCV2) contour."""
    scenarios = {
        "S1_Status_Quo_WUENIC_2025": {
            "override": (0.85, 0.78),
            "extra_sia": None,
            "label": "S1: Status Quo 2025 (MCV1 85%, MCV2 78%)",
            "color": "#dc2626",
            "ls": "-",
        },
        "S2_MCV1_95_MCV2_78": {
            "override": (0.95, 0.78),
            "extra_sia": None,
            "label": "S2: Naikkan MCV1 ke 95% saja (MCV2 78%)",
            "color": "#d97706",
            "ls": "--",
        },
        "S3_WHO_Target_95_95": {
            "override": (0.95, 0.95),
            "extra_sia": None,
            "label": "S3: Rutin WHO (MCV1 95%, MCV2 95%)",
            "color": "#2563eb",
            "ls": "-.",
        },
        "S4_WHO_95_95_plus_SIA2026": {
            "override": (0.95, 0.95),
            "extra_sia": {108: 0.45, 109: 0.45},  # 2-month early-2026 catch-up SIA (~59% susceptible/dropout reach)
            "label": "S4: Rutin 95%/95% + Kampanye Kejar SIA 2026",
            "color": "#059669",
            "ls": "-",
        },
    }

    fig, axes = plt.subplots(1, 2, figsize=(13.2, 5.1), gridspec_kw={"width_ratios": [1.25, 1.0]})

    ax = axes[0]
    scen_summary = {}
    t_months_obs = np.arange(60)
    ax.plot(t_months_obs, data.observed_cases, "ko", ms=2.5, alpha=0.65, label="Kasus Suspek Terlapor (2017–2021)")

    for key, cfg in scenarios.items():
        sim_full = md.simulate_model(
            best.spec.family,
            best.params,
            data,
            regime_mode=best.spec.regime_mode,
            n_months=120,
            scenario_2026_onward=cfg["override"],
            extra_sia_schedule=cfg["extra_sia"],
            solver="dop853",
        )
        t_all = np.arange(120)
        ax.plot(t_all, sim_full.expected_cases_monthly, color=cfg["color"], ls=cfg["ls"], lw=1.9, label=cfg["label"])

        c1_s, c2_s = cfg["override"]
        rc_scen = md.compute_rc(best.spec.family, best.params.beta0, c1_s, c2_s, data)
        scen_summary[key] = {
            "mcv1_pct": 100.0 * c1_s,
            "mcv2_pct": 100.0 * c2_s,
            "has_catchup_sia_2026": bool(cfg["extra_sia"] is not None),
            "rc_equilibrium": rc_scen,
            "proj_reported_cases_2022_2026": float(np.sum(sim_full.expected_cases_monthly[60:120])),
            "proj_reported_cases_2026": float(np.sum(sim_full.expected_cases_monthly[108:120])),
            "proj_true_infections_2026": float(np.sum(sim_full.true_new_cases_monthly[108:120])),
            "rt_dec_2026": float(sim_full.rt_monthly[-1]),
        }

    ax.axvline(59.5, color="#374151", ls=":", lw=1.4)
    ax.axvspan(60, 119, color="#f3f4f6", alpha=0.65, label="Zona Simulasi Skenario (2022–2026*, Non-Validasi)")
    ax.set_yscale("log")
    ax.set_ylim(10.0, 1.5e5)
    ax.set_xticks([0, 24, 48, 60, 84, 108, 119])
    ax.set_xticklabels(["2017", "2019", "2021", "2022*", "2024*", "2026*", "2026-12*"])
    ax.set_ylabel("Proyeksi Kasus Terlapor / Bulan (Skala Log)")
    ax.set_xlabel("Waktu (2017–2021 Kalibrasi | 2022–2026* Skenario Kebijakan)")
    ax.set_title(f"A. Proyeksi Skenario Imunisasi Nasional ({best.spec.spec_id})")
    ax.legend(loc="lower right", fontsize=7.4, frameon=True)

    # Panel B: Rc(MCV1, MCV2) Phase Plane Contour for calibrated R0
    ax2 = axes[1]
    c1_grid = np.linspace(0.50, 1.00, 120)
    c2_grid = np.linspace(0.20, 1.00, 120)
    C1, C2 = np.meshgrid(c1_grid, c2_grid)
    eps1 = float(data.anchored["eps1"])
    eps2 = float(data.anchored["eps2"])
    s_eff_grid = 1.0 - eps1 * np.maximum(C1 - C2, 0.0) - eps2 * np.minimum(C1, C2)
    rc_grid = best.r0_intrinsic * s_eff_grid
    rc_masked = np.ma.masked_where(C2 > C1 + 1e-9, rc_grid)

    cf = ax2.contourf(100.0 * C1, 100.0 * C2, rc_masked, levels=16, cmap="RdYlGn_r")
    cbar = fig.colorbar(cf, ax=ax2, pad=0.03)
    cbar.set_label(f"Control Reproduction Number Rc (R0={best.r0_intrinsic:.2f})")

    cs_line = ax2.contour(100.0 * C1, 100.0 * C2, rc_masked, levels=[1.0], colors=["#111827"], linewidths=2.2)
    ax2.clabel(cs_line, fmt="Rc = 1.0", inline=True, fontsize=8.5)

    hist_yrs = [2017, 2019, 2021, 2022, 2025]
    hx = [100.0 * data.wuenic_mcv1[y] for y in hist_yrs]
    hy = [100.0 * data.wuenic_mcv2[y] for y in hist_yrs]
    ax2.plot(hx, hy, "o-", color="#1d4ed8", ms=5.5, lw=1.4, label="Lintasan WUENIC Aktual")
    for y, xx, yy in zip(hist_yrs, hx, hy):
        ax2.annotate(str(y), (xx, yy), textcoords="offset points", xytext=(-10, 6), fontsize=8.0, fontweight="bold", color="#1e3a8a")

    ax2.plot([95.0], [95.0], "*", color="#047857", ms=11.0, label="Target WHO (95%, 95%)")
    ax2.fill_between([50, 100], [50, 100], [100, 100], color="#e5e7eb", alpha=0.55)
    ax2.set_xlim(65, 100)
    ax2.set_ylim(45, 100)
    ax2.set_xlabel("Cakupan Rutin MCV1 (%)")
    ax2.set_ylabel("Cakupan Rutin MCV2 (%)")
    ax2.set_title("B. Peta Ambang Rc(MCV1, MCV2) vs Historis")
    ax2.legend(loc="lower right", fontsize=7.8)

    fig.tight_layout()
    fig.savefig(RES_DIR / "fig_s5_04_forward_scenarios_2022_2026.png", bbox_inches="tight")
    plt.close(fig)

    return scen_summary


def main() -> None:
    configure_plot_style()
    data = dl.load_indonesia_measles_data()
    specs = build_model_suite()

    fits: dict[str, est.FitResult] = {}
    warm_by_key: list[md.ModelParameters] = []

    print("=== STAGE 5 MODEL CALIBRATION SUITE ===", flush=True)
    for idx, spec in enumerate(specs):
        # Chain warm starts logically within M3 ablation and across M3 -> M2 -> M1
        if spec.spec_id.startswith("M3"):
            local_warms = list(warm_by_key)
        elif spec.regime_mode == "R1":
            local_warms = [fits["M3_B3_R1"].params]
        else:
            local_warms = [fits["M3_B3_R2"].params]

        res = est.fit_model_spec(
            spec,
            data,
            seed=SEED + idx * 17,
            de_maxiter=45,
            de_popsize=7,
            n_local_starts=10,
            warm_starts=local_warms,
        )
        fits[spec.spec_id] = res
        warm_by_key.append(res.params)

        p = res.params
        print(
            f"[{idx+1}/{len(specs)}] {spec.spec_id:10s} | p={res.n_total_params} | "
            f"LL={res.log_likelihood:8.2f} | AICc={res.aicc:8.2f} | BIC={res.bic:8.2f} | "
            f"RMSE={res.rmse:6.1f} | chi2/df={res.pearson_chi2_over_df:4.2f} | "
            f"R0={res.r0_intrinsic:5.2f} | Rc19={res.rc_2019:4.2f} | "
            f"rho={p.rho_eff:6.4f} | s0={p.s0:6.4f} | del={p.delta:5.3f} | "
            f"sia={p.eta_sia:5.3f} | cov={p.kappa_cov:5.3f} | k={p.k_disp:5.2f} | "
            f"dop_diff={res.dop853_nll_abs_diff:.2e}",
            flush=True,
        )

    # Export full model comparison CSV
    rows = []
    min_aicc = min(f.aicc for f in fits.values())
    min_bic = min(f.bic for f in fits.values())
    for f in fits.values():
        p = f.params
        rows.append({
            "spec_id": f.spec.spec_id,
            "family": f.spec.family,
            "ablation": f.spec.ablation,
            "regime_mode": f.spec.regime_mode,
            "description": f.spec.description,
            "n_ode_obs_params": f.n_ode_obs_params,
            "n_total_params": f.n_total_params,
            "log_likelihood": round(f.log_likelihood, 4),
            "aic": round(f.aic, 4),
            "aicc": round(f.aicc, 4),
            "delta_aicc": round(f.aicc - min_aicc, 4),
            "bic": round(f.bic, 4),
            "delta_bic": round(f.bic - min_bic, 4),
            "rmse": round(f.rmse, 3),
            "mae": round(f.mae, 3),
            "pearson_chi2_over_df": round(f.pearson_chi2_over_df, 4),
            "r0_intrinsic": round(f.r0_intrinsic, 4),
            "rc_2017": round(f.rc_2017, 4),
            "rc_2019": round(f.rc_2019, 4),
            "rc_2021": round(f.rc_2021, 4),
            "rc_2025": round(f.rc_2025, 4),
            "beta0": round(p.beta0, 4),
            "delta_seasonal": round(p.delta, 4),
            "phi_months": round(p.phi, 4),
            "eta_sia": round(p.eta_sia, 4),
            "kappa_cov": round(p.kappa_cov, 4),
            "rho_eff": round(p.rho_eff, 6),
            "s0": round(p.s0, 6),
            "k_disp": round(p.k_disp, 4),
            "max_conservation_drift": f.sim_dop853.max_conservation_drift,
            "dop853_nll_abs_diff": f.dop853_nll_abs_diff,
            "rk4_vs_dop853_max_case_diff": f.rk4_vs_dop853_max_case_diff,
            "n_nll_evals": f.n_nll_evals,
        })

    comp_df = pd.DataFrame(rows).sort_values("aicc")
    comp_df.to_csv(RES_DIR / "model_comparison_table.csv", index=False)

    # Identify best overall model by AICc and best M3 model specifically
    best_overall_id = str(comp_df.iloc[0]["spec_id"])
    best_overall = fits[best_overall_id]
    m3_candidates = [f for f in fits.values() if f.spec.family == "M3_SV1V2EIR"]
    best_m3 = min(m3_candidates, key=lambda f: f.aicc)

    # Export monthly trajectory for best overall model (and best M3 if different)
    traj_df = pd.DataFrame({
        "month_idx": data.months_idx,
        "year_month": data.year_month,
        "observed_suspected_cases": data.observed_cases,
        "best_overall_pred_cases": best_overall.sim_dop853.expected_cases_monthly,
        "best_overall_true_new_cases": best_overall.sim_dop853.true_new_cases_monthly,
        "best_overall_rt": best_overall.sim_dop853.rt_monthly,
        "best_m3_pred_cases": best_m3.sim_dop853.expected_cases_monthly,
        "best_m3_true_new_cases": best_m3.sim_dop853.true_new_cases_monthly,
        "best_m3_rt": best_m3.sim_dop853.rt_monthly,
    })
    lo95, hi95 = negbin_predictive_intervals(best_overall.sim_dop853.expected_cases_monthly, best_overall.params.k_disp)
    traj_df["best_overall_nb95_low"] = lo95
    traj_df["best_overall_nb95_high"] = hi95
    traj_df.to_csv(RES_DIR / "best_model_monthly_trajectory_2017_2021.csv", index=False)

    # Figures
    plot_model_comparison(fits, data)
    plot_selected_fit_diagnostics(best_overall, data)
    plot_compartment_dynamics(best_m3, data)
    scen_summary = plot_policy_scenarios(best_m3, data)

    # Complete JSON summary
    summary = {
        "seed": SEED,
        "best_overall_by_aicc": best_overall_id,
        "best_m3_by_aicc": best_m3.spec.spec_id,
        "models": {k: v.to_summary_dict() for k, v in fits.items()},
        "forward_scenarios_2022_2026_on_best_m3": scen_summary,
    }
    (RES_DIR / "stage5_calibration_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"\n=== BEST OVERALL (AICc): {best_overall_id} | BEST M3: {best_m3.spec.spec_id} ===", flush=True)
    for sk, sv in scen_summary.items():
        print(f"Scenario {sk}: MCV1={sv['mcv1_pct']:.0f}%, MCV2={sv['mcv2_pct']:.0f}% -> Rc_eq={sv['rc_equilibrium']:.3f}, 2026_cases={sv['proj_reported_cases_2026']:.1f}", flush=True)


if __name__ == "__main__":
    main()
