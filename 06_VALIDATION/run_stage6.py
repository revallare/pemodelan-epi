"""
Stage 6 — Validation, Uncertainty/Identifiability, and Sensitivity Analysis
Project: MEASLES-MATHEMATICAL-MODELLING

Focuses on approved primary model M1_SIR (DEC-012, DEC-013):
1. Temporal holdout validation (train Jan 2017-Dec 2018 -> test Jan 2019-Mar 2020)
2. Residual diagnostics (Pearson residuals, Ljung-Box)
3. Sensitivity to Dec 2018 censoring
4. Parametric bootstrap (n=40) for 95% CIs & practical identifiability correlations
5. Local normalized sensitivity indices + Global LHS-PRCC (n=1000) + WUENIC 2017-2025 Rc scenarios
"""

import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
from scipy import stats
from scipy.stats import qmc, nbinom
from scipy.optimize import minimize
from statsmodels.stats.diagnostic import acorr_ljungbox

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "05_COMPUTATIONAL" / "src"))

from models import FixedBioParams, simulate_monthly_incidence, compute_reproduction_numbers
from estimation import fit_model_negbin, negbin_loglik

PROC = ROOT / "02_DATA_AUDIT" / "processed_data"
RES5 = ROOT / "05_COMPUTATIONAL" / "results"
VAL_DIR = ROOT / "06_VALIDATION"
FIG_DIR = VAL_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def build_month_edges(dates: pd.Series) -> np.ndarray:
    edges = [0.0]
    for dt in dates:
        next_dt = dt + pd.DateOffset(months=1)
        edges.append(edges[-1] + float((next_dt - dt).days))
    return np.array(edges, dtype=float)


def smape(y_true, y_pred):
    return float(100.0 * np.mean(2.0 * np.abs(y_true - y_pred) / (np.abs(y_true) + np.abs(y_pred) + 1e-9)))


