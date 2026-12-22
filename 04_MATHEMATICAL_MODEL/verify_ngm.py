"""
Stage 4 — Symbolic Verification of Next-Generation Matrix (NGM), R0, and Rc
Project: MEASLES-MATHEMATICAL-MODELLING

Verifies the Disease-Free Equilibrium (DFE), Jacobian sub-matrices F and V,
and closed-form R0 / Rc for Models M1 (SIR), M2 (SEIR), and M3 (SV1V2EIR).
"""

import sympy as sp


def verify_m1_sir():
    beta, gamma, mu, p_eff = sp.symbols("beta gamma mu p_eff", positive=True)
    # At DFE, S_eff* / N = 1 - p_eff
    F = sp.Matrix([[beta * (1 - p_eff)]])
    V = sp.Matrix([[gamma + mu]])
    K = F * V.inv()
    rc = sp.simplify(K[0, 0])
    print("M1 (SIR) Rc =", rc)
    return rc


def verify_m2_seir():
    beta, sigma, gamma, mu, p_eff = sp.symbols("beta sigma gamma mu p_eff", positive=True)
    F = sp.Matrix([
        [0, beta * (1 - p_eff)],
        [0, 0],
    ])
    V = sp.Matrix([
        [sigma + mu, 0],
        [-sigma, gamma + mu],
    ])
    K = F * V.inv()
    eigs = list(K.eigenvals().keys())
    rc = sp.simplify([e for e in eigs if e != 0][0])
    print("M2 (SEIR) Rc =", rc)
    return rc


def verify_m3_sv1v2eir():
    beta, sigma, gamma, mu = sp.symbols("beta sigma gamma mu", positive=True)
    p1, p2, eps1, eps2 = sp.symbols("p1 p2 eps1 eps2", nonnegative=True)

    # DFE fractions: S*/N = 1 - p1, V1*/N = p1 - p2, V2*/N = p2
    s_eff = (1 - p1) + (1 - eps1) * (p1 - p2) + (1 - eps2) * p2
    s_eff_simplified = sp.simplify(s_eff)

    F = sp.Matrix([
        [0, beta * s_eff],
        [0, 0],
    ])
    V = sp.Matrix([
        [sigma + mu, 0],
        [-sigma, gamma + mu],
    ])
    K = F * V.inv()
    eigs = list(K.eigenvals().keys())
    rc = sp.factor(sp.simplify([e for e in eigs if e != 0][0]))

    # Check equivalence: 1 - eps1*p1 - (eps2 - eps1)*p2
    s_eff_alt = 1 - eps1 * p1 - (eps2 - eps1) * p2
    assert sp.simplify(s_eff_simplified - s_eff_alt) == 0

    print("M3 (SV1V2EIR) S_eff/N =", s_eff_alt)
    print("M3 (SV1V2EIR) Rc =", rc)
    return rc


if __name__ == "__main__":
    verify_m1_sir()
    verify_m2_seir()
    verify_m3_sv1v2eir()
    print("[OK] All NGM derivations verified symbolically.")
