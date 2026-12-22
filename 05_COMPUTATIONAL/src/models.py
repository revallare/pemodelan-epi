"""
Stage 5 — Modular Compartmental ODE Models (Simulation Only)
Project: MEASLES-MATHEMATICAL-MODELLING

Separates model simulation from parameter estimation (AGENTS.md Stage 5).
Time unit: days (d).
Primary approved model: M1 (Seasonal SIR) [DEC-012].
Benchmark comparison models: M2 (Seasonal SEIR), M3 (Seasonal SV1V2EIR).
"""

from dataclasses import dataclass
import numpy as np
from scipy.integrate import solve_ivp

DAYS_PER_YEAR = 365.25
OMEGA = 2.0 * np.pi / DAYS_PER_YEAR


@dataclass(frozen=True)
class FixedBioParams:
    """Literature-anchored biological, demographic, and immunization parameters."""
    mu: float = 1.0 / (71.5 * DAYS_PER_YEAR)   # Natural mortality / recruitment (1/day)
    sigma: float = 1.0 / 9.0                   # Latent -> infectious rate (1/day, M2/M3)
    gamma: float = 1.0 / 8.0                   # Recovery rate (1/day)
    eps1: float = 0.840                        # MCV1 efficacy at 9 months
    eps2: float = 0.941                        # MCV2 2-dose efficacy
    p1: float = 0.890                          # WUENIC 2017-2019 mean MCV1
    p2: float = 0.670                          # WUENIC 2017-2019 mean MCV2

    @property
    def s_eff_dfe(self) -> float:
        """Effective susceptible fraction at DFE: 1 - eps1*p1 - (eps2 - eps1)*p2."""
        return 1.0 - self.eps1 * self.p1 - (self.eps2 - self.eps1) * self.p2

    @property
    def p_eff(self) -> float:
        """Effective immunized fraction at DFE."""
        return 1.0 - self.s_eff_dfe


def seasonal_beta(t: float, beta0: float, beta1: float, phi: float) -> float:
    return beta0 * (1.0 + beta1 * np.cos(OMEGA * (t - phi)))


def simulate_monthly_incidence(
    model_name: str,
    N0: float,
    month_edges_days: np.ndarray,
    beta0: float,
    beta1: float,
    phi: float,
    I0: float,
    s_init_mult: float,
    bio: FixedBioParams,
) -> dict:
    """
    Simulate cumulative true incidence per monthly bin [t_{k-1}, t_k].
    Uses cumulative incidence state C(t) inside the ODE for exact numerical integration.
    """
    lam_recruitment = bio.mu * N0
    s_eff_0 = np.clip(bio.s_eff_dfe * s_init_mult, 1e-4, 0.99)

    if model_name == "M1_SIR":
        S0 = s_eff_0 * N0
        R0_init = max(0.0, N0 - S0 - I0)
        y0 = [S0, I0, R0_init, 0.0]

        def ode(t, y):
            S, I, R, C = y
            b = seasonal_beta(t, beta0, beta1, phi)
            inf_flux = b * S * I / N0
            dS = lam_recruitment * bio.s_eff_dfe - inf_flux - bio.mu * S
            dI = inf_flux - (bio.gamma + bio.mu) * I
            dR = lam_recruitment * bio.p_eff + bio.gamma * I - bio.mu * R
            dC = inf_flux
            return [dS, dI, dR, dC]

    elif model_name == "M2_SEIR":
        S0 = s_eff_0 * N0
        E0 = (bio.gamma / bio.sigma) * I0
        R0_init = max(0.0, N0 - S0 - E0 - I0)
        y0 = [S0, E0, I0, R0_init, 0.0]

        def ode(t, y):
            S, E, I, R, C = y
            b = seasonal_beta(t, beta0, beta1, phi)
            inf_flux = b * S * I / N0
            prog_flux = bio.sigma * E
            dS = lam_recruitment * bio.s_eff_dfe - inf_flux - bio.mu * S
            dE = inf_flux - (bio.sigma + bio.mu) * E
            dI = prog_flux - (bio.gamma + bio.mu) * I
            dR = lam_recruitment * bio.p_eff + bio.gamma * I - bio.mu * R
            dC = prog_flux
            return [dS, dE, I * 0.0 + dI, dR, dC]  # clean vector

    elif model_name == "M3_SV1V2EIR":
        # Distribute initial non-recovered across S, V1, V2 proportionally to DFE weights
        w_s = 1.0 - bio.p1
        w_v1 = max(0.0, bio.p1 - bio.p2)
        w_v2 = bio.p2
        denom_eff = w_s + (1.0 - bio.eps1) * w_v1 + (1.0 - bio.eps2) * w_v2
        scale = s_eff_0 / denom_eff if denom_eff > 0 else 1.0
        S0 = min(N0 * 0.9, w_s * scale * N0)
        V1_0 = min(N0 * 0.9, w_v1 * scale * N0)
        V2_0 = min(N0 * 0.9, w_v2 * scale * N0)
        E0 = (bio.gamma / bio.sigma) * I0
        R0_init = max(0.0, N0 - S0 - V1_0 - V2_0 - E0 - I0)
        y0 = [S0, V1_0, V2_0, E0, I0, R0_init, 0.0]

        def ode(t, y):
            S, V1, V2, E, I, R, C = y
            b = seasonal_beta(t, beta0, beta1, phi)
            lam = b * I / N0
            dS = lam_recruitment * (1.0 - bio.p1) - lam * S - bio.mu * S
            dV1 = lam_recruitment * (bio.p1 - bio.p2) - (1.0 - bio.eps1) * lam * V1 - bio.mu * V1
            dV2 = lam_recruitment * bio.p2 - (1.0 - bio.eps2) * lam * V2 - bio.mu * V2
            inf_flux = lam * (S + (1.0 - bio.eps1) * V1 + (1.0 - bio.eps2) * V2)
            prog_flux = bio.sigma * E
            dE = inf_flux - (bio.sigma + bio.mu) * E
            dI = prog_flux - (bio.gamma + bio.mu) * I
            dR = bio.gamma * I - bio.mu * R
            dC = prog_flux
            return [dS, dV1, dV2, dE, dI, dR, dC]
    else:
        raise ValueError(f"Unknown model_name: {model_name}")

    sol = solve_ivp(
        ode,
        (float(month_edges_days[0]), float(month_edges_days[-1])),
        y0,
        t_eval=month_edges_days,
        method="RK45",
        rtol=1e-4,
        atol=1e-6,
    )
    if not sol.success:
        raise RuntimeError(f"ODE solver failed for {model_name}: {sol.message}")

    cum_inc = sol.y[-1]
    monthly_true_inc = np.maximum(np.diff(cum_inc), 1e-9)
    return {
        "t_days": sol.t,
        "states": sol.y[:-1],
        "monthly_true_incidence": monthly_true_inc,
    }


def compute_reproduction_numbers(model_name: str, beta0: float, bio: FixedBioParams) -> tuple[float, float]:
    """Return (R0_intrinsic, Rc_control) from closed-form NGM formulas verified in Stage 4."""
    if model_name == "M1_SIR":
        r0 = beta0 / (bio.gamma + bio.mu)
    else:
        r0 = (beta0 * bio.sigma) / ((bio.sigma + bio.mu) * (bio.gamma + bio.mu))
    rc = r0 * bio.s_eff_dfe
    return float(r0), float(rc)
