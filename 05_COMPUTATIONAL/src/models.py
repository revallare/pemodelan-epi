"""
Pure mechanistic ODE simulation module for Stage 5 (strictly separated from estimation).

Implements the approved nested model family (DEC-014, DEC-015, DEC-016):
  - M1: SIR (3 compartments: S, I, R)
  - M2: SEIR (4 compartments: S, E, I, R)
  - M3: SV1V2EIR (6 compartments: S, V1, V2, E, I, R)
with piecewise smooth monthly integration over integer-month discontinuity intervals,
anchored biological/demographic parameters, cohort-proportional WUENIC coverage,
single-rate MR SIA campaign window (2017-2018), and single-multiplier COVID-19
regime option (R0 none, R1 transmission beta, R2 reporting rho).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal
import math
import numpy as np
from scipy.integrate import solve_ivp

from .data_loader import IndonesiaMeaslesData

ModelFamily = Literal["M1_SIR", "M2_SEIR", "M3_SV1V2EIR"]
RegimeMode = Literal["R0", "R1", "R2"]

# Precomputed integer-month sets (0-indexed months: 0 = Jan 2017, ..., 59 = Dec 2021)
SIA_MONTHS = frozenset({7, 8, 19, 20, 21, 22, 23})  # Aug-Sep 2017; Aug-Dec 2018
COVID_START_MONTH = 39  # Apr 2020
COVID_END_MONTH = 57    # Sep 2021 (exclusive: 39..56 = 18 months)


@dataclass(frozen=True)
class ModelParameters:
    """Free parameter set for a candidate model specification (DEC-014 to DEC-016)."""

    beta0: float       # Baseline effective transmission rate (1/month)
    delta: float       # Seasonal amplitude in [0, 0.85]
    phi: float         # Seasonal peak phase in [0, 12) months (0 = Jan)
    eta_sia: float     # MR SIA transfer rate (1/month) during SIA windows
    kappa_cov: float   # COVID-19 regime multiplier in (0, 1] during Apr 2020-Sep 2021
    rho_eff: float     # Effective reporting fraction in (0, 1]
    s0: float          # Initial unvaccinated susceptible fraction at Jan 2017
    k_disp: float = 10.0  # Negative Binomial overdispersion size parameter


@dataclass(frozen=True)
class SimulationOutput:
    """Deterministic simulation trajectory on a monthly horizon."""

    n_months: int
    t_boundaries: np.ndarray           # length n_months + 1 (0..n_months)
    states_at_boundaries: np.ndarray   # shape (n_months + 1, n_comp)
    true_new_cases_monthly: np.ndarray # integral N(t)*Phi_new(t) dt per month
    expected_cases_monthly: np.ndarray # rho(t_k) * true_new_cases_monthly
    rt_monthly: np.ndarray             # instantaneous R_t(t) evaluated at month midpoints
    r0_intrinsic: float                # autonomous intrinsic R_0
    max_conservation_drift: float      # max |sum(x) - 1.0| across boundaries


def _build_initial_state(
    family: ModelFamily,
    params: ModelParameters,
    data: IndonesiaMeaslesData,
) -> np.ndarray:
    """Construct Stage 4 anchored initial proportions (DEC-015) plus 0 cumulative cases."""
    anch = data.anchored
    gamma_mo = float(anch["gamma_mo"])
    sigma_mo = float(anch["sigma_mo"])
    n_0 = float(anch["n_2017"])
    c_obs_1 = float(anch["c_obs_jan_2017"])

    i0 = c_obs_1 / (params.rho_eff * gamma_mo * n_0)
    e0 = c_obs_1 / (params.rho_eff * sigma_mo * n_0)

    if family == "M1_SIR":
        s_init = params.s0 + float(anch["vac_residual_susceptibility_0"])
        r_init = 1.0 - s_init - i0
        return np.array([s_init, i0, r_init, 0.0], dtype=float)
    elif family == "M2_SEIR":
        s_init = params.s0 + float(anch["vac_residual_susceptibility_0"])
        r_init = 1.0 - s_init - e0 - i0
        return np.array([s_init, e0, i0, r_init, 0.0], dtype=float)
    elif family == "M3_SV1V2EIR":
        v1_0 = float(anch["v1_0_anchor"])
        v2_0 = float(anch["v2_0_anchor"])
        r_init = 1.0 - params.s0 - v1_0 - v2_0 - e0 - i0
        return np.array([params.s0, v1_0, v2_0, e0, i0, r_init, 0.0], dtype=float)
    else:
        raise ValueError(f"Unknown model family: {family}")


def _beta_at(
    t: float,
    beta0: float,
    delta: float,
    phi: float,
    kappa_beta: float,
) -> float:
    return beta0 * kappa_beta * (1.0 + delta * math.cos(2.0 * math.pi * (t - phi) / 12.0))


def simulate_model(
    family: ModelFamily,
    params: ModelParameters,
    data: IndonesiaMeaslesData,
    regime_mode: RegimeMode = "R1",
    n_months: int = 60,
    n_substeps: int = 40,
    scenario_2026_onward: tuple[float, float] | None = None,
    coverage_override_all: dict[int, tuple[float, float]] | None = None,
    extra_sia_schedule: dict[int, float] | None = None,
    solver: Literal["rk4", "dop853"] = "rk4",
) -> SimulationOutput:
    """Integrate the selected compartmental ODE system month-by-month over [0, n_months].

    Integrates piecewise over each unit month [k, k+1] where coverage, SIA indicator,
    and COVID-19 regime indicator are constant (avoiding adaptive solver jumps across
    step discontinuities). Fixed-step RK4 with n_substeps=40 provides smooth objectives
    for optimization and matches DOP853 (rtol=1e-10) to machine-grade precision.
    """
    anch = data.anchored
    b_mo = float(anch["b_mo"])
    sigma_mo = float(anch["sigma_mo"])
    gamma_mo = float(anch["gamma_mo"])
    eps1 = float(anch["eps1"])
    eps2 = float(anch["eps2"])
    theta1 = 1.0 - eps1
    theta2 = 1.0 - eps2

    y_curr = _build_initial_state(family, params, data)
    n_comp = len(y_curr) - 1
    states_hist = np.zeros((n_months + 1, n_comp), dtype=float)
    states_hist[0] = y_curr[:-1]

    true_new = np.zeros(n_months, dtype=float)
    expected = np.zeros(n_months, dtype=float)
    rt_mid = np.zeros(n_months, dtype=float)

    dt = 1.0 / float(n_substeps)
    two_pi_12 = 2.0 * math.pi / 12.0

    # Pre-bind constants for fast inner RK4 step
    beta0 = params.beta0
    delta = params.delta
    phi = params.phi
    eta_sia = params.eta_sia
    kappa_cov = params.kappa_cov
    pop_boundaries = data.population_at(np.arange(n_months + 1, dtype=float))

    for k in range(n_months):
        year = 2017 + (k // 12)
        if coverage_override_all is not None and year in coverage_override_all:
            c1, c2 = coverage_override_all[year]
        elif scenario_2026_onward is not None and year >= 2026:
            c1, c2 = scenario_2026_onward
        else:
            c1, c2 = data.coverage_at_year(year)

        p_eff = eps1 * (c1 - c2) + eps2 * c2
        u_sia = eta_sia if (k in SIA_MONTHS) else 0.0
        if extra_sia_schedule is not None and k in extra_sia_schedule:
            u_sia += float(extra_sia_schedule[k])
        in_cov = (COVID_START_MONTH <= k < COVID_END_MONTH)
        kappa_beta = kappa_cov if (regime_mode == "R1" and in_cov) else 1.0
        kappa_rho = kappa_cov if (regime_mode == "R2" and in_cov) else 1.0

        # Linear N(t) endpoints on [k, k+1] (all BPS breakpoints are integers)
        n_start = float(pop_boundaries[k])
        n_end = float(pop_boundaries[k + 1])
        n_slope = n_end - n_start

        cum_before = y_curr[-1]

        if solver == "rk4":
            if family == "M1_SIR":
                s, inf, r, c_cum = float(y_curr[0]), float(y_curr[1]), float(y_curr[2]), float(y_curr[3])
                in_s = b_mo * (1.0 - p_eff)
                in_r = b_mo * p_eff
                ex_s = b_mo + u_sia
                ex_i = gamma_mo + b_mo

                def step_rhs_m1(tt: float, ss: float, ii: float, rr: float):
                    bt = beta0 * kappa_beta * (1.0 + delta * math.cos(two_pi_12 * (tt - phi)))
                    nt = n_start + n_slope * (tt - k)
                    inc_rate = bt * ss * ii
                    return (
                        in_s - inc_rate - ex_s * ss,
                        inc_rate - ex_i * ii,
                        in_r + gamma_mo * ii + u_sia * ss - b_mo * rr,
                        nt * inc_rate,
                    )

                for j in range(n_substeps):
                    t0 = k + j * dt
                    tm = t0 + 0.5 * dt
                    t1 = t0 + dt
                    k1s, k1i, k1r, k1c = step_rhs_m1(t0, s, inf, r)
                    k2s, k2i, k2r, k2c = step_rhs_m1(tm, s + 0.5 * dt * k1s, inf + 0.5 * dt * k1i, r + 0.5 * dt * k1r)
                    k3s, k3i, k3r, k3c = step_rhs_m1(tm, s + 0.5 * dt * k2s, inf + 0.5 * dt * k2i, r + 0.5 * dt * k2r)
                    k4s, k4i, k4r, k4c = step_rhs_m1(t1, s + dt * k3s, inf + dt * k3i, r + dt * k3r)
                    s += (dt / 6.0) * (k1s + 2.0 * k2s + 2.0 * k3s + k4s)
                    inf += (dt / 6.0) * (k1i + 2.0 * k2i + 2.0 * k3i + k4i)
                    r += (dt / 6.0) * (k1r + 2.0 * k2r + 2.0 * k3r + k4r)
                    c_cum += (dt / 6.0) * (k1c + 2.0 * k2c + 2.0 * k3c + k4c)

                y_curr = np.array([s, inf, r, c_cum], dtype=float)

            elif family == "M2_SEIR":
                s, exp_, inf, r, c_cum = (
                    float(y_curr[0]), float(y_curr[1]), float(y_curr[2]), float(y_curr[3]), float(y_curr[4])
                )
                in_s = b_mo * (1.0 - p_eff)
                in_r = b_mo * p_eff
                ex_s = b_mo + u_sia
                ex_e = sigma_mo + b_mo
                ex_i = gamma_mo + b_mo

                def step_rhs_m2(tt: float, ss: float, ee: float, ii: float, rr: float):
                    bt = beta0 * kappa_beta * (1.0 + delta * math.cos(two_pi_12 * (tt - phi)))
                    nt = n_start + n_slope * (tt - k)
                    foi_s = bt * ss * ii
                    prog = sigma_mo * ee
                    return (
                        in_s - foi_s - ex_s * ss,
                        foi_s - ex_e * ee,
                        prog - ex_i * ii,
                        in_r + gamma_mo * ii + u_sia * ss - b_mo * rr,
                        nt * prog,
                    )

                for j in range(n_substeps):
                    t0 = k + j * dt
                    tm = t0 + 0.5 * dt
                    t1 = t0 + dt
                    k1s, k1e, k1i, k1r, k1c = step_rhs_m2(t0, s, exp_, inf, r)
                    k2s, k2e, k2i, k2r, k2c = step_rhs_m2(
                        tm, s + 0.5 * dt * k1s, exp_ + 0.5 * dt * k1e, inf + 0.5 * dt * k1i, r + 0.5 * dt * k1r
                    )
                    k3s, k3e, k3i, k3r, k3c = step_rhs_m2(
                        tm, s + 0.5 * dt * k2s, exp_ + 0.5 * dt * k2e, inf + 0.5 * dt * k2i, r + 0.5 * dt * k2r
                    )
                    k4s, k4e, k4i, k4r, k4c = step_rhs_m2(
                        t1, s + dt * k3s, exp_ + dt * k3e, inf + dt * k3i, r + dt * k3r
                    )
                    s += (dt / 6.0) * (k1s + 2.0 * k2s + 2.0 * k3s + k4s)
                    exp_ += (dt / 6.0) * (k1e + 2.0 * k2e + 2.0 * k3e + k4e)
                    inf += (dt / 6.0) * (k1i + 2.0 * k2i + 2.0 * k3i + k4i)
                    r += (dt / 6.0) * (k1r + 2.0 * k2r + 2.0 * k3r + k4r)
                    c_cum += (dt / 6.0) * (k1c + 2.0 * k2c + 2.0 * k3c + k4c)

                y_curr = np.array([s, exp_, inf, r, c_cum], dtype=float)

            else:  # M3_SV1V2EIR
                s, v1, v2, exp_, inf, r, c_cum = (
                    float(y_curr[0]), float(y_curr[1]), float(y_curr[2]),
                    float(y_curr[3]), float(y_curr[4]), float(y_curr[5]), float(y_curr[6])
                )
                in_s = b_mo * (1.0 - c1)
                in_v1 = b_mo * (c1 - c2)
                in_v2 = b_mo * c2
                ex_sv = b_mo + u_sia
                ex_e = sigma_mo + b_mo
                ex_i = gamma_mo + b_mo

                def step_rhs_m3(tt: float, ss: float, vv1: float, vv2: float, ee: float, ii: float, rr: float):
                    bt = beta0 * kappa_beta * (1.0 + delta * math.cos(two_pi_12 * (tt - phi)))
                    nt = n_start + n_slope * (tt - k)
                    lam = bt * ii
                    inf_s = lam * ss
                    inf_v1 = theta1 * lam * vv1
                    inf_v2 = theta2 * lam * vv2
                    prog = sigma_mo * ee
                    return (
                        in_s - inf_s - ex_sv * ss,
                        in_v1 - inf_v1 - ex_sv * vv1,
                        in_v2 + u_sia * (ss + vv1) - inf_v2 - b_mo * vv2,
                        (inf_s + inf_v1 + inf_v2) - ex_e * ee,
                        prog - ex_i * ii,
                        gamma_mo * ii - b_mo * rr,
                        nt * prog,
                    )

                for j in range(n_substeps):
                    t0 = k + j * dt
                    tm = t0 + 0.5 * dt
                    t1 = t0 + dt
                    k1 = step_rhs_m3(t0, s, v1, v2, exp_, inf, r)
                    k2 = step_rhs_m3(
                        tm, s + 0.5 * dt * k1[0], v1 + 0.5 * dt * k1[1], v2 + 0.5 * dt * k1[2],
                        exp_ + 0.5 * dt * k1[3], inf + 0.5 * dt * k1[4], r + 0.5 * dt * k1[5]
                    )
                    k3 = step_rhs_m3(
                        tm, s + 0.5 * dt * k2[0], v1 + 0.5 * dt * k2[1], v2 + 0.5 * dt * k2[2],
                        exp_ + 0.5 * dt * k2[3], inf + 0.5 * dt * k2[4], r + 0.5 * dt * k2[5]
                    )
                    k4 = step_rhs_m3(
                        t1, s + dt * k3[0], v1 + dt * k3[1], v2 + dt * k3[2],
                        exp_ + dt * k3[3], inf + dt * k3[4], r + dt * k3[5]
                    )
                    s += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
                    v1 += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
                    v2 += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
                    exp_ += (dt / 6.0) * (k1[3] + 2.0 * k2[3] + 2.0 * k3[3] + k4[3])
                    inf += (dt / 6.0) * (k1[4] + 2.0 * k2[4] + 2.0 * k3[4] + k4[4])
                    r += (dt / 6.0) * (k1[5] + 2.0 * k2[5] + 2.0 * k3[5] + k4[5])
                    c_cum += (dt / 6.0) * (k1[6] + 2.0 * k2[6] + 2.0 * k3[6] + k4[6])

                y_curr = np.array([s, v1, v2, exp_, inf, r, c_cum], dtype=float)
        else:
            # High-accuracy DOP853 piecewise check solver
            def ivp_rhs(tt: float, yy: np.ndarray):
                bt = _beta_at(tt, beta0, delta, phi, kappa_beta)
                nt = n_start + n_slope * (tt - k)
                if family == "M1_SIR":
                    ss, ii, rr, _ = yy
                    inc_rate = bt * ss * ii
                    return [
                        b_mo * (1.0 - p_eff) - inc_rate - (b_mo + u_sia) * ss,
                        inc_rate - (gamma_mo + b_mo) * ii,
                        b_mo * p_eff + gamma_mo * ii + u_sia * ss - b_mo * rr,
                        nt * inc_rate,
                    ]
                elif family == "M2_SEIR":
                    ss, ee, ii, rr, _ = yy
                    foi_s = bt * ss * ii
                    prog = sigma_mo * ee
                    return [
                        b_mo * (1.0 - p_eff) - foi_s - (b_mo + u_sia) * ss,
                        foi_s - (sigma_mo + b_mo) * ee,
                        prog - (gamma_mo + b_mo) * ii,
                        b_mo * p_eff + gamma_mo * ii + u_sia * ss - b_mo * rr,
                        nt * prog,
                    ]
                else:
                    ss, vv1, vv2, ee, ii, rr, _ = yy
                    lam = bt * ii
                    prog = sigma_mo * ee
                    return [
                        b_mo * (1.0 - c1) - lam * ss - (b_mo + u_sia) * ss,
                        b_mo * (c1 - c2) - theta1 * lam * vv1 - (b_mo + u_sia) * vv1,
                        b_mo * c2 + u_sia * (ss + vv1) - theta2 * lam * vv2 - b_mo * vv2,
                        lam * (ss + theta1 * vv1 + theta2 * vv2) - (sigma_mo + b_mo) * ee,
                        prog - (gamma_mo + b_mo) * ii,
                        gamma_mo * ii - b_mo * rr,
                        nt * prog,
                    ]

            sol = solve_ivp(ivp_rhs, (float(k), float(k + 1)), y_curr, method="DOP853", rtol=1e-10, atol=1e-12)
            if not sol.success:
                raise RuntimeError(f"DOP853 integration failed on month {k}: {sol.message}")
            y_curr = sol.y[:, -1]

        states_hist[k + 1] = y_curr[:-1]
        inc_k = max(0.0, float(y_curr[-1] - cum_before))
        true_new[k] = inc_k
        expected[k] = params.rho_eff * kappa_rho * inc_k

        # Instantaneous R_t evaluated at month midpoint state approximation
        t_mid = k + 0.5
        beta_mid = _beta_at(t_mid, beta0, delta, phi, kappa_beta)
        if family == "M1_SIR":
            s_eff_mid = 0.5 * (states_hist[k, 0] + states_hist[k + 1, 0])
            r0_eff = beta_mid / (gamma_mo + b_mo)
        elif family == "M2_SEIR":
            s_eff_mid = 0.5 * (states_hist[k, 0] + states_hist[k + 1, 0])
            r0_eff = beta_mid * sigma_mo / ((sigma_mo + b_mo) * (gamma_mo + b_mo))
        else:
            s_mid = 0.5 * (states_hist[k, 0] + states_hist[k + 1, 0])
            v1_mid = 0.5 * (states_hist[k, 1] + states_hist[k + 1, 1])
            v2_mid = 0.5 * (states_hist[k, 2] + states_hist[k + 1, 2])
            s_eff_mid = s_mid + theta1 * v1_mid + theta2 * v2_mid
            r0_eff = beta_mid * sigma_mo / ((sigma_mo + b_mo) * (gamma_mo + b_mo))
        rt_mid[k] = r0_eff * s_eff_mid

    if family == "M1_SIR":
        r0_intr = beta0 / (gamma_mo + b_mo)
    else:
        r0_intr = beta0 * sigma_mo / ((sigma_mo + b_mo) * (gamma_mo + b_mo))

    max_drift = float(np.max(np.abs(np.sum(states_hist, axis=1) - 1.0)))

    return SimulationOutput(
        n_months=n_months,
        t_boundaries=np.arange(n_months + 1, dtype=float),
        states_at_boundaries=states_hist,
        true_new_cases_monthly=true_new,
        expected_cases_monthly=expected,
        rt_monthly=rt_mid,
        r0_intrinsic=r0_intr,
        max_conservation_drift=max_drift,
    )


def compute_rc(
    family: ModelFamily,
    beta0: float,
    c1: float,
    c2: float,
    data: IndonesiaMeaslesData,
) -> float:
    """Compute autonomous Control Reproduction Number Rc at constant coverage (c1, c2)."""
    anch = data.anchored
    b_mo = float(anch["b_mo"])
    sigma_mo = float(anch["sigma_mo"])
    gamma_mo = float(anch["gamma_mo"])
    eps1 = float(anch["eps1"])
    eps2 = float(anch["eps2"])

    s_eff_star = 1.0 - eps1 * (c1 - c2) - eps2 * c2
    if family == "M1_SIR":
        r0 = beta0 / (gamma_mo + b_mo)
    else:
        r0 = beta0 * sigma_mo / ((sigma_mo + b_mo) * (gamma_mo + b_mo))
    return float(r0 * s_eff_star)
