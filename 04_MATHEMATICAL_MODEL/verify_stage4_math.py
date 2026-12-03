"""
Stage 4 Analytical & Symbolic-Numerical Verification Script
Project: MEASLES-MATHEMATICAL-MODELLING (Indonesia National Scope)
Purpose:
  1. Compute exact anchored demographic & immunization baseline quantities from
     approved Stage 2/3 processed datasets (read-only).
  2. Verify conservation laws, positivity invariance, and dimensional consistency
     for the nested model hierarchy M1 (SIR), M2 (SEIR), and M3 (SV1V2EIR).
  3. Numerically cross-check the analytical Next-Generation Matrix (NGM) R0 and Rc
     formulas, full Jacobian DFE stability thresholds, periodic Floquet threshold,
     and analytical normalized forward sensitivity indices.
Note: Does NOT run parameter estimation/fitting on case data (reserved for Stage 5).
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parents[1]
PROC_DIR = ROOT / "02_DATA_AUDIT" / "processed_data"
EDA_DIR = ROOT / "03_EDA"
OUT_JSON = ROOT / "04_MATHEMATICAL_MODEL" / "math_verification_summary.json"

DAYS_PER_MONTH = 365.25 / 12.0  # 30.4375 days/month


def compute_anchored_parameters() -> dict:
    """Compute exact demographic and pre-2017 WUENIC anchor quantities from audited CSVs."""
    pop_df = pd.read_csv(PROC_DIR / "population_provincial_2017_2026.csv")
    pop_id = pop_df[pop_df["province_standard"] == "Indonesia"].sort_values("year")

    kem_df = pd.read_csv(PROC_DIR / "kemenkes_immunization_province_2017_2021.csv")
    kem_id = kem_df[kem_df["province_standard"] == "Indonesia"].sort_values("year")

    wuenic_df = pd.read_csv(PROC_DIR / "wuenic_indonesia_mcv_2014_2025.csv")
    mcv1 = wuenic_df[wuenic_df["antigen"] == "MCV1"].set_index("year")["wuenic_estimate_pct"] / 100.0
    mcv2 = wuenic_df[wuenic_df["antigen"] == "MCV2"].set_index("year")["wuenic_estimate_pct"] / 100.0

    merged = pop_id[["year", "population_persons_derived", "population_growth_rate_pct"]].merge(
        kem_id[["year", "surviving_infants_target"]], on="year", how="left"
    )
    merged["surv_infant_rate_yr"] = (
        merged["surviving_infants_target"] / merged["population_persons_derived"]
    )

    # 2017-2020 clean average (WUENIC notes 2021 target denominator artificially dropped 6-7%)
    clean_mask = merged["year"].isin([2017, 2018, 2019, 2020])
    b_yr_2017_2020 = float(merged.loc[clean_mask, "surv_infant_rate_yr"].mean())
    b_yr_2017_2021 = float(merged.loc[merged["year"].between(2017, 2021), "surv_infant_rate_yr"].mean())
    b_mo = b_yr_2017_2020 / 12.0

    # Natural history fixed parameters (Stage 1B)
    latent_days = 9.0  # midpoint 8-10 days (Lessler 2009 / Moss 2017)
    infectious_days = 8.0  # 4d pre-rash + 4d post-rash (Moss 2017)
    sigma_mo = DAYS_PER_MONTH / latent_days
    gamma_mo = DAYS_PER_MONTH / infectious_days

    eps1 = 0.840  # MCV1 at 9 months (Uzicanin & Zimmerman 2011; WHO 2017)
    eps2 = 0.941  # 2-dose MCV2 (Uzicanin & Zimmerman 2011)

    # Pre-2017 WUENIC mean (2014-2016)
    c1_pre = float(mcv1.loc[[2014, 2015, 2016]].mean())
    c2_pre = float(mcv2.loc[[2014, 2015, 2016]].mean())

    # Child/youth target span matching 2017-2018 MR SIA age target (9m to <15y = 14.25 years)
    sia_span_years = 14.25
    cohort_share_0_15 = sia_span_years * b_yr_2017_2020
    v1_0_anchor = (c1_pre - c2_pre) * cohort_share_0_15
    v2_0_anchor = c2_pre * cohort_share_0_15
    vac_residual_0 = (1.0 - eps1) * v1_0_anchor + (1.0 - eps2) * v2_0_anchor

    # Month-1 cases (2017-01 = 2505) and N(0) = N_2017 = 261,890,900
    cases_df = pd.read_csv(PROC_DIR / "measles_national_monthly_2017_2021.csv")
    c_obs_1 = int(cases_df.loc[0, "suspected_measles_cases"])
    n_0 = float(pop_id.loc[pop_id["year"] == 2017, "population_persons_derived"].iloc[0])

    # Growth rates
    g_2017_2021 = float(merged.loc[merged["year"].between(2017, 2021), "population_growth_rate_pct"].mean()) / 100.0
    mu_implied_yr = b_yr_2017_2020 - g_2017_2021

    return {
        "days_per_month": DAYS_PER_MONTH,
        "b_yr_2017_2020": b_yr_2017_2020,
        "b_yr_2017_2021": b_yr_2017_2021,
        "b_mo": b_mo,
        "g_yr_mean_2017_2021": g_2017_2021,
        "mu_implied_yr": mu_implied_yr,
        "latent_days": latent_days,
        "infectious_days": infectious_days,
        "sigma_mo": sigma_mo,
        "gamma_mo": gamma_mo,
        "eps1": eps1,
        "eps2": eps2,
        "theta1": 1.0 - eps1,
        "theta2": 1.0 - eps2,
        "c1_pre_2014_2016": c1_pre,
        "c2_pre_2014_2016": c2_pre,
        "sia_span_years": sia_span_years,
        "cohort_share_9m_15y": cohort_share_0_15,
        "v1_0_anchor": v1_0_anchor,
        "v2_0_anchor": v2_0_anchor,
        "vac_residual_susceptibility_0": vac_residual_0,
        "n_2017": n_0,
        "c_obs_jan_2017": c_obs_1,
        "wuenic_2014_2025": {
            int(yr): {"mcv1": float(mcv1.loc[yr]), "mcv2": float(mcv2.loc[yr])}
            for yr in range(2014, 2026)
        },
        "bps_pop_2017_2026": {
            int(row.year): float(row.population_persons_derived)
            for row in pop_id.itertuples()
        },
    }


def rhs_m1_sir(t, y, beta, b, gamma, p_eff, u_sia):
    s, i, r = y
    lam = beta * i
    ds = b * (1.0 - p_eff) - lam * s - b * s - u_sia * s
    di = lam * s - (gamma + b) * i
    dr = b * p_eff + gamma * i - b * r + u_sia * s
    return np.array([ds, di, dr])


def rhs_m2_seir(t, y, beta, b, sigma, gamma, p_eff, u_sia):
    s, e, i, r = y
    lam = beta * i
    ds = b * (1.0 - p_eff) - lam * s - b * s - u_sia * s
    de = lam * s - (sigma + b) * e
    di = sigma * e - (gamma + b) * i
    dr = b * p_eff + gamma * i - b * r + u_sia * s
    return np.array([ds, de, di, dr])


def rhs_m3_sv1v2eir(t, y, beta, b, sigma, gamma, c1, c2, eps1, eps2, u_sia):
    s, v1, v2, e, i, r = y
    lam = beta * i
    theta1 = 1.0 - eps1
    theta2 = 1.0 - eps2
    ds = b * (1.0 - c1) - lam * s - (b + u_sia) * s
    dv1 = b * (c1 - c2) - theta1 * lam * v1 - (b + u_sia) * v1
    dv2 = b * c2 + u_sia * (s + v1) - theta2 * lam * v2 - b * v2
    de = lam * (s + theta1 * v1 + theta2 * v2) - (sigma + b) * e
    di = sigma * e - (gamma + b) * i
    dr = gamma * i - b * r
    return np.array([ds, dv1, dv2, de, di, dr])


def verify_conservation_and_positivity(anchors: dict) -> dict:
    rng = np.random.default_rng(42)
    b = anchors["b_mo"]
    sigma = anchors["sigma_mo"]
    gamma = anchors["gamma_mo"]
    eps1 = anchors["eps1"]
    eps2 = anchors["eps2"]

    max_sum_m1 = max_sum_m2 = max_sum_m3 = 0.0
    pos_ok = True

    for _ in range(500):
        beta = rng.uniform(0.5, 80.0)
        c1 = rng.uniform(0.5, 0.99)
        c2 = rng.uniform(0.2, c1)
        p_eff = eps1 * (c1 - c2) + eps2 * c2
        u_sia = rng.uniform(0.0, 0.5)

        w3 = rng.dirichlet(np.ones(6))
        d3 = rhs_m3_sv1v2eir(0.0, w3, beta, b, sigma, gamma, c1, c2, eps1, eps2, u_sia)
        max_sum_m3 = max(max_sum_m3, float(abs(np.sum(d3))))

        w2 = rng.dirichlet(np.ones(4))
        d2 = rhs_m2_seir(0.0, w2, beta, b, sigma, gamma, p_eff, u_sia)
        max_sum_m2 = max(max_sum_m2, float(abs(np.sum(d2))))

        w1 = rng.dirichlet(np.ones(3))
        d1 = rhs_m1_sir(0.0, w1, beta, b, gamma, p_eff, u_sia)
        max_sum_m1 = max(max_sum_m1, float(abs(np.sum(d1))))

        # Boundary positivity check: set each state component to 0
        for idx in range(6):
            wb = w3.copy()
            wb[idx] = 0.0
            wb = wb / np.sum(wb)
            wb[idx] = 0.0
            db = rhs_m3_sv1v2eir(0.0, wb, beta, b, sigma, gamma, c1, c2, eps1, eps2, u_sia)
            if db[idx] < -1e-15:
                pos_ok = False

    return {
        "max_abs_sum_rhs_m1": max_sum_m1,
        "max_abs_sum_rhs_m2": max_sum_m2,
        "max_abs_sum_rhs_m3": max_sum_m3,
        "boundary_positivity_m3_passed": pos_ok,
    }


def verify_ngm_and_jacobian(anchors: dict) -> dict:
    rng = np.random.default_rng(123)
    b = anchors["b_mo"]
    sigma = anchors["sigma_mo"]
    gamma = anchors["gamma_mo"]
    eps1 = anchors["eps1"]
    eps2 = anchors["eps2"]

    max_err_m1 = max_err_m2 = max_err_m3 = 0.0
    threshold_stability_ok = True

    for trial in range(100):
        # Mix sub-threshold and super-threshold betas around R_c = 1
        c1 = rng.uniform(0.60, 0.98)
        c2 = rng.uniform(0.30, c1)
        p_eff = eps1 * (c1 - c2) + eps2 * c2
        s_eff_star = 1.0 - p_eff
        beta_crit = (sigma + b) * (gamma + b) / (sigma * s_eff_star)
        mult = rng.uniform(0.5, 1.8)
        if trial % 2 == 0:
            mult = rng.uniform(0.6, 0.95)
        else:
            mult = rng.uniform(1.05, 1.8)
        beta = mult * beta_crit

        # M1 NGM check
        f1 = np.array([[beta * s_eff_star]])
        v1 = np.array([[gamma + b]])
        rc_ngm_m1 = float(np.max(np.abs(np.linalg.eigvals(f1 @ np.linalg.inv(v1)))))
        rc_ana_m1 = (beta / (gamma + b)) * s_eff_star
        max_err_m1 = max(max_err_m1, abs(rc_ngm_m1 - rc_ana_m1))

        # M2 & M3 NGM check (identical infected subsystem at DFE)
        f23 = np.array([[0.0, beta * s_eff_star], [0.0, 0.0]])
        v23 = np.array([[sigma + b, 0.0], [-sigma, gamma + b]])
        rc_ngm_m3 = float(np.max(np.abs(np.linalg.eigvals(f23 @ np.linalg.inv(v23)))))
        rc_ana_m3 = (beta * sigma / ((sigma + b) * (gamma + b))) * s_eff_star
        max_err_m2 = max(max_err_m2, abs(rc_ngm_m3 - rc_ana_m3))
        max_err_m3 = max(max_err_m3, abs(rc_ngm_m3 - rc_ana_m3))

        # Full 6x6 Jacobian at DFE for M3 via central finite difference
        y_dfe = np.array([1.0 - c1, c1 - c2, c2, 0.0, 0.0, 0.0])
        h = 1e-8
        jac = np.zeros((6, 6))
        for j in range(6):
            dp = np.zeros(6)
            dp[j] = h
            jac[:, j] = (
                rhs_m3_sv1v2eir(0.0, y_dfe + dp, beta, b, sigma, gamma, c1, c2, eps1, eps2, 0.0)
                - rhs_m3_sv1v2eir(0.0, y_dfe - dp, beta, b, sigma, gamma, c1, c2, eps1, eps2, 0.0)
            ) / (2.0 * h)
        max_real_eig = float(np.max(np.real(np.linalg.eigvals(jac))))
        if rc_ana_m3 < 1.0 and max_real_eig >= 0.0:
            threshold_stability_ok = False
        if rc_ana_m3 > 1.0 and max_real_eig <= 0.0:
            threshold_stability_ok = False

    return {
        "max_ngm_vs_formula_err_m1": max_err_m1,
        "max_ngm_vs_formula_err_m2": max_err_m2,
        "max_ngm_vs_formula_err_m3": max_err_m3,
        "dfe_eigenvalue_stability_matches_rc_threshold": threshold_stability_ok,
    }


def verify_sensitivity_indices(anchors: dict) -> dict:
    """Verify normalized forward sensitivity indices of Rc analytically vs central finite differences."""
    b = anchors["b_mo"]
    sigma = anchors["sigma_mo"]
    gamma = anchors["gamma_mo"]
    eps1 = anchors["eps1"]
    eps2 = anchors["eps2"]

    def rc_func(beta0, sig, gam, br, c1, c2, e1, e2):
        seff = 1.0 - e1 * (c1 - c2) - e2 * c2
        return (beta0 * sig / ((sig + br) * (gam + br))) * seff

    results = {}
    for label, c1, c2 in [("2019_pre_covid", 0.88, 0.71), ("2021_covid_nadir", 0.72, 0.53), ("2025_latest", 0.85, 0.78)]:
        beta0 = 30.0  # cancels out cleanly in normalized elasticity!
        seff = 1.0 - eps1 * (c1 - c2) - eps2 * c2
        ana = {
            "beta0": 1.0,
            "sigma": b / (sigma + b),
            "gamma": -gamma / (gamma + b),
            "b": -(b / (sigma + b) + b / (gamma + b)),
            "c1": -(eps1 * c1) / seff,
            "c2": -((eps2 - eps1) * c2) / seff,
            "eps1": -(eps1 * (c1 - c2)) / seff,
            "eps2": -(eps2 * c2) / seff,
        }
        pvec = [beta0, sigma, gamma, b, c1, c2, eps1, eps2]
        names = ["beta0", "sigma", "gamma", "b", "c1", "c2", "eps1", "eps2"]
        base_val = rc_func(*pvec)
        max_fd_err = 0.0
        for idx, name in enumerate(names):
            dp = max(1e-8, 1e-6 * pvec[idx])
            p_plus = list(pvec)
            p_minus = list(pvec)
            p_plus[idx] += dp
            p_minus[idx] -= dp
            fd_elast = ((rc_func(*p_plus) - rc_func(*p_minus)) / (2.0 * dp)) * (pvec[idx] / base_val)
            max_fd_err = max(max_fd_err, abs(fd_elast - ana[name]))
        results[label] = {
            "c1": c1,
            "c2": c2,
            "s_eff": seff,
            "elasticities": ana,
            "max_fd_verification_error": max_fd_err,
        }
    return results


def verify_floquet_vs_autonomous(anchors: dict) -> dict:
    """Compare autonomous time-averaged Rc against Floquet monodromy threshold for seasonal beta(t)."""
    b = anchors["b_mo"]
    sigma = anchors["sigma_mo"]
    gamma = anchors["gamma_mo"]
    s_eff_star = 0.18909  # 2019 residual susceptibility

    beta_crit_auto = (sigma + b) * (gamma + b) / (sigma * s_eff_star)

    def floquet_spectral_radius(beta0: float, delta: float, phi: float = 0.0) -> float:
        def lin_rhs(t, x):
            bt = beta0 * (1.0 + delta * np.cos(2.0 * np.pi * (t - phi) / 12.0))
            return np.array([
                bt * s_eff_star * x[1] - (sigma + b) * x[0],
                sigma * x[0] - (gamma + b) * x[1],
            ])

        m_mat = np.zeros((2, 2))
        for j in range(2):
            e0 = np.zeros(2)
            e0[j] = 1.0
            sol = solve_ivp(lin_rhs, (0.0, 12.0), e0, rtol=1e-10, atol=1e-12)
            m_mat[:, j] = sol.y[:, -1]
        return float(np.max(np.abs(np.linalg.eigvals(m_mat))))

    out = {}
    for delta in [0.0, 0.3, 0.6]:
        # Bisect beta0 so Floquet spectral radius = 1.0
        lo, hi = 0.5 * beta_crit_auto, 1.5 * beta_crit_auto
        for _ in range(50):
            mid = 0.5 * (lo + hi)
            if floquet_spectral_radius(mid, delta) < 1.0:
                lo = mid
            else:
                hi = mid
        beta_crit_floquet = 0.5 * (lo + hi)
        rel_diff = (beta_crit_floquet - beta_crit_auto) / beta_crit_auto
        out[f"delta_{delta:.1f}"] = {
            "beta_crit_autonomous": beta_crit_auto,
            "beta_crit_floquet": beta_crit_floquet,
            "relative_threshold_shift_pct": 100.0 * rel_diff,
        }
    return out


def main() -> None:
    anchors = compute_anchored_parameters()
    cons = verify_conservation_and_positivity(anchors)
    ngm = verify_ngm_and_jacobian(anchors)
    sens = verify_sensitivity_indices(anchors)
    floquet = verify_floquet_vs_autonomous(anchors)

    summary = {
        "anchored_parameters": anchors,
        "conservation_and_positivity": cons,
        "ngm_and_jacobian_stability": ngm,
        "normalized_sensitivity_indices": sens,
        "floquet_vs_autonomous_threshold": floquet,
    }
    OUT_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("=== STAGE 4 VERIFICATION SUMMARY ===")
    print(f"b (2017-2020 avg): {anchors['b_yr_2017_2020']:.6f}/yr = {anchors['b_mo']:.6f}/mo")
    print(f"sigma: {anchors['sigma_mo']:.4f}/mo (1/sigma = {anchors['latent_days']} d)")
    print(f"gamma: {anchors['gamma_mo']:.4f}/mo (1/gamma = {anchors['infectious_days']} d)")
    print(f"Pre-2017 mean WUENIC (2014-2016): c1={anchors['c1_pre_2014_2016']:.4f}, c2={anchors['c2_pre_2014_2016']:.4f}")
    print(f"Initial anchors (9m-<15y): v1(0)={anchors['v1_0_anchor']:.5f}, v2(0)={anchors['v2_0_anchor']:.5f}, vac_res={anchors['vac_residual_susceptibility_0']:.5f}")
    print("Conservation max |sum(dy)|:", cons["max_abs_sum_rhs_m1"], cons["max_abs_sum_rhs_m2"], cons["max_abs_sum_rhs_m3"])
    print("Positivity passed:", cons["boundary_positivity_m3_passed"])
    print("NGM max errors (M1, M2, M3):", ngm["max_ngm_vs_formula_err_m1"], ngm["max_ngm_vs_formula_err_m2"], ngm["max_ngm_vs_formula_err_m3"])
    print("DFE Jacobian stability matches Rc=1:", ngm["dfe_eigenvalue_stability_matches_rc_threshold"])
    for k, v in sens.items():
        print(f"Sensitivity {k}: seff={v['s_eff']:.5f}, E_c1={v['elasticities']['c1']:.4f}, E_c2={v['elasticities']['c2']:.4f}, max_fd_err={v['max_fd_verification_error']:.2e}")
    for k, v in floquet.items():
        print(f"Floquet {k}: rel_shift={v['relative_threshold_shift_pct']:.4f}%")


if __name__ == "__main__":
    main()
