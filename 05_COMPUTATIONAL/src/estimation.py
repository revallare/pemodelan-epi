"""
Parameter estimation and model selection module for Stage 5.

Strictly separated from mechanistic simulation (src/models.py) per AGENTS.md.
Implements Negative Binomial MLE on raw monthly incidence counts (LIT-038),
Cartesian seasonal harmonic transform (cs, ss) to avoid phase wrap discontinuities,
and Rt(0)-conditioned search reparameterization (mapping exact Stage 4 bounds on s0)
for stable global optimization across the coupled (beta0, s0) endemic valley.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
import math
from typing import Literal
import numpy as np
from scipy.optimize import differential_evolution, minimize
from scipy.special import gammaln

from .data_loader import IndonesiaMeaslesData
from .models import ModelFamily, ModelParameters, RegimeMode, SimulationOutput, compute_rc, simulate_model

AblationLevel = Literal["B0", "B1", "B2", "B3"]


@dataclass(frozen=True)
class ModelSpec:
    """Explicit configuration identifying a candidate model in the nested hierarchy."""

    spec_id: str
    family: ModelFamily
    ablation: AblationLevel
    regime_mode: RegimeMode
    description: str

    @property
    def has_seasonality(self) -> bool:
        return self.ablation in ("B1", "B2", "B3")

    @property
    def has_sia(self) -> bool:
        return self.ablation in ("B2", "B3")

    @property
    def has_covid_regime(self) -> bool:
        return self.ablation == "B3" and self.regime_mode in ("R1", "R2")


@dataclass
class FitResult:
    """Complete fitted outcome and diagnostic metrics for one ModelSpec."""

    spec: ModelSpec
    params: ModelParameters
    n_obs: int
    n_ode_obs_params: int
    n_total_params: int
    log_likelihood: float
    aic: float
    aicc: float
    bic: float
    rmse: float
    mae: float
    pearson_chi2_over_df: float
    r0_intrinsic: float
    rc_2017: float
    rc_2019: float
    rc_2021: float
    rc_2025: float
    sim_rk4: SimulationOutput
    sim_dop853: SimulationOutput
    dop853_nll_abs_diff: float
    rk4_vs_dop853_max_case_diff: float
    optimizer_success: bool
    n_nll_evals: int

    def to_summary_dict(self) -> dict:
        return {
            "spec_id": self.spec.spec_id,
            "family": self.spec.family,
            "ablation": self.spec.ablation,
            "regime_mode": self.spec.regime_mode,
            "description": self.spec.description,
            "n_obs": self.n_obs,
            "n_ode_obs_params": self.n_ode_obs_params,
            "n_total_params": self.n_total_params,
            "params": asdict(self.params),
            "log_likelihood": self.log_likelihood,
            "aic": self.aic,
            "aicc": self.aicc,
            "bic": self.bic,
            "rmse": self.rmse,
            "mae": self.mae,
            "pearson_chi2_over_df": self.pearson_chi2_over_df,
            "r0_intrinsic": self.r0_intrinsic,
            "rc_2017": self.rc_2017,
            "rc_2019": self.rc_2019,
            "rc_2021": self.rc_2021,
            "rc_2025": self.rc_2025,
            "max_conservation_drift": self.sim_dop853.max_conservation_drift,
            "dop853_nll_abs_diff": self.dop853_nll_abs_diff,
            "rk4_vs_dop853_max_case_diff": self.rk4_vs_dop853_max_case_diff,
            "optimizer_success": self.optimizer_success,
            "n_nll_evals": self.n_nll_evals,
        }


def negbin_loglik(y_obs: np.ndarray, mu_pred: np.ndarray, k_disp: float) -> float:
    """Exact Negative Binomial log-likelihood for count series y_obs given mean mu_pred and size k_disp."""
    mu = np.maximum(mu_pred, 1e-12)
    k = max(float(k_disp), 1e-6)
    y = y_obs.astype(float)
    ll = (
        gammaln(y + k)
        - gammaln(k)
        - gammaln(y + 1.0)
        + k * np.log(k / (k + mu))
        + y * np.log(mu / (k + mu))
    )
    return float(np.sum(ll))


def _r0_multiplier(family: ModelFamily, data: IndonesiaMeaslesData) -> float:
    anch = data.anchored
    b_mo = float(anch["b_mo"])
    sigma_mo = float(anch["sigma_mo"])
    gamma_mo = float(anch["gamma_mo"])
    if family == "M1_SIR":
        return 1.0 / (gamma_mo + b_mo)
    return sigma_mo / ((sigma_mo + b_mo) * (gamma_mo + b_mo))


def _pack_params(params: ModelParameters, spec: ModelSpec, data: IndonesiaMeaslesData) -> np.ndarray:
    """Convert physical ModelParameters -> Rt0-conditioned optimizer coordinates."""
    r0_mult = _r0_multiplier(spec.family, data)
    vres = float(data.anchored["vac_residual_susceptibility_0"])
    r0 = params.beta0 * r0_mult
    rt0 = r0 * (params.s0 + vres)
    vec = [
        float(np.clip(params.beta0, 2.01, 149.9)),
        math.log(float(np.clip(params.rho_eff, 0.00105, 0.999))),
        float(np.clip(rt0, 0.61, 1.49)),
    ]
    if spec.has_seasonality:
        ang = 2.0 * math.pi * params.phi / 12.0
        d_clamped = min(params.delta, 0.84)
        vec.extend([d_clamped * math.cos(ang), d_clamped * math.sin(ang)])
    if spec.has_sia:
        vec.append(float(np.clip(params.eta_sia, 0.0, 0.999)))
    if spec.has_covid_regime:
        vec.append(float(np.clip(params.kappa_cov, 0.051, 0.999)))
    vec.append(math.log(float(np.clip(params.k_disp, 0.11, 990.0))))
    return np.array(vec, dtype=float)


def _unpack_vector(
    x: np.ndarray,
    spec: ModelSpec,
    data: IndonesiaMeaslesData,
) -> tuple[ModelParameters | None, float]:
    """Map Rt0-conditioned optimizer vector x -> (ModelParameters, penalty).

    Coordinate order: [beta0, log(rho_eff), Rt0, (cs, ss), (eta_sia), (kappa_cov), log(k_disp)]
    Strictly enforces Stage 4 Section 4.3C physical bounds on all parameters incl. s0 in [0.005, 0.30].
    """
    anch = data.anchored
    vres = float(anch["vac_residual_susceptibility_0"])
    r0_mult = _r0_multiplier(spec.family, data)

    idx = 0
    beta0 = float(x[idx]); idx += 1
    rho_eff = math.exp(float(x[idx])); idx += 1
    rt0 = float(x[idx]); idx += 1

    r0 = beta0 * r0_mult
    s0 = (rt0 / r0) - vres
    if s0 < 0.005 or s0 > 0.30:
        excess = max(0.005 - s0, s0 - 0.30)
        return None, 1e9 + 1e7 * (excess ** 2)

    if spec.has_seasonality:
        cs = float(x[idx]); idx += 1
        ss = float(x[idx]); idx += 1
        delta = math.hypot(cs, ss)
        if delta > 0.85:
            return None, 1e9 + 1e7 * ((delta - 0.85) ** 2)
        phi = (12.0 / (2.0 * math.pi) * math.atan2(ss, cs)) % 12.0
    else:
        delta = 0.0
        phi = 0.0

    if spec.has_sia:
        eta_sia = float(x[idx]); idx += 1
    else:
        eta_sia = 0.0

    if spec.has_covid_regime:
        kappa_cov = float(x[idx]); idx += 1
    else:
        kappa_cov = 1.0

    k_disp = math.exp(float(x[idx])); idx += 1

    params = ModelParameters(
        beta0=beta0,
        delta=delta,
        phi=phi,
        eta_sia=eta_sia,
        kappa_cov=kappa_cov,
        rho_eff=rho_eff,
        s0=s0,
        k_disp=k_disp,
    )
    return params, 0.0


def _parameter_bounds(spec: ModelSpec) -> list[tuple[float, float]]:
    """Optimizer coordinate bounds mapping cleanly to Stage 4 Section 4.3C."""
    bounds = [
        (2.0, 150.0),                         # beta0 (1/month)
        (math.log(0.001), math.log(1.0)),     # log(rho_eff)
        (0.60, 1.50),                         # Rt(0) conditioning coordinate
    ]
    if spec.has_seasonality:
        bounds.extend([(-0.85, 0.85), (-0.85, 0.85)])  # cs, ss
    if spec.has_sia:
        bounds.append((0.0, 1.0))             # eta_sia (1/month)
    if spec.has_covid_regime:
        bounds.append((0.05, 1.0))            # kappa_cov
    bounds.append((math.log(0.1), math.log(1000.0)))  # log(k_disp)
    return bounds


def fit_model_spec(
    spec: ModelSpec,
    data: IndonesiaMeaslesData,
    seed: int = 20261202,
    de_maxiter: int = 45,
    de_popsize: int = 7,
    n_local_starts: int = 10,
    warm_starts: list[ModelParameters] | None = None,
) -> FitResult:
    """Fit one candidate ModelSpec to the 60 monthly Indonesian suspected measles counts."""
    bounds = _parameter_bounds(spec)
    n_obs = len(data.observed_cases)
    n_total_params = len(bounds)
    n_ode_obs_params = n_total_params - 1
    eval_counter = {"n": 0}

    def objective(x: np.ndarray) -> float:
        eval_counter["n"] += 1
        for j, (lo, hi) in enumerate(bounds):
            if x[j] < lo or x[j] > hi:
                return 1e10 + 1e6 * float(max(lo - x[j], x[j] - hi) ** 2)
        params, pen = _unpack_vector(x, spec, data)
        if params is None:
            return pen
        sim = simulate_model(
            spec.family,
            params,
            data,
            regime_mode=spec.regime_mode,
            n_months=n_obs,
            n_substeps=20,
            solver="rk4",
        )
        ll = negbin_loglik(data.observed_cases, sim.expected_cases_monthly, params.k_disp)
        if not np.isfinite(ll):
            return 1e12
        return -ll

    # Global search using seeded Differential Evolution
    de_res = differential_evolution(
        objective,
        bounds=bounds,
        seed=seed,
        maxiter=de_maxiter,
        popsize=de_popsize,
        tol=1e-4,
        mutation=(0.5, 1.0),
        recombination=0.7,
        polish=False,
    )

    candidate_xs = [de_res.x]

    if warm_starts:
        for wp in warm_starts:
            candidate_xs.append(_pack_params(wp, spec, data))

    # Deterministic structured restarts covering textbook R0 in [6, 22] and Jan seasonal peak
    r0_mult = _r0_multiplier(spec.family, data)
    rng = np.random.default_rng(seed + 101)
    for r0_try in (7.0, 10.0, 14.0, 18.0):
        for rho_try in (0.03, 0.25):
            wp = ModelParameters(
                beta0=r0_try / r0_mult,
                delta=0.35 if spec.has_seasonality else 0.0,
                phi=0.8 if spec.has_seasonality else 0.0,
                eta_sia=0.05 if spec.has_sia else 0.0,
                kappa_cov=0.25 if spec.regime_mode == "R2" else (0.55 if spec.regime_mode == "R1" else 1.0),
                rho_eff=rho_try,
                s0=max(0.008, 1.0 / r0_try - float(data.anchored["vac_residual_susceptibility_0"])),
                k_disp=4.0,
            )
            candidate_xs.append(_pack_params(wp, spec, data))

    for _ in range(n_local_starts):
        x0 = np.array([rng.uniform(lo, hi) for (lo, hi) in bounds], dtype=float)
        if spec.has_seasonality:
            ang = rng.uniform(0.0, 2.0 * math.pi)
            rad = rng.uniform(0.05, 0.65)
            x0[3] = rad * math.cos(ang)
            x0[4] = rad * math.sin(ang)
        candidate_xs.append(x0)

    best_x = de_res.x
    best_nll = float(de_res.fun)

    # Polish top 3 starting candidates with strict maxfev budgets
    scored = sorted([(objective(cand), cand) for cand in candidate_xs], key=lambda item: item[0])
    top_k = [item[1] for item in scored[:3]]

    for start_x in top_k:
        res_nm = minimize(
            objective,
            start_x,
            method="Nelder-Mead",
            options={"maxfev": 700, "xatol": 1e-4, "fatol": 1e-4},
        )
        res_pw = minimize(
            objective,
            res_nm.x,
            method="Powell",
            bounds=bounds,
            options={"maxfev": 700, "xtol": 1e-4, "ftol": 1e-4},
        )
        res_lbfgs = minimize(
            objective,
            res_pw.x,
            method="L-BFGS-B",
            bounds=bounds,
            options={"maxfun": 250, "ftol": 1e-8},
        )
        for cand_res in (res_nm, res_pw, res_lbfgs):
            if cand_res.fun < best_nll:
                p_check, pen_check = _unpack_vector(cand_res.x, spec, data)
                if p_check is not None and pen_check == 0.0:
                    best_nll = float(cand_res.fun)
                    best_x = cand_res.x.copy()

    best_params, _ = _unpack_vector(best_x, spec, data)
    assert best_params is not None

    sim_rk4 = simulate_model(
        spec.family, best_params, data, regime_mode=spec.regime_mode, n_months=n_obs, n_substeps=40, solver="rk4"
    )
    sim_dop = simulate_model(
        spec.family, best_params, data, regime_mode=spec.regime_mode, n_months=n_obs, solver="dop853"
    )

    ll_rk4 = negbin_loglik(data.observed_cases, sim_rk4.expected_cases_monthly, best_params.k_disp)
    ll_dop = negbin_loglik(data.observed_cases, sim_dop.expected_cases_monthly, best_params.k_disp)

    y_obs = data.observed_cases.astype(float)
    mu_dop = sim_dop.expected_cases_monthly
    resid = y_obs - mu_dop
    rmse = float(np.sqrt(np.mean(resid ** 2)))
    mae = float(np.mean(np.abs(resid)))

    var_nb = mu_dop + (mu_dop ** 2) / best_params.k_disp
    df = max(1, n_obs - n_total_params)
    pearson_chi2_df = float(np.sum((resid ** 2) / var_nb) / df)

    aic = 2.0 * n_total_params - 2.0 * ll_dop
    aicc = aic + (2.0 * n_total_params * (n_total_params + 1.0)) / max(1, n_obs - n_total_params - 1)
    bic = n_total_params * math.log(n_obs) - 2.0 * ll_dop

    return FitResult(
        spec=spec,
        params=best_params,
        n_obs=n_obs,
        n_ode_obs_params=n_ode_obs_params,
        n_total_params=n_total_params,
        log_likelihood=ll_dop,
        aic=aic,
        aicc=aicc,
        bic=bic,
        rmse=rmse,
        mae=mae,
        pearson_chi2_over_df=pearson_chi2_df,
        r0_intrinsic=sim_dop.r0_intrinsic,
        rc_2017=compute_rc(spec.family, best_params.beta0, data.wuenic_mcv1[2017], data.wuenic_mcv2[2017], data),
        rc_2019=compute_rc(spec.family, best_params.beta0, data.wuenic_mcv1[2019], data.wuenic_mcv2[2019], data),
        rc_2021=compute_rc(spec.family, best_params.beta0, data.wuenic_mcv1[2021], data.wuenic_mcv2[2021], data),
        rc_2025=compute_rc(spec.family, best_params.beta0, data.wuenic_mcv1[2025], data.wuenic_mcv2[2025], data),
        sim_rk4=sim_rk4,
        sim_dop853=sim_dop,
        dop853_nll_abs_diff=float(abs(ll_dop - ll_rk4)),
        rk4_vs_dop853_max_case_diff=float(np.max(np.abs(sim_rk4.expected_cases_monthly - mu_dop))),
        optimizer_success=bool(np.isfinite(ll_dop)),
        n_nll_evals=int(eval_counter["n"]),
    )
