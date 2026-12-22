"""
Stage 5 — Computational Execution Script
Project: MEASLES-MATHEMATICAL-MODELLING

Executes:
1. National calibration (Jan 2017 - Mar 2020, censoring Dec 2018) for M1_SIR (primary)
   plus M2_SEIR and M3_SV1V2EIR (comparative benchmarks).
2. Provincial sensitivity calibrations (Aceh, DI Yogyakarta, DKI Jakarta) for M1_SIR [DEC-011].
3. Saves structured CSV/JSON outputs and reproducible fit figures in 05_COMPUTATIONAL/results/.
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

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "05_COMPUTATIONAL" / "src"))

from models import FixedBioParams
from estimation import fit_model_negbin

PROC = ROOT / "02_DATA_AUDIT" / "processed_data"
RES_DIR = ROOT / "05_COMPUTATIONAL" / "results"
RES_DIR.mkdir(parents=True, exist_ok=True)


def build_month_edges(dates: pd.Series) -> np.ndarray:
    """Exact calendar day edges [0, d1, d1+d2, ...] for monthly integration."""
    edges = [0.0]
    for dt in dates:
        next_dt = dt + pd.DateOffset(months=1)
        edges.append(edges[-1] + float((next_dt - dt).days))
    return np.array(edges, dtype=float)


def main():
    df_m = pd.read_csv(PROC / "measles_monthly_province_2017_2021.csv", parse_dates=["date"])
    df_pop = pd.read_csv(PROC / "population_province_2017_2026.csv")
    df_w = pd.read_csv(PROC / "immunization_wuenic_national_2014_2025.csv")
    df_adm = pd.read_csv(PROC / "immunization_admin_province_2017_2021.csv")

    # Pre-COVID calibration window: Jan 2017 - Mar 2020 (39 months), Dec 2018 censored
    df_pre = df_m[df_m["regime"] == "PRE_COVID"].copy()
    nat = (
        df_pre.groupby(["date", "year", "month"], as_index=False)["suspected_cases"]
        .sum()
        .sort_values("date")
        .reset_index(drop=True)
    )
    y_nat = nat["suspected_cases"].to_numpy(dtype=float)
    mask_nat = ~((nat["year"] == 2018) & (nat["month"] == 12)).to_numpy()
    edges = build_month_edges(nat["date"])

    N0_nat = float(df_pop[(df_pop["is_national"]) & (df_pop["year"] == 2017)]["population"].iloc[0])
    p1_nat = float(df_w[df_w["year"].between(2017, 2019)]["mcv1_wuenic_pct"].mean() / 100.0)
    p2_nat = float(df_w[df_w["year"].between(2017, 2019)]["mcv2_wuenic_pct"].mean() / 100.0)
    bio_nat = FixedBioParams(p1=p1_nat, p2=p2_nat)

    # 1. Fit National Models (M1 primary + M2/M3 benchmark)
    nat_results = []
    nat_preds = pd.DataFrame({
        "date": nat["date"],
        "year": nat["year"],
        "month": nat["month"],
        "observed_cases": y_nat,
        "censored_in_fit": ~mask_nat,
    })

    for mname in ["M1_SIR", "M2_SEIR", "M3_SV1V2EIR"]:
        res = fit_model_negbin(mname, y_nat, mask_nat, N0_nat, edges, bio_nat, seed=42, n_starts=4)
        nat_preds[f"{mname}_mu_obs"] = np.round(res["mu_obs"], 2)
        nat_preds[f"{mname}_true_inc"] = np.round(res["monthly_true_incidence"], 2)
        row_clean = {k: v for k, v in res.items() if k not in {"mu_obs", "monthly_true_incidence"}}
        row_clean["scope"] = "Indonesia (National)"
        row_clean["p1_used"] = round(p1_nat, 4)
        row_clean["p2_used"] = round(p2_nat, 4)
        nat_results.append(row_clean)
        print(f"[National] {mname}: AIC={res['aic']}, BIC={res['bic']}, R0={res['R0_intrinsic']}, Rc={res['Rc_control']}, rho={res['rho']}", flush=True)

    # 2. Provincial sensitivity fits for M1_SIR (DEC-011: Aceh, DI Yogyakarta, DKI Jakarta)
    prov_results = []
    prov_preds = {"date": nat["date"]}
    for prov in ["Aceh", "DI Yogyakarta", "DKI Jakarta"]:
        sub = df_pre[df_pre["province"] == prov].sort_values("date").reset_index(drop=True)
        y_p = sub["suspected_cases"].to_numpy(dtype=float)
        N0_p = float(df_pop[(df_pop["province"] == prov) & (df_pop["year"] == 2017)]["population"].iloc[0])
        adm_p = df_adm[(df_adm["province"] == prov) & (df_adm["year"].between(2017, 2019))]
        p1_p = float(np.clip(adm_p["mcv1_admin_pct"].mean() / 100.0, 0.0, 0.99))
        p2_p = float(np.clip(adm_p["mcv2_admin_pct"].mean() / 100.0, 0.0, p1_p))
        bio_p = FixedBioParams(p1=p1_p, p2=p2_p)

        res_p = fit_model_negbin("M1_SIR", y_p, mask_nat, N0_p, edges, bio_p, seed=42, n_starts=4)
        prov_preds[f"{prov}_obs"] = y_p
        prov_preds[f"{prov}_M1_mu"] = np.round(res_p["mu_obs"], 2)
        row_p = {k: v for k, v in res_p.items() if k not in {"mu_obs", "monthly_true_incidence"}}
        row_p["scope"] = prov
        row_p["p1_used"] = round(p1_p, 4)
        row_p["p2_used"] = round(p2_p, 4)
        prov_results.append(row_p)
        print(f"[Province] {prov} (M1_SIR): AIC={res_p['aic']}, R0={res_p['R0_intrinsic']}, Rc={res_p['Rc_control']}, rho={res_p['rho']}")

    all_params = pd.DataFrame(nat_results + prov_results)
    all_params.to_csv(RES_DIR / "calibrated_parameters.csv", index=False)
    nat_preds.to_csv(RES_DIR / "national_model_predictions.csv", index=False)
    pd.DataFrame(prov_preds).to_csv(RES_DIR / "provincial_m1_predictions.csv", index=False)

    # --- Figure 1: National M1 (and M2/M3) Fit ---
    fig, ax = plt.subplots(figsize=(11.5, 5.0))
    ax.plot(nat_preds["date"][mask_nat], nat_preds["observed_cases"][mask_nat], "ko", ms=5, label="Observasi Terpakai (Jan 2017–Mar 2020)")
    ax.plot(nat_preds["date"][~mask_nat], nat_preds["observed_cases"][~mask_nat], "rx", ms=8, mew=2, label="Des 2018 (Tersensor, n=16)")
    ax.plot(nat_preds["date"], nat_preds["M1_SIR_mu_obs"], color="#1f78b4", lw=2.3, label="M1: Seasonal SIR (Model Utama)")
    ax.plot(nat_preds["date"], nat_preds["M2_SEIR_mu_obs"], color="#33a02c", lw=1.6, ls="--", label="M2: Seasonal SEIR (Pembanding)")
    ax.plot(nat_preds["date"], nat_preds["M3_SV1V2EIR_mu_obs"], color="#e31a1c", lw=1.5, ls=":", label="M3: Seasonal SV1V2EIR (Pembanding)")
    ax.set_title("Kalibrasi Nasional Kasus Suspek Campak Bulanan Pra-COVID (Jan 2017 – Mar 2020)", fontweight="bold")
    ax.set_ylabel("Kasus Suspek Campak / Bulan")
    ax.set_xlabel("Bulan")
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=4))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.legend(loc="upper right", frameon=True)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    fig.savefig(RES_DIR / "fig_stage5_national_fit.png", dpi=300)
    plt.close(fig)

    # --- Figure 2: Provincial M1 Sensitivity Fits ---
    fig, axes = plt.subplots(1, 3, figsize=(14.5, 4.3), sharex=True)
    for ax, prov in zip(axes, ["Aceh", "DI Yogyakarta", "DKI Jakarta"]):
        ax.plot(nat_preds["date"][mask_nat], prov_preds[f"{prov}_obs"][mask_nat], "ko", ms=4, label="Observasi")
        ax.plot(nat_preds["date"][~mask_nat], prov_preds[f"{prov}_obs"][~mask_nat], "rx", ms=6, mew=1.8, label="Des 2018 (sensor)")
        ax.plot(nat_preds["date"], prov_preds[f"{prov}_M1_mu"], color="#1f78b4", lw=2.0, label="M1 (SIR)")
        r_info = [r for r in prov_results if r["scope"] == prov][0]
        ax.set_title(f"{prov}\nRc={r_info['Rc_control']:.2f}, R0={r_info['R0_intrinsic']:.2f}", fontweight="bold", fontsize=10.5)
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=12))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
        ax.grid(True, alpha=0.3)
    axes[0].set_ylabel("Kasus Suspek / Bulan")
    axes[0].legend(loc="upper right", fontsize=8)
    fig.suptitle("Uji Sensitivitas Sub-Nasional Model M1 (Seasonal SIR) pada 3 Provinsi Kontras", fontweight="bold", y=1.02)
    plt.tight_layout()
    fig.savefig(RES_DIR / "fig_stage5_provincial_m1_fits.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    with open(RES_DIR / "stage5_summary.json", "w", encoding="utf-8") as f:
        json.dump({"national": nat_results, "provincial": prov_results}, f, indent=2)
    print("[OK] Stage 5 results and figures saved to 05_COMPUTATIONAL/results/")


if __name__ == "__main__":
    main()
