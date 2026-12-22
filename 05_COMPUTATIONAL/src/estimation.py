"""
Stage 5 — Negative Binomial MLE Parameter Estimation Module
Project: MEASLES-MATHEMATICAL-MODELLING

Separates statistical estimation from ODE simulation.
Uses Negative Binomial count likelihood with censoring support (e.g. Dec 2018 artifact).
"""

import numpy as np
from scipy.optimize import minimize
from scipy.special import gammaln

from models import FixedBioParams, simulate_monthly_incidence, compute_reproduction_numbers


def negbin_loglik(y_obs: np.ndarray, mu: np.ndarray, kappa: float, mask: np.ndarray) -> float:
    """Negative Binomial log-likelihood summed over unmasked observations."""
    y = y_obs[mask]
    m = np.maximum(mu[mask], 1e-9)
    k = kappa
    ll = (
        gammaln(y + k)
        - gammaln(k)
        - gammaln(y + 1.0)
        + k * np.log(k / (k + m))
        + y * np.log(m / (k + m))
    )
    return float(np.sum(ll))


def fit_model_negbin(
    model_name: str,
    y_obs: np.ndarray,
    mask: np.ndarray,
    N0: float,
    month_edges_days: np.ndarray,
    bio: FixedBioParams,
    seed: int = 42,
    n_starts: int = 4,
) -> dict:
    """
    Multi-start MLE for (beta0, beta1, phi, rho, kappa, I0, s_init_mult).
    Estimated vector theta in transformed space:
      [log(beta0), logit(beta1/0.85), phi_rad_unbounded, logit(rho), log(kappa), log(I0), log(s_init_mult)]
    """
    rng = np.random.default_rng(seed)
    k_params = 7

    bounds = [
        (np.log(0.10), np.log(4.0)),     # beta0 in [0.10, 4.0] /day
        (-4.0, 4.0),                     # beta1 in (0, 0.85)
        (-2.0 * np.pi, 2.0 * np.pi),     # phi phase
        (-5.0, 1.5),                     # rho in (~0.0067, ~0.82)
        (np.log(0.5), np.log(200.0)),    # kappa dispersion
        (np.log(1.0), np.log(50000.0)),  # I0
        (np.log(0.4), np.log(2.5)),      # s_init_mult around DFE
    ]

    def unpack(theta):
        beta0 = np.exp(theta[0])
        beta1 = 0.85 / (1.0 + np.exp(-theta[1]))
        phi = (theta[2] % (2.0 * np.pi)) * (365.25 / (2.0 * np.pi))
        rho = 1.0 / (1.0 + np.exp(-theta[3]))
        kappa = np.exp(theta[4])
        I0 = np.exp(theta[5])
        s_mult = np.exp(theta[6])
        return beta0, beta1, phi, rho, kappa, I0, s_mult

    def neg_ll(theta):
        beta0, beta1, phi, rho, kappa, I0, s_mult = unpack(theta)
        try:
            sim = simulate_monthly_incidence(
                model_name, N0, month_edges_days, beta0, beta1, phi, I0, s_mult, bio
            )
            mu_obs = rho * sim["monthly_true_incidence"]
            ll = negbin_loglik(y_obs, mu_obs, kappa, mask)
            if not np.isfinite(ll):
                return 1e12
            return -ll
        except Exception:
            return 1e12

    best_res = None
    # Deterministic anchor + random restarts
    starts = [
        np.array([np.log(0.55), -0.5, 0.3, np.log(0.15 / 0.85), np.log(10.0), np.log(max(10.0, y_obs[0])), 0.0])
    ]
    for _ in range(n_starts - 1):
        starts.append(np.array([
            rng.uniform(np.log(0.3), np.log(1.5)),
            rng.uniform(-2.0, 1.5),
            rng.uniform(0.0, 2.0 * np.pi),
            rng.uniform(-3.5, 0.0),
            rng.uniform(np.log(2.0), np.log(40.0)),
            rng.uniform(np.log(max(2.0, y_obs[0] * 0.2)), np.log(max(20.0, y_obs[0] * 5.0))),
            rng.uniform(np.log(0.7), np.log(1.4)),
        ]))

    for x0 in starts:
        res = minimize(neg_ll, x0, method="L-BFGS-B", bounds=bounds, options={"maxiter": 80})
        if best_res is None or res.fun < best_res.fun:
            best_res = res

    beta0, beta1, phi, rho, kappa, I0, s_mult = unpack(best_res.x)
    sim = simulate_monthly_incidence(model_name, N0, month_edges_days, beta0, beta1, phi, I0, s_mult, bio)
    mu_obs = rho * sim["monthly_true_incidence"]
    ll = -float(best_res.fun)
    n_obs = int(np.sum(mask))
    aic = 2.0 * k_params - 2.0 * ll
    bic = k_params * np.log(n_obs) - 2.0 * ll
    rmse = float(np.sqrt(np.mean((y_obs[mask] - mu_obs[mask]) ** 2)))
    mae = float(np.mean(np.abs(y_obs[mask] - mu_obs[mask])))
    r0, rc = compute_reproduction_numbers(model_name, beta0, bio)

    return {
        "model": model_name,
        "success": bool(best_res.success),
        "n_obs": n_obs,
        "k_params": k_params,
        "loglik": round(ll, 3),
        "aic": round(aic, 3),
        "bic": round(bic, 3),
        "rmse": round(rmse, 2),
        "mae": round(mae, 2),
        "beta0_per_day": round(float(beta0), 5),
        "beta1_amp": round(float(beta1), 4),
        "phi_days": round(float(phi), 2),
        "rho": round(float(rho), 5),
        "kappa": round(float(kappa), 3),
        "I0": round(float(I0), 2),
        "s_init_mult": round(float(s_mult), 4),
        "R0_intrinsic": round(r0, 4),
        "Rc_control": round(rc, 4),
        "mu_obs": mu_obs,
        "monthly_true_incidence": sim["monthly_true_incidence"],
    }