def partial_rank_corr(X: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Compute Partial Rank Correlation Coefficient (PRCC) and p-values."""
    n, k = X.shape
    Xr = np.apply_along_axis(stats.rankdata, 0, X)
    yr = stats.rankdata(y)
    prccs = np.zeros(k)
    pvals = np.zeros(k)
    for j in range(k):
        others = np.delete(Xr, j, axis=1)
        others_int = np.column_stack([np.ones(n), others])
        beta_x, *_ = np.linalg.lstsq(others_int, Xr[:, j], rcond=None)
        beta_y, *_ = np.linalg.lstsq(others_int, yr, rcond=None)
        res_x = Xr[:, j] - others_int @ beta_x
        res_y = yr - others_int @ beta_y
        r, p = stats.pearsonr(res_x, res_y)
        prccs[j] = r
        pvals[j] = p
    return prccs, pvals


def main():
    df_m = pd.read_csv(PROC / "measles_monthly_province_2017_2021.csv", parse_dates=["date"])
    df_pop = pd.read_csv(PROC / "population_province_2017_2026.csv")
    df_w = pd.read_csv(PROC / "immunization_wuenic_national_2014_2025.csv")
    df_p5 = pd.read_csv(RES5 / "calibrated_parameters.csv")
    df_pred5 = pd.read_csv(RES5 / "national_model_predictions.csv", parse_dates=["date"])

    df_pre = df_m[df_m["regime"] == "PRE_COVID"].copy()
    nat = (
        df_pre.groupby(["date", "year", "month"], as_index=False)["suspected_cases"]
        .sum()
        .sort_values("date")
        .reset_index(drop=True)
    )
    y_nat = nat["suspected_cases"].to_numpy(dtype=float)
    mask_cens = ~((nat["year"] == 2018) & (nat["month"] == 12)).to_numpy()
    edges = build_month_edges(nat["date"])

    N0_nat = float(df_pop[(df_pop["is_national"]) & (df_pop["year"] == 2017)]["population"].iloc[0])
    p1_nat = float(df_w[df_w["year"].between(2017, 2019)]["mcv1_wuenic_pct"].mean() / 100.0)
    p2_nat = float(df_w[df_w["year"].between(2017, 2019)]["mcv2_wuenic_pct"].mean() / 100.0)
    bio_nat = FixedBioParams(p1=p1_nat, p2=p2_nat)

    # Full-fit M1 parameters from Stage 5
    m1_row = df_p5[(df_p5["model"] == "M1_SIR") & (df_p5["scope"] == "Indonesia (National)")].iloc[0]
    mu_full = df_pred5["M1_SIR_mu_obs"].to_numpy(dtype=float)
    kappa_full = float(m1_row["kappa"])

    # 1. Residual Diagnostics on Full Pre-COVID M1_SIR
    var_nb = mu_full + (mu_full ** 2) / kappa_full
    pearson_res = (y_nat - mu_full) / np.sqrt(var_nb)
    res_valid = pearson_res[mask_cens]
    lb_df = acorr_ljungbox(res_valid, lags=[1, 3, 6], return_df=True)
    acf1 = float(np.corrcoef(res_valid[:-1], res_valid[1:])[0, 1])

    # 2. Temporal Holdout Validation: Train Jan 2017-Dec 2018 (24m, Dec18 censored) -> Test Jan 2019-Mar 2020 (15m)
    train_idx = nat["year"] <= 2018
    y_train = y_nat[train_idx]
    mask_train = mask_cens[train_idx]
    edges_train = edges[: int(np.sum(train_idx)) + 1]
    res_hold = fit_model_negbin("M1_SIR", y_train, mask_train, N0_nat, edges_train, bio_nat, seed=42, n_starts=4)

    sim_hold_full = simulate_monthly_incidence(
        "M1_SIR", N0_nat, edges,
        res_hold["beta0_per_day"], res_hold["beta1_amp"], res_hold["phi_days"],
        res_hold["I0"], res_hold["s_init_mult"], bio_nat
    )
    mu_hold = res_hold["rho"] * sim_hold_full["monthly_true_incidence"]
    k_hold = res_hold["kappa"]
    # Negative Binomial 95% Prediction Interval (scipy nbinom parameterization: n=k, p=k/(k+mu))
    p_nb = k_hold / (k_hold + mu_hold)
    pi_low = nbinom.ppf(0.025, k_hold, p_nb)
    pi_high = nbinom.ppf(0.975, k_hold, p_nb)

    test_idx = ~train_idx
    rmse_test = float(np.sqrt(np.mean((y_nat[test_idx] - mu_hold[test_idx]) ** 2)))
    mae_test = float(np.mean(np.abs(y_nat[test_idx] - mu_hold[test_idx])))
    smape_test = smape(y_nat[test_idx], mu_hold[test_idx])
    pi_cov_test = float(np.mean((y_nat[test_idx] >= pi_low[test_idx]) & (y_nat[test_idx] <= pi_high[test_idx])))

    # 3. Sensitivity to Dec 2018 Censoring (Uncensored fit)
    mask_all = np.ones_like(mask_cens, dtype=bool)
    res_uncens = fit_model_negbin("M1_SIR", y_nat, mask_all, N0_nat, edges, bio_nat, seed=42, n_starts=4)

    # 4. Parametric Bootstrap (n=40) initialized near MLE for speed & precision
    rng = np.random.default_rng(123)
    n_boot = 40
    boot_rows = []
    theta_mle = np.array([
        np.log(m1_row["beta0_per_day"]),
        np.log((m1_row["beta1_amp"] / 0.85) / (1.0 - m1_row["beta1_amp"] / 0.85)),
        m1_row["phi_days"] * (2.0 * np.pi / 365.25),
        np.log(m1_row["rho"] / (1.0 - m1_row["rho"])),
        np.log(m1_row["kappa"]),
        np.log(m1_row["I0"]),
        np.log(m1_row["s_init_mult"]),
    ])
    bounds = [
        (np.log(0.10), np.log(4.0)),
        (-4.0, 4.0),
        (-2.0 * np.pi, 2.0 * np.pi),
        (-5.0, 1.5),
        (np.log(0.5), np.log(200.0)),
        (np.log(1.0), np.log(50000.0)),
        (np.log(0.4), np.log(2.5)),
    ]

    def unpack(th):
        b0 = np.exp(th[0])
        b1 = 0.85 / (1.0 + np.exp(-th[1]))
        ph = (th[2] % (2.0 * np.pi)) * (365.25 / (2.0 * np.pi))
        rh = 1.0 / (1.0 + np.exp(-th[3]))
        kp = np.exp(th[4])
        i0 = np.exp(th[5])
        sm = np.exp(th[6])
        return b0, b1, ph, rh, kp, i0, sm

    p_full_nb = kappa_full / (kappa_full + mu_full)
    for b in range(n_boot):
        y_sim = nbinom.rvs(kappa_full, p_full_nb, random_state=rng).astype(float)

        def nll_b(th):
            b0, b1, ph, rh, kp, i0, sm = unpack(th)
            sim = simulate_monthly_incidence("M1_SIR", N0_nat, edges, b0, b1, ph, i0, sm, bio_nat)
            return -negbin_loglik(y_sim, rh * sim["monthly_true_incidence"], kp, mask_cens)

        x0_b = theta_mle + rng.normal(0.0, 0.05, size=len(theta_mle))
        opt = minimize(nll_b, x0_b, method="L-BFGS-B", bounds=bounds, options={"maxiter": 45})
        b0, b1, ph, rh, kp, i0, sm = unpack(opt.x)
        r0_b, rc_b = compute_reproduction_numbers("M1_SIR", b0, bio_nat)
        boot_rows.append({
            "beta0": b0, "beta1": b1, "rho": rh, "kappa": kp, "I0": i0, "s_init_mult": sm,
            "R0": r0_b, "Rc": rc_b,
        })
    df_boot = pd.DataFrame(boot_rows)
    df_boot.to_csv(VAL_DIR / "bootstrap_m1_samples.csv", index=False)

    ci_summary = {}
    for col in ["beta0", "beta1", "rho", "kappa", "s_init_mult", "R0", "Rc"]:
        ci_summary[col] = {
            "median": round(float(df_boot[col].median()), 4),
            "ci95_low": round(float(df_boot[col].quantile(0.025)), 4),
            "ci95_high": round(float(df_boot[col].quantile(0.975)), 4),
        }
    boot_corr = df_boot[["beta0", "rho", "s_init_mult", "R0", "Rc"]].corr().round(3)

    # 5. Local Normalized Sensitivity Indices & Global LHS-PRCC for Rc
    b0_m1 = float(m1_row["beta0_per_day"])
    g_m1, m_m1 = bio_nat.gamma, bio_nat.mu
    p1_0, p2_0, e1_0, e2_0 = bio_nat.p1, bio_nat.p2, bio_nat.eps1, bio_nat.eps2
    s_eff_0 = bio_nat.s_eff_dfe
    rc_0 = (b0_m1 / (g_m1 + m_m1)) * s_eff_0

    local_sens = {
        "beta0": 1.0,
        "gamma": -g_m1 / (g_m1 + m_m1),
        "mu": -m_m1 / (g_m1 + m_m1),
        "eps1": -(e1_0 * (p1_0 - p2_0)) / s_eff_0,
        "eps2": -(e2_0 * p2_0) / s_eff_0,
        "p1": -(e1_0 * p1_0) / s_eff_0,
        "p2": -((e2_0 - e1_0) * p2_0) / s_eff_0,
    }

    # Global LHS-PRCC (n=1000)
    sampler = qmc.LatinHypercube(d=6, seed=42)
    u = sampler.random(n=1000)
    # Ranges: beta0 [0.9, 1.8], gamma [1/10, 1/6], p1 [0.70, 0.98], p2 [0.45, 0.95], eps1 [0.72, 0.90], eps2 [0.88, 0.98]
    l_bounds = [0.90, 1/10.0, 0.70, 0.45, 0.72, 0.88]
    u_bounds = [1.80, 1/6.0, 0.98, 0.95, 0.90, 0.98]
    X_lhs = qmc.scale(u, l_bounds, u_bounds)
    # Enforce p2 <= p1 softly for realism
    X_lhs[:, 3] = np.minimum(X_lhs[:, 3], X_lhs[:, 2])
    rc_lhs = (X_lhs[:, 0] / (X_lhs[:, 1] + m_m1)) * (1.0 - X_lhs[:, 4] * X_lhs[:, 2] - (X_lhs[:, 5] - X_lhs[:, 4]) * X_lhs[:, 3])
    prccs, pvals = partial_rank_corr(X_lhs, rc_lhs)
    lhs_names = ["beta0", "gamma", "p1 (MCV1)", "p2 (MCV2)", "eps1 (VE1)", "eps2 (VE2)"]
    df_prcc = pd.DataFrame({"parameter": lhs_names, "prcc": np.round(prccs, 4), "p_value": np.round(pvals, 6)})
    df_prcc.to_csv(VAL_DIR / "lhs_prcc_results.csv", index=False)

    # 6. WUENIC 2017-2025 Rc Trajectory
    r0_m1 = float(m1_row["R0_intrinsic"])
    w_sub = df_w[df_w["year"] >= 2017].copy()
    w_sub["s_eff"] = 1.0 - e1_0 * (w_sub["mcv1_wuenic_pct"] / 100.0) - (e2_0 - e1_0) * (w_sub["mcv2_wuenic_pct"] / 100.0)
    w_sub["Rc_projected"] = np.round(r0_m1 * w_sub["s_eff"], 3)
    w_sub[["year", "mcv1_wuenic_pct", "mcv2_wuenic_pct", "s_eff", "Rc_projected"]].to_csv(
        VAL_DIR / "wuenic_2017_2025_rc_scenarios.csv", index=False
    )

    # --- FIGURE 1: Holdout & Residuals ---
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.8))
    axes[0].fill_between(nat["date"], pi_low, pi_high, color="#a6cee3", alpha=0.45, label="95% Prediction Interval (NegBin)")
    axes[0].plot(nat["date"][train_idx & mask_cens], y_nat[train_idx & mask_cens], "ko", ms=4.5, label="Latih (Jan 2017–Nov 2018)")
    axes[0].plot(nat["date"][test_idx], y_nat[test_idx], "s", color="#e31a1c", ms=5, label="Uji Holdout (Jan 2019–Mar 2020)")
    axes[0].plot(nat["date"], mu_hold, color="#1f78b4", lw=2.0, label="Prediksi M1 (Holdout)")
    axes[0].axvline(pd.Timestamp("2019-01-01"), color="#636363", ls="--", lw=1.2)
    axes[0].set_title(f"Validasi Temporal Holdout M1\nRMSE Uji={rmse_test:.1f}, sMAPE={smape_test:.1f}%, Cakupan 95% PI={pi_cov_test*100:.1f}%", fontweight="bold", fontsize=10.5)
    axes[0].set_ylabel("Kasus Suspek Campak / Bulan")
    axes[0].xaxis.set_major_locator(mdates.MonthLocator(interval=6))
    axes[0].xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
    axes[0].legend(loc="upper right", fontsize=8.5)

    axes[1].axhline(0, color="k", lw=1)
    axes[1].axhline(2, color="#d95f02", ls="--", lw=1)
    axes[1].axhline(-2, color="#d95f02", ls="--", lw=1)
    axes[1].plot(nat["date"][mask_cens], res_valid, "o-", color="#2b8cbe", lw=1.2, ms=4.5)
    axes[1].set_title(f"Residual Pearson M1 (Penuh Pra-COVID)\nACF(lag=1) = {acf1:.3f}, Ljung-Box p(lag=1) = {float(lb_df['lb_pvalue'].iloc[0]):.3f}", fontweight="bold", fontsize=10.5)
    axes[1].set_ylabel("Residual Pearson")
    axes[1].xaxis.set_major_locator(mdates.MonthLocator(interval=6))
    axes[1].xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig_stage6_holdout_residuals.png", dpi=300)
    plt.close(fig)

    # --- FIGURE 2: Bootstrap & Identifiability ---
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.6))
    sns.histplot(df_boot["Rc"], kde=True, color="#1b9e77", ax=axes[0], bins=14)
    axes[0].axvline(m1_row["Rc_control"], color="#d95f02", lw=2, label=f"MLE Rc = {m1_row['Rc_control']:.2f}")
    axes[0].axvline(ci_summary["Rc"]["ci95_low"], color="k", ls="--", lw=1.2, label=f"95% CI [{ci_summary['Rc']['ci95_low']:.2f}, {ci_summary['Rc']['ci95_high']:.2f}]")
    axes[0].axvline(ci_summary["Rc"]["ci95_high"], color="k", ls="--", lw=1.2)
    axes[0].set_title("Distribusi Bootstrap Parametrik Rc (n=40)", fontweight="bold")
    axes[0].set_xlabel("Control Reproduction Number (Rc)")
    axes[0].legend()

    sns.heatmap(boot_corr, annot=True, fmt=".2f", cmap="RdBu_r", vmin=-1, vmax=1, ax=axes[1])
    axes[1].set_title("Matriks Korelasi Bootstrap (Diagnostik Identifiabilitas)", fontweight="bold")
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig_stage6_bootstrap_identifiability.png", dpi=300)
    plt.close(fig)

    # --- FIGURE 3: LHS-PRCC & MCV1/MCV2 Threshold Contour ---
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    df_p_plot = df_prcc.sort_values("prcc", key=np.abs, ascending=True)
    colors = ["#d95f02" if v > 0 else "#1f78b4" for v in df_p_plot["prcc"]]
    axes[0].barh(df_p_plot["parameter"], df_p_plot["prcc"], color=colors)
    axes[0].axvline(0, color="k", lw=1)
    axes[0].set_xlim(-1, 1)
    axes[0].set_title("Analisis Sensitivitas Global LHS-PRCC terhadap Rc (n=1.000)", fontweight="bold")
    axes[0].set_xlabel("Partial Rank Correlation Coefficient (PRCC)")

    p1_grid = np.linspace(0.60, 1.00, 100)
    p2_grid = np.linspace(0.40, 1.00, 100)
    P1, P2 = np.meshgrid(p1_grid, p2_grid)
    RC_grid = r0_m1 * (1.0 - e1_0 * P1 - (e2_0 - e1_0) * np.minimum(P2, P1))
    cs = axes[1].contourf(P1 * 100, P2 * 100, RC_grid, levels=np.linspace(0.5, 4.5, 17), cmap="YlOrRd", alpha=0.85)
    plt.colorbar(cs, ax=axes[1], label="Rc")
    c_line = axes[1].contour(P1 * 100, P2 * 100, RC_grid, levels=[1.0], colors=["#006d2c"], linewidths=2.5)
    axes[1].clabel(c_line, fmt="Rc = 1.0", inline=True, fontsize=9)
    axes[1].plot(w_sub["mcv1_wuenic_pct"], w_sub["mcv2_wuenic_pct"], "ko-", ms=5, lw=1.4, label="Lintasan WUENIC 2017–2025")
    for _, rw in w_sub[w_sub["year"].isin([2017, 2021, 2022, 2024, 2025])].iterrows():
        axes[1].annotate(str(int(rw["year"])), (rw["mcv1_wuenic_pct"], rw["mcv2_wuenic_pct"]), xytext=(4, -8), textcoords="offset points", fontsize=8, fontweight="bold")
    axes[1].set_title(f"Kontur Ambang Rc < 1 (pada R0 M1 = {r0_m1:.2f})", fontweight="bold")
    axes[1].set_xlabel("Cakupan MCV1 (%)")
    axes[1].set_ylabel("Cakupan MCV2 (%)")
    axes[1].legend(loc="upper left", fontsize=8.5)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig_stage6_sensitivity_mcv_scenarios.png", dpi=300)
    plt.close(fig)

    summary = {
        "residual_diagnostics": {
            "acf_lag1": round(acf1, 4),
            "ljung_box_pvals": {str(int(l)): round(float(p), 4) for l, p in zip(lb_df.index, lb_df["lb_pvalue"])},
        },
        "temporal_holdout": {
            "train_rc": res_hold["Rc_control"],
            "train_r0": res_hold["R0_intrinsic"],
            "test_rmse": round(rmse_test, 2),
            "test_mae": round(mae_test, 2),
            "test_smape_pct": round(smape_test, 2),
            "test_pi95_coverage_pct": round(pi_cov_test * 100.0, 2),
        },
        "dec_2018_censoring_sensitivity": {
            "censored_R0": float(m1_row["R0_intrinsic"]),
            "censored_Rc": float(m1_row["Rc_control"]),
            "censored_rho": float(m1_row["rho"]),
            "uncensored_R0": res_uncens["R0_intrinsic"],
            "uncensored_Rc": res_uncens["Rc_control"],
            "uncensored_rho": res_uncens["rho"],
            "uncensored_kappa": res_uncens["kappa"],
        },
        "bootstrap_95ci": ci_summary,
        "local_normalized_sensitivity_rc": {k: round(float(v), 4) for k, v in local_sens.items()},
        "lhs_prcc": df_prcc.to_dict(orient="records"),
        "wuenic_2017_2025_rc": w_sub[["year", "mcv1_wuenic_pct", "mcv2_wuenic_pct", "Rc_projected"]].to_dict(orient="records"),
    }
    with open(VAL_DIR / "stage6_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print("[OK] Stage 6 validation & sensitivity analysis complete.")


if __name__ == "__main__":
    main()
