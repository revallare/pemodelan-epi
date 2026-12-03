#!/usr/bin/env python3
"""
Stage 3 — Exploratory Data Analysis (EDA) for Measles Transmission in Indonesia.

Inputs (strictly from Stage 2 verified processed_data & audit outputs):
- 02_DATA_AUDIT/processed_data/measles_national_monthly_2017_2021.csv
- 02_DATA_AUDIT/processed_data/measles_annual_summary_province_2017_2021.csv
- 02_DATA_AUDIT/processed_data/measles_age_vaccination_province_2017_2021.csv
- 02_DATA_AUDIT/processed_data/measles_outbreak_lab_province_2017_2021.csv
- 02_DATA_AUDIT/processed_data/kemenkes_immunization_province_2017_2021.csv
- 02_DATA_AUDIT/processed_data/population_provincial_2017_2026.csv
- 02_DATA_AUDIT/processed_data/wuenic_indonesia_mcv_2014_2025.csv
- 00_SOURCE_DATA/360_Indonesia/F8E084C_3.B.1 - Access to affordable medicines and vaccines/360_F8E084C_Dataset_2025-07-15.csv (read-only)

Outputs:
- 03_EDA/figures/fig_01_national_monthly_time_series.png
- 03_EDA/figures/fig_02_age_vax_and_klb_lab_profile.png
- 03_EDA/figures/fig_03_immunization_coverage_and_gaps.png
- 03_EDA/figures/fig_04_provincial_context_heatmap_scatter.png
- 03_EDA/figures/fig_05_temporal_alignment_matrix.png
- 03_EDA/eda_summary.json
- 03_EDA/national_integrated_annual_2014_2026.csv
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
from scipy import stats
from statsmodels.tsa.stattools import acf

ROOT = Path(__file__).resolve().parent.parent.parent
PROC = ROOT / "02_DATA_AUDIT" / "processed_data"
EDA_DIR = ROOT / "03_EDA"
FIG_DIR = EDA_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

DTP3_FILE = (
    ROOT
    / "00_SOURCE_DATA"
    / "360_Indonesia"
    / "F8E084C_3.B.1 - Access to affordable medicines and vaccines"
    / "360_F8E084C_Dataset_2025-07-15.csv"
)

# Global aesthetic settings
sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams["figure.dpi"] = 300
plt.rcParams["savefig.dpi"] = 300
plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.edgecolor"] = "#333333"
plt.rcParams["axes.linewidth"] = 0.8


def load_data() -> dict[str, pd.DataFrame]:
    data = {
        "nat_mon": pd.read_csv(PROC / "measles_national_monthly_2017_2021.csv"),
        "ann_prov": pd.read_csv(PROC / "measles_annual_summary_province_2017_2021.csv"),
        "age_vax": pd.read_csv(PROC / "measles_age_vaccination_province_2017_2021.csv"),
        "klb_lab": pd.read_csv(PROC / "measles_outbreak_lab_province_2017_2021.csv"),
        "kem_imm": pd.read_csv(PROC / "kemenkes_immunization_province_2017_2021.csv"),
        "pop": pd.read_csv(PROC / "population_provincial_2017_2026.csv"),
        "wuenic": pd.read_csv(PROC / "wuenic_indonesia_mcv_2014_2025.csv"),
        "dtp3": pd.read_csv(DTP3_FILE),
    }
    return data


def build_integrated_national_annual(data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    years = pd.DataFrame({"year": list(range(2014, 2027))})
    pop_nat = data["pop"][data["pop"]["geo_level"] == "NATIONAL"][
        ["year", "population_thousand", "population_persons_derived", "population_growth_rate_pct"]
    ]
    ann_nat = data["ann_prov"][data["ann_prov"]["geo_level"] == "NATIONAL"][
        ["year", "suspected_cases_total", "ir_per_100k_pdf"]
    ]
    w_mcv1 = data["wuenic"][data["wuenic"]["antigen"] == "MCV1"][
        ["year", "wuenic_estimate_pct", "official_reported_pct", "administrative_reported_pct", "wuenic_goc_dots"]
    ].rename(
        columns={
            "wuenic_estimate_pct": "wuenic_mcv1_est_pct",
            "official_reported_pct": "wuenic_mcv1_off_pct",
            "administrative_reported_pct": "wuenic_mcv1_adm_pct",
            "wuenic_goc_dots": "wuenic_mcv1_goc",
        }
    )
    w_mcv2 = data["wuenic"][data["wuenic"]["antigen"] == "MCV2"][
        ["year", "wuenic_estimate_pct", "official_reported_pct", "administrative_reported_pct", "wuenic_goc_dots"]
    ].rename(
        columns={
            "wuenic_estimate_pct": "wuenic_mcv2_est_pct",
            "official_reported_pct": "wuenic_mcv2_off_pct",
            "administrative_reported_pct": "wuenic_mcv2_adm_pct",
            "wuenic_goc_dots": "wuenic_mcv2_goc",
        }
    )
    kem_nat = data["kem_imm"][data["kem_imm"]["geo_level"] == "NATIONAL"][
        ["year", "mcv1_coverage_pct", "mcv2_coverage_pct", "bias_mcv_coverage_pct", "dropout_dpt1_mcv1_pct"]
    ].rename(
        columns={
            "mcv1_coverage_pct": "kemkes_mcv1_adm_pct",
            "mcv2_coverage_pct": "kemkes_mcv2_adm_pct",
            "bias_mcv_coverage_pct": "kemkes_bias1_pct",
            "dropout_dpt1_mcv1_pct": "kemkes_do_dpt1_mcv1_pct",
        }
    )
    dtp3 = data["dtp3"][["DIM_TIME", "RATE_PER_100_N"]].rename(
        columns={"DIM_TIME": "year", "RATE_PER_100_N": "sdg360_dtp3_pct"}
    )
    klb_nat = data["klb_lab"][data["klb_lab"]["geo_level"] == "NATIONAL"][
        [
            "year",
            "klb_total_events",
            "klb_total_cases",
            "lab_total_serum_samples",
            "lab_measles_cases",
            "lab_rubella_cases",
            "lab_mixed_cases",
            "lab_negative_cases",
            "lab_pending_cases",
        ]
    ]

    df = (
        years.merge(pop_nat, on="year", how="left")
        .merge(ann_nat, on="year", how="left")
        .merge(w_mcv1, on="year", how="left")
        .merge(w_mcv2, on="year", how="left")
        .merge(kem_nat, on="year", how="left")
        .merge(dtp3, on="year", how="left")
        .merge(klb_nat, on="year", how="left")
    )

    df["ir_bps_per_100k"] = df["suspected_cases_total"] / df["population_persons_derived"] * 100000.0
    df["wuenic_mcv1_mcv2_gap_pp"] = df["wuenic_mcv1_est_pct"] - df["wuenic_mcv2_est_pct"]
    df["wuenic_mcv1_target95_gap_pp"] = 95.0 - df["wuenic_mcv1_est_pct"]
    df["wuenic_mcv2_target95_gap_pp"] = 95.0 - df["wuenic_mcv2_est_pct"]

    # Descriptive cohort effective protection index using Stage 1B literature VEs:
    # VE1 (9-11m) = 0.84 (UZ 2011 / WHO 2017), VE2 (2-dose) = 0.941 (UZ 2011)
    # Assumes c2 <= c1 (if c2 > c1, effective 2-dose capped at min(c1, c2) for simple cohort index)
    c1 = df["wuenic_mcv1_est_pct"] / 100.0
    c2 = df["wuenic_mcv2_est_pct"] / 100.0
    c2_eff = np.minimum(c1, c2)
    df["cohort_effective_protection_pct"] = (0.84 * (c1 - c2_eff) + 0.941 * c2_eff) * 100.0
    df["cohort_residual_susceptible_pct"] = 100.0 - df["cohort_effective_protection_pct"]

    df.to_csv(EDA_DIR / "national_integrated_annual_2014_2026.csv", index=False)
    return df


def analyze_and_plot(data: dict[str, pd.DataFrame], nat_annual: pd.DataFrame) -> dict:
    summary: dict = {}

    # ------------------------------------------------------------------
    # 1. Temporal Analysis of 60 National Monthly Observations
    # ------------------------------------------------------------------
    nm = data["nat_mon"].copy()
    nm["date"] = pd.to_datetime(nm["year_month"] + "-01")
    pop_nat = data["pop"][data["pop"]["geo_level"] == "NATIONAL"][["year", "population_persons_derived"]]
    nm = nm.merge(pop_nat, on="year", how="left")
    nm["ir_monthly_per_100k"] = nm["suspected_measles_cases"] / nm["population_persons_derived"] * 100000.0
    nm["ir_monthly_per_1M"] = nm["suspected_measles_cases"] / nm["population_persons_derived"] * 1000000.0

    # Define epidemiological / surveillance regimes observed in data
    def classify_regime(dt: pd.Timestamp) -> str:
        if dt <= pd.Timestamp("2017-09-01"):
            return "Pre-Java SIA (Jan–Sep 2017)"
        elif dt <= pd.Timestamp("2020-03-01"):
            return "Post-Java/Pre-COVID (Oct 2017–Mar 2020)"
        elif dt <= pd.Timestamp("2021-09-01"):
            return "COVID-19 Disruption (Apr 2020–Sep 2021)"
        else:
            return "Late-2021 Resurgence Signal (Oct–Dec 2021)"

    nm["regime"] = nm["date"].apply(classify_regime)

    regime_stats = {}
    for reg, grp in nm.groupby("regime", sort=False):
        s = grp["suspected_measles_cases"]
        regime_stats[reg] = {
            "n_months": int(len(s)),
            "total_cases": int(s.sum()),
            "mean": round(float(s.mean()), 2),
            "sd": round(float(s.std(ddof=1)), 2) if len(s) > 1 else 0.0,
            "median": round(float(s.median()), 2),
            "iqr": round(float(s.quantile(0.75) - s.quantile(0.25)), 2),
            "min": int(s.min()),
            "max": int(s.max()),
            "mean_ir_per_100k": round(float(grp["ir_monthly_per_100k"].mean()), 4),
        }

    pre_covid = nm[nm["date"] <= pd.Timestamp("2020-03-01")]["suspected_measles_cases"]
    covid_dis = nm[(nm["date"] >= pd.Timestamp("2020-04-01")) & (nm["date"] <= pd.Timestamp("2021-09-01"))][
        "suspected_measles_cases"
    ]
    mw_u, mw_p = stats.mannwhitneyu(pre_covid, covid_dis, alternative="two-sided")

    # Pre-COVID monthly seasonality (2017-2019 full 36 months)
    pre_3yr = nm[nm["year"].isin([2017, 2018, 2019])].copy()
    annual_means = pre_3yr.groupby("year")["suspected_measles_cases"].transform("mean")
    pre_3yr["seasonal_ratio"] = pre_3yr["suspected_measles_cases"] / annual_means
    seasonal_idx = pre_3yr.groupby("month")["seasonal_ratio"].agg(["mean", "min", "max"]).round(3)
    kw_stat, kw_p = stats.kruskal(*[g["seasonal_ratio"].values for _, g in pre_3yr.groupby("month")])

    # Autocorrelation on 60 months & 39 pre-COVID months
    acf_60 = [round(float(x), 3) for x in acf(nm["suspected_measles_cases"], nlags=12, fft=False)]
    acf_pre = [round(float(x), 3) for x in acf(pre_covid, nlags=12, fft=False)]

    # Late 2021 Q3->Q4 growth rate (Jul-Dec 2021, 6 points)
    q4_21 = nm[nm["date"] >= pd.Timestamp("2021-07-01")].copy()
    q4_21["t_month"] = np.arange(len(q4_21))
    slope_m, intercept_m, r_val, p_val_lr, std_err_lr = stats.linregress(
        q4_21["t_month"], np.log(q4_21["suspected_measles_cases"])
    )

    summary["temporal_60m"] = {
        "total_cases_2017_2021": int(nm["suspected_measles_cases"].sum()),
        "overall_mean": round(float(nm["suspected_measles_cases"].mean()), 2),
        "overall_median": round(float(nm["suspected_measles_cases"].median()), 2),
        "overall_iqr": round(
            float(nm["suspected_measles_cases"].quantile(0.75) - nm["suspected_measles_cases"].quantile(0.25)), 2
        ),
        "overall_min": {"date": str(nm.loc[nm["suspected_measles_cases"].idxmin(), "year_month"]), "cases": int(nm["suspected_measles_cases"].min())},
        "overall_max": {"date": str(nm.loc[nm["suspected_measles_cases"].idxmax(), "year_month"]), "cases": int(nm["suspected_measles_cases"].max())},
        "regime_stats": regime_stats,
        "mann_whitney_precovid_vs_covid_disruption": {
            "n_precovid": int(len(pre_covid)),
            "median_precovid": float(pre_covid.median()),
            "n_covid_disruption": int(len(covid_dis)),
            "median_covid_disruption": float(covid_dis.median()),
            "U_stat": float(mw_u),
            "p_value": float(mw_p),
        },
        "seasonality_2017_2019_ratio_to_annual_mean": seasonal_idx.to_dict(orient="index"),
        "kruskal_wallis_seasonality_2017_2019": {"H_stat": round(float(kw_stat), 3), "p_value": round(float(kw_p), 4)},
        "acf_60_months_lags_0_to_12": acf_60,
        "acf_39_precovid_lags_0_to_12": acf_pre,
        "late_2021_log_linear_growth_jul_to_dec": {
            "monthly_exp_growth_rate_per_month": round(float(slope_m), 4),
            "doubling_time_months": round(float(np.log(2) / slope_m), 2),
            "r_squared": round(float(r_val**2), 4),
        },
    }

    # --- FIGURE 1: 60-Month National Time Series + Seasonal Heatmap ---
    fig, axes = plt.subplots(
        2, 1, figsize=(12.5, 9.0), gridspec_kw={"height_ratios": [1.65, 1.0]}, constrained_layout=True
    )
    ax1 = axes[0]
    ax1.axvspan(pd.Timestamp("2017-08-01"), pd.Timestamp("2017-10-01"), color="#fde68a", alpha=0.55, label="Kampanye MR Jawa (Ags–Sep 2017)")
    ax1.axvspan(pd.Timestamp("2018-08-01"), pd.Timestamp("2018-10-01"), color="#fed7aa", alpha=0.55, label="Kampanye MR Luar Jawa (Ags–Sep 2018)")
    ax1.axvspan(pd.Timestamp("2020-04-01"), pd.Timestamp("2021-09-30"), color="#cbd5e1", alpha=0.45, label="Disrupsi Surveilans COVID-19 (Apr 2020–Sep 2021)")
    ax1.axvspan(pd.Timestamp("2021-10-01"), pd.Timestamp("2021-12-31"), color="#fecaca", alpha=0.50, label="Sinyal Lonjakan Q4 2021 (Okt–Des 2021)")

    ax1.plot(nm["date"], nm["suspected_measles_cases"], color="#1d4ed8", marker="o", markersize=4.5, linewidth=2.0, label="Kasus Suspek Campak / Bulan")
    ax1.axvline(pd.Timestamp("2020-03-15"), color="#475569", linestyle="--", linewidth=1.2)
    ax1.text(pd.Timestamp("2020-04-05"), 2150, "Onset Pandemi\nCOVID-19 (Mar 2020)", fontsize=8.5, color="#334155", fontweight="bold",
             bbox=dict(boxstyle="round,pad=0.25", facecolor="white", alpha=0.85, edgecolor="#cbd5e1"))

    ax1_r = ax1.twinx()
    ax1_r.plot(nm["date"], nm["ir_monthly_per_100k"], color="#dc2626", linestyle=":", linewidth=1.4, alpha=0.9, label="IR Bulanan (per 100.000 pddk)")
    ax1_r.set_ylabel("Insidensi Bulanan (per 100.000 penduduk)", color="#991b1b", fontsize=10)
    ax1_r.tick_params(axis="y", labelcolor="#991b1b")
    ax1.set_ylim(0, 2750)
    ax1_r.set_ylim(0, 2750 / 261890900 * 100000)

    # Clean non-overlapping annotations
    ax1.annotate("Puncak Jan 2017\n(2.505 kasus)", xy=(pd.Timestamp("2017-01-01"), 2505), xytext=(pd.Timestamp("2017-03-10"), 2460),
                 arrowprops=dict(arrowstyle="->", color="#1e3a8a", lw=1), fontsize=8.5, fontweight="bold", color="#1e3a8a")
    ax1.annotate("Des 2018\n(16 kasus)", xy=(pd.Timestamp("2018-12-01"), 16), xytext=(pd.Timestamp("2019-01-20"), 190),
                 arrowprops=dict(arrowstyle="->", color="#1e3a8a", lw=1), fontsize=8.5, color="#1e3a8a",
                 bbox=dict(boxstyle="round,pad=0.2", facecolor="white", alpha=0.85, edgecolor="none"))
    ax1.annotate("Des 2021\n(695 kasus)", xy=(pd.Timestamp("2021-12-01"), 695), xytext=(pd.Timestamp("2021-05-15"), 1180),
                 arrowprops=dict(arrowstyle="->", color="#991b1b", lw=1), fontsize=8.5, fontweight="bold", color="#991b1b",
                 bbox=dict(boxstyle="round,pad=0.2", facecolor="white", alpha=0.85, edgecolor="none"))

    ax1.set_title("A. Deret Waktu Bulanan Kasus Suspek Campak & Laju Insidensi Terstandar Populasi (Indonesia, 2017–2021)", fontsize=11.5, fontweight="bold", pad=36)
    ax1.set_ylabel("Jumlah Kasus Suspek Campak Terlapor", fontsize=10, color="#1e3a8a")
    ax1.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7]))
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b\n%Y"))
    ax1.grid(True, linestyle="--", alpha=0.45)
    ax1_r.grid(False)

    handles1, labels1 = ax1.get_legend_handles_labels()
    handles2, labels2 = ax1_r.get_legend_handles_labels()
    ax1.legend(handles1 + handles2, labels1 + labels2, loc="lower center", bbox_to_anchor=(0.5, 1.01), fontsize=8, frameon=True, ncol=3)

    # Panel B: Heatmap Year x Month
    ax2 = axes[1]
    piv = nm.pivot(index="year", columns="month", values="suspected_measles_cases")
    month_labels = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Ags", "Sep", "Okt", "Nov", "Des"]
    sns.heatmap(
        piv,
        ax=ax2,
        annot=True,
        fmt="d",
        cmap="YlOrRd",
        linewidths=0.6,
        cbar_kws={"label": "Kasus Suspek"},
        xticklabels=month_labels,
    )
    ax2.set_title("B. Matriks Bulanan Kasus Suspek Campak Nasional Tahun × Bulan (2017–2021)", fontsize=11.5, fontweight="bold", pad=8)
    ax2.set_xlabel("Bulan Pelaporan")
    ax2.set_ylabel("Tahun")
    plt.yticks(rotation=0)
    fig.savefig(FIG_DIR / "fig_01_national_monthly_time_series.png", bbox_inches="tight")
    plt.close(fig)

    # ------------------------------------------------------------------
    # 2. Age Distribution, Vaccination Status & KLB Lab Confirmation
    # ------------------------------------------------------------------
    age_nat = data["age_vax"][data["age_vax"]["geo_level"] == "NATIONAL"].sort_values("year").copy()
    age_cols = [
        ("age_lt1_total", "<1 Tahun"),
        ("age_1_4_total", "1–4 Tahun"),
        ("age_5_9_total", "5–9 Tahun"),
        ("age_10_14_total", "10–14 Tahun"),
        ("age_gt14_total", ">14 Tahun"),
        ("age_unknown_total", "Tidak Diketahui"),
    ]
    age_pct_df = pd.DataFrame({"year": age_nat["year"].values})
    for col, lbl in age_cols:
        age_pct_df[lbl] = (age_nat[col].fillna(0).values / age_nat["total_cases"].values) * 100.0
    age_pct_df["pct_vaccinated"] = age_nat["pct_vaccinated_pdf"].values

    klb_nat = data["klb_lab"][data["klb_lab"]["geo_level"] == "NATIONAL"].sort_values("year").copy()
    klb_summary = []
    for _, r in klb_nat.iterrows():
        tot_classified = (
            r["lab_measles_cases"]
            + r["lab_rubella_cases"]
            + r["lab_mixed_cases"]
            + r["lab_negative_cases"]
            + r["lab_pending_cases"]
            + r["lab_no_specimen_cases"]
        )
        known_tested = r["lab_measles_cases"] + r["lab_rubella_cases"] + r["lab_mixed_cases"] + r["lab_negative_cases"]
        klb_summary.append(
            {
                "year": int(r["year"]),
                "klb_events": int(r["klb_total_events"]),
                "klb_cases_reported": int(r["klb_total_cases"]),
                "serum_samples": int(r["lab_total_serum_samples"]),
                "measles_pos": int(r["lab_measles_cases"]),
                "rubella_pos": int(r["lab_rubella_cases"]),
                "mixed_pos": int(r["lab_mixed_cases"]),
                "negative": int(r["lab_negative_cases"]),
                "pending_or_nospec": int(r["lab_pending_cases"] + r["lab_no_specimen_cases"]),
                "measles_plus_mixed_pct_of_classified": round(
                    float((r["lab_measles_cases"] + r["lab_mixed_cases"]) / tot_classified * 100.0), 1
                )
                if tot_classified > 0
                else np.nan,
                "measles_plus_mixed_pct_of_completed_lab": round(
                    float((r["lab_measles_cases"] + r["lab_mixed_cases"]) / known_tested * 100.0), 1
                )
                if known_tested > 0
                else np.nan,
                "rubella_pct_of_completed_lab": round(float(r["lab_rubella_cases"] / known_tested * 100.0), 1)
                if known_tested > 0
                else np.nan,
            }
        )

    summary["age_vax_and_lab"] = {
        "age_distribution_pct": age_pct_df.round(2).to_dict(orient="records"),
        "klb_lab_positivity_summary": klb_summary,
    }

    # --- FIGURE 2: Age Distribution + Vaccinated Status (Top-Left) + KLB Lab Confirmation (Right) ---
    fig = plt.figure(figsize=(13.5, 6.2), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, height_ratios=[0.42, 1.0], width_ratios=[1.0, 1.05])
    ax_vax = fig.add_subplot(gs[0, 0])
    ax1 = fig.add_subplot(gs[1, 0])
    ax2 = fig.add_subplot(gs[:, 1])

    yrs_str = age_pct_df["year"].astype(str)
    # Top-left: % Suspek Divaksinasi >=1 dosis (clean separate strip, zero overlap)
    ax_vax.plot(yrs_str, age_pct_df["pct_vaccinated"], color="#0f172a", marker="D", markersize=6.5, linewidth=2.2, linestyle="-")
    ax_vax.fill_between(yrs_str, 0, age_pct_df["pct_vaccinated"], color="#93c5fd", alpha=0.35)
    for i, pv in enumerate(age_pct_df["pct_vaccinated"]):
        ax_vax.text(i, pv + 4.5, f"{pv:.1f}%", ha="center", fontsize=8.5, fontweight="bold", color="#0f172a")
    ax_vax.set_ylim(0, 66)
    ax_vax.set_ylabel("% Vaksinasi\n(≥1 dosis)", fontsize=9)
    ax_vax.set_title("A1. Proporsi Suspek Campak dengan Riwayat Imunisasi ≥1 Dosis", fontsize=10.5, fontweight="bold")
    ax_vax.set_xticklabels([])

    # Bottom-left: Stacked age bars
    bottom = np.zeros(len(age_pct_df))
    palette_age = ["#0ea5e9", "#2563eb", "#7c3aed", "#f59e0b", "#ef4444", "#94a3b8"]
    for (_, lbl), col_hex in zip(age_cols, palette_age):
        vals = age_pct_df[lbl].values
        ax1.bar(yrs_str, vals, bottom=bottom, label=lbl, color=col_hex, edgecolor="white", linewidth=0.5)
        for i, v in enumerate(vals):
            if v >= 8.0:
                ax1.text(i, bottom[i] + v / 2, f"{v:.1f}%", ha="center", va="center", color="white", fontsize=8, fontweight="bold")
        bottom += vals
    ax1.set_ylim(0, 105)
    ax1.set_ylabel("Proporsi Kasus per Umur (%)")
    ax1.set_xlabel("Tahun")
    ax1.set_title("A2. Distribusi Proporsi Suspek Campak Menurut Kelompok Umur", fontsize=10.5, fontweight="bold")
    ax1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=3, fontsize=8)

    # Panel B: KLB Lab Composition (% of classified KLB cases)
    klb_df = pd.DataFrame(klb_summary)
    klb_cats = [
        ("measles_pos", "Positif Campak", "#dc2626"),
        ("mixed_pos", "Gabungan (Campak+Rubela)", "#f97316"),
        ("rubella_pos", "Positif Rubela", "#7c3aed"),
        ("negative", "Negatif Lab", "#0284c7"),
        ("pending_or_nospec", "Pending / Tanpa Spesimen", "#94a3b8"),
    ]
    tot_c = klb_df[["measles_pos", "mixed_pos", "rubella_pos", "negative", "pending_or_nospec"]].sum(axis=1).values
    bottom2 = np.zeros(len(klb_df))
    yrs_k = klb_df["year"].astype(str)
    for col_k, lbl_k, hex_k in klb_cats:
        pct_v = klb_df[col_k].values / tot_c * 100.0
        ax2.bar(yrs_k, pct_v, bottom=bottom2, label=lbl_k, color=hex_k, edgecolor="white", linewidth=0.5)
        for i, v in enumerate(pct_v):
            if v >= 8.0:
                ax2.text(i, bottom2[i] + v / 2, f"{v:.1f}%\n({int(klb_df[col_k].iloc[i])})", ha="center", va="center", color="white", fontsize=7.8, fontweight="bold")
        bottom2 += pct_v
    for i, tc in enumerate(tot_c):
        ax2.text(i, 101.8, f"n={int(tc)}", ha="center", fontsize=8.5, fontweight="bold", color="#334155")
    ax2.set_ylim(0, 108)
    ax2.set_ylabel("Komposisi Hasil Uji Lab Kasus KLB (%)")
    ax2.set_xlabel("Tahun")
    ax2.set_title("B. Konfirmasi Laboratorium Kasus KLB Suspek Campak", fontsize=11, fontweight="bold")
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.11), ncol=2, fontsize=8)
    fig.savefig(FIG_DIR / "fig_02_age_vax_and_klb_lab_profile.png", bbox_inches="tight")
    plt.close(fig)

    # ------------------------------------------------------------------
    # 3. Immunization Coverage, Dropout & Cohort Immunity Gap (2014–2025)
    # ------------------------------------------------------------------
    cov_sub = nat_annual[nat_annual["year"].between(2014, 2025)].copy()
    # Spearman correlation WUENIC MCV1 vs DTP3 (2014–2024)
    c_dtp = cov_sub.dropna(subset=["wuenic_mcv1_est_pct", "sdg360_dtp3_pct"])
    rho_mcv1_dtp3, p_mcv1_dtp3 = stats.spearmanr(c_dtp["wuenic_mcv1_est_pct"], c_dtp["sdg360_dtp3_pct"])

    # Compute Kemenkes vs WUENIC discrepancy 2017–2021
    c_kem = cov_sub[cov_sub["year"].between(2017, 2021)].copy()
    c_kem["mcv1_adm_minus_wuenic"] = c_kem["kemkes_mcv1_adm_pct"] - c_kem["wuenic_mcv1_est_pct"]
    c_kem["mcv2_adm_minus_wuenic"] = c_kem["kemkes_mcv2_adm_pct"] - c_kem["wuenic_mcv2_est_pct"]

    summary["immunization_national"] = {
        "wuenic_2014_2025_summary": cov_sub[
            [
                "year",
                "wuenic_mcv1_est_pct",
                "wuenic_mcv2_est_pct",
                "wuenic_mcv1_mcv2_gap_pp",
                "wuenic_mcv1_target95_gap_pp",
                "wuenic_mcv2_target95_gap_pp",
                "cohort_effective_protection_pct",
                "cohort_residual_susceptible_pct",
                "sdg360_dtp3_pct",
            ]
        ]
        .round(2)
        .to_dict(orient="records"),
        "kemenkes_vs_wuenic_gap_2017_2021": c_kem[
            ["year", "kemkes_mcv1_adm_pct", "wuenic_mcv1_est_pct", "mcv1_adm_minus_wuenic", "kemkes_mcv2_adm_pct", "wuenic_mcv2_est_pct", "mcv2_adm_minus_wuenic"]
        ]
        .round(2)
        .to_dict(orient="records"),
        "spearman_wuenic_mcv1_vs_dtp3_2014_2024": {"rho": round(float(rho_mcv1_dtp3), 4), "p_value": round(float(p_mcv1_dtp3), 5)},
    }

    # --- FIGURE 3: Immunization Coverage & Cohort Immunity Gap ---
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12.5, 9.0), gridspec_kw={"height_ratios": [1.35, 1.0]}, constrained_layout=True)
    yrs_cov = cov_sub["year"]
    ax1.axvspan(2016.6, 2021.4, color="#eff6ff", alpha=0.85, label="Jendela Ketersediaan Data Kasus (2017–2021)")
    ax1.axhline(95.0, color="#15803d", linestyle="--", linewidth=1.6, label="Target Eliminasi WHO (95%)")
    ax1.plot(yrs_cov, cov_sub["wuenic_mcv1_est_pct"], marker="o", lw=2.4, color="#1d4ed8", label="MCV1 — WUENIC Estimate (Utama)")
    ax1.plot(yrs_cov, cov_sub["wuenic_mcv2_est_pct"], marker="s", lw=2.4, color="#7c3aed", label="MCV2 — WUENIC Estimate (Utama)")
    ax1.plot(yrs_cov, cov_sub["kemkes_mcv1_adm_pct"], marker="^", lw=1.4, ls=":", color="#60a5fa", label="MCV1 — Administratif Kemenkes (2017–2021)")
    ax1.plot(yrs_cov, cov_sub["kemkes_mcv2_adm_pct"], marker="v", lw=1.4, ls=":", color="#c084fc", label="MCV2 — Administratif Kemenkes (2017–2021)")
    ax1.plot(yrs_cov, cov_sub["sdg360_dtp3_pct"], marker="x", lw=1.3, ls="-.", color="#64748b", label="DTP3 — Pembanding Non-Campak (2014–2024)")

    for _, r in cov_sub.iterrows():
        y1_off = 2.4 if r["year"] != 2024 else 3.0
        y2_off = -4.6 if r["year"] != 2024 else 2.2
        ax1.text(r["year"], r["wuenic_mcv1_est_pct"] + y1_off, f"{int(r['wuenic_mcv1_est_pct'])}%", ha="center", fontsize=8, color="#1e3a8a", fontweight="bold")
        ax1.text(r["year"] + (0.22 if r["year"] == 2024 else 0), r["wuenic_mcv2_est_pct"] + y2_off, f"{int(r['wuenic_mcv2_est_pct'])}%", ha="center", fontsize=8, color="#5b21b6", fontweight="bold")

    ax1.annotate("Perubahan jadwal\npelaporan MCV2 (<3 thn)", xy=(2014, 28), xytext=(2014.4, 46),
                 arrowprops=dict(arrowstyle="->", color="#5b21b6", lw=1), fontsize=8, color="#5b21b6",
                 bbox=dict(boxstyle="round,pad=0.2", facecolor="white", alpha=0.85, edgecolor="none"))
    ax1.annotate("Disrupsi COVID-19\n(MCV1 72%, MCV2 53%)", xy=(2021, 53), xytext=(2019.0, 34),
                 arrowprops=dict(arrowstyle="->", color="#991b1b", lw=1), fontsize=8.5, fontweight="bold", color="#991b1b",
                 bbox=dict(boxstyle="round,pad=0.2", facecolor="white", alpha=0.85, edgecolor="none"))

    ax1.set_ylim(20, 108)
    ax1.set_xticks(yrs_cov)
    ax1.set_ylabel("Cakupan Imunisasi (%)")
    ax1.set_title("A. Cakupan Imunisasi Campak (MCV1 & MCV2 WUENIC vs Kemenkes & DTP3, 2014–2025)", fontsize=11.5, fontweight="bold", pad=46)
    ax1.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=3, fontsize=8, frameon=True)

    # Panel B: Dropout gap & Cohort Effective Protection vs Residual Susceptibility
    width = 0.36
    x = np.arange(len(cov_sub))
    ax2.bar(x - width / 2, cov_sub["wuenic_mcv1_mcv2_gap_pp"], width=width, color="#f59e0b", label="Dropout Gap MCV1 − MCV2 (poin %)")
    ax2.bar(x + width / 2, cov_sub["cohort_residual_susceptible_pct"], width=width, color="#ef4444", alpha=0.85, label="Estimasi Kohor Rentan Residual (dengan VE1=84%, VE2=94,1%)")
    ax2.axhline(6.0, color="#15803d", linestyle="--", lw=1.3, label="Batas Rentan Kritis ~5–6% (R0=16–18 homogen)")
    for i, (g_val, r_val) in enumerate(zip(cov_sub["wuenic_mcv1_mcv2_gap_pp"], cov_sub["cohort_residual_susceptible_pct"])):
        ax2.text(i - width / 2, g_val + 1.2, f"{g_val:.0f}", ha="center", fontsize=7.5, color="#92400e")
        ax2.text(i + width / 2, r_val + 1.2, f"{r_val:.1f}", ha="center", fontsize=7.5, color="#991b1b")
    ax2.set_xticks(x)
    ax2.set_xticklabels(yrs_cov.astype(int))
    ax2.set_ylim(0, 72)
    ax2.set_ylabel("Persentase / Poin Persentase (%)")
    ax2.set_xlabel("Tahun")
    ax2.set_title("B. Kesenjangan Dosis MCV1→MCV2 dan Sisa Kerentanan Kohor Kelahiran (Indeks Deskriptif)", fontsize=11.5, fontweight="bold")
    ax2.legend(loc="upper right", fontsize=8.5, frameon=True)
    fig.savefig(FIG_DIR / "fig_03_immunization_coverage_and_gaps.png", bbox_inches="tight")
    plt.close(fig)

    # ------------------------------------------------------------------
    # 4. Provincial Supporting Context (DEC-005 & DEC-008)
    # ------------------------------------------------------------------
    prov_ann = data["ann_prov"][data["ann_prov"]["geo_level"] == "PROVINCE"].copy()
    prov_pop = data["pop"][(data["pop"]["geo_level"] == "PROVINCE") & (data["pop"]["year"].between(2017, 2021))][
        ["year", "province_standard", "population_persons_derived"]
    ]
    prov_imm = data["kem_imm"][data["kem_imm"]["geo_level"] == "PROVINCE"][
        ["year", "province_standard", "mcv1_coverage_pct", "mcv2_coverage_pct"]
    ]
    prov_df = prov_ann.merge(prov_pop, on=["year", "province_standard"]).merge(prov_imm, on=["year", "province_standard"])
    prov_df["ir_bps_100k"] = prov_df["suspected_cases_total"] / prov_df["population_persons_derived"] * 100000.0

    # Spearman correlations across 34 provinces per year (IR vs MCV1/MCV2) - critically test for surveillance bias
    prov_corrs = {}
    for yr, g in prov_df.groupby("year"):
        r1, p1 = stats.spearmanr(g["mcv1_coverage_pct"], g["ir_bps_100k"])
        r2, p2 = stats.spearmanr(g["mcv2_coverage_pct"], g["ir_bps_100k"])
        prov_corrs[int(yr)] = {
            "spearman_mcv1_vs_ir": {"rho": round(float(r1), 3), "p_value": round(float(p1), 4)},
            "spearman_mcv2_vs_ir": {"rho": round(float(r2), 3), "p_value": round(float(p2), 4)},
            "provinces_with_zero_cases": g[g["suspected_cases_total"] == 0]["province_standard"].tolist(),
        }

    # Mean IR 2017-2021 per province to sort heatmap
    ir_piv = prov_df.pivot(index="province_standard", columns="year", values="ir_bps_100k")
    ir_piv["mean_ir"] = ir_piv.mean(axis=1)
    ir_piv_sorted = ir_piv.sort_values("mean_ir", ascending=False).drop(columns=["mean_ir"])

    summary["provincial_context"] = {
        "yearly_spearman_coverage_vs_ir": prov_corrs,
        "top_10_provinces_by_5yr_mean_ir": ir_piv["mean_ir"].sort_values(ascending=False).head(10).round(2).to_dict(),
    }

    # --- FIGURE 4: Provincial Context (Heatmap IR & Scatter MCV1/MCV2) ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 9.2), gridspec_kw={"width_ratios": [1.15, 1.0]}, constrained_layout=True)
    sns.heatmap(
        ir_piv_sorted,
        ax=ax1,
        annot=True,
        fmt=".1f",
        cmap="mako_r",
        linewidths=0.4,
        cbar_kws={"label": "IR Suspek Campak (per 100.000 pddk BPS)"},
    )
    ax1.set_title("A. Peta Panas IR Suspek Campak Provinsi (2017–2021)\n(Urut Rata-rata 5 Thn; Patahan Basis Populasi BPS di 2020)", fontsize=10.5, fontweight="bold")
    ax1.set_xlabel("Tahun")
    ax1.set_ylabel("")

    # Panel B: Provincial MCV1 vs MCV2 (2019 vs 2021) highlighting >100% outliers & low-coverage provinces
    p19 = prov_df[prov_df["year"] == 2019]
    p21 = prov_df[prov_df["year"] == 2021]
    ax2.scatter(p19["mcv1_coverage_pct"], p19["mcv2_coverage_pct"], color="#2563eb", alpha=0.75, s=55, label="2019 (Pra-Pandemi)")
    ax2.scatter(p21["mcv1_coverage_pct"], p21["mcv2_coverage_pct"], color="#dc2626", alpha=0.75, s=55, marker="s", label="2021 (Pandemi COVID-19)")
    ax2.axvline(95.0, color="#15803d", ls="--", lw=1.2, label="Target WHO 95%")
    ax2.axhline(95.0, color="#15803d", ls="--", lw=1.2)
    ax2.axvline(100.0, color="#94a3b8", ls=":", lw=1.1, label="Batas Logis 100% (Outlier Denominator)")
    ax2.axhline(100.0, color="#94a3b8", ls=":", lw=1.1)

    # Label notable extreme provinces in 2021 & 2019 without collision
    label_offsets_21 = {
        "Aceh": (5, 4),
        "Papua": (-18, 7),
        "Jawa Tengah": (5, -4),
        "DKI Jakarta": (5, 4),
        "Sulawesi Selatan": (-12, -12),
    }
    for _, r in p21.iterrows():
        if r["province_standard"] in label_offsets_21:
            dx, dy = label_offsets_21[r["province_standard"]]
            ax2.annotate(f"{r['province_standard']} '21", (r["mcv1_coverage_pct"], r["mcv2_coverage_pct"]),
                         xytext=(dx, dy), textcoords="offset points", fontsize=7.5, color="#991b1b")
    for _, r in p19.iterrows():
        if r["province_standard"] == "Aceh":
            ax2.annotate("Aceh '19", (r["mcv1_coverage_pct"], r["mcv2_coverage_pct"]), xytext=(5, -6), textcoords="offset points", fontsize=7.5, color="#1e3a8a")
        elif r["province_standard"] == "Papua":
            ax2.annotate("Papua '19", (r["mcv1_coverage_pct"], r["mcv2_coverage_pct"]), xytext=(-46, 5), textcoords="offset points", fontsize=7.5, color="#1e3a8a")

    ax2.set_xlim(35, 112)
    ax2.set_ylim(5, 110)
    ax2.set_xlabel("Cakupan Administratif MCV1 Bayi (%)")
    ax2.set_ylabel("Cakupan Administratif MCV2 Baduta (%)")
    ax2.set_title("B. Disparitas Subnasional Cakupan MCV1 vs MCV2 (2019 vs 2021)\n& Outlier Administratif >100%", fontsize=10.5, fontweight="bold")
    ax2.legend(loc="lower right", fontsize=8.5, frameon=True)
    fig.savefig(FIG_DIR / "fig_04_provincial_context_heatmap_scatter.png", bbox_inches="tight")
    plt.close(fig)

    # ------------------------------------------------------------------
    # 5. Temporal Alignment & Readiness Matrix Diagram (2014–2026)
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(12.5, 5.8), constrained_layout=True)
    streams = [
        ("Kasus Suspek Bulanan Nasional (60 titik)", 2017, 2021, "#1d4ed8", "Bulanan (Jan 2017–Des 2021)"),
        ("Konfirmasi Lab KLB (Campak vs Rubela)", 2017, 2021, "#dc2626", "Tahunan agregat KLB"),
        ("Distribusi Umur & Vaksinasi Suspek", 2017, 2021, "#ea580c", "Tahunan (kolom 'Tidak Diketahui' mulai 2018)"),
        ("Imunisasi Rutin Kemenkes (MCV1, MCV2, BIAS)", 2017, 2021, "#0284c7", "Tahunan administratif (bias denominator)"),
        ("Kampanye MR Massal (SIA Jawa & Luar Jawa)", 2017, 2018, "#d97706", "Pulsa intervensi (tidak masuk rutin WUENIC)"),
        ("Imunisasi WUENIC Estimate (MCV1, MCV2, RCV1)", 2014, 2025, "#7c3aed", "Tahunan terkalibrasi survei (Utama)"),
        ("Data360 MCV2 & DTP3 Pembanding (SDG 3.B.1)", 2014, 2024, "#64748b", "Tahunan nasional"),
        ("Demografi BPS Indonesia (Nasional 2017–2026)", 2017, 2026, "#059669", "Tahunan (patahan basis SP2020 di 2020)"),
    ]
    y_pos = np.arange(len(streams))[::-1]
    ax.axvspan(2016.6, 2021.4, color="#dbeafe", alpha=0.55, label="Zona Kalibrasi Model ODE (Irisan Penuh 2017–2021)")
    ax.axvspan(2021.6, 2026.4, color="#fef3c7", alpha=0.55, label="Zona Simulasi Skenario Prospektif (Tanpa Data Kasus)")
    ax.axvline(2020.25, color="#475569", ls="--", lw=1.3, label="Patahan COVID-19 (Apr 2020) & Basis SP2020")

    for yp, (lbl, s_yr, e_yr, col_h, note) in zip(y_pos, streams):
        ax.barh(yp, (e_yr - s_yr) + 0.8, left=s_yr - 0.4, height=0.52, color=col_h, alpha=0.88, edgecolor="white")
        ax.text(e_yr + 0.55, yp, note, va="center", ha="left", fontsize=8, color="#1e293b")

    ax.set_yticks(y_pos)
    ax.set_yticklabels([s[0] for s in streams], fontsize=9)
    ax.set_xlim(2013.5, 2032.2)
    ax.set_xticks(range(2014, 2027))
    ax.set_xlabel("Tahun Kalender")
    ax.set_title("Kesesuaian Cakupan Waktu, Resolusi, & Kesiapan Integrasi Dataset Nasional (2014–2026)", fontsize=11.5, fontweight="bold", pad=30)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=3, fontsize=8, frameon=True)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.grid(axis="y", visible=False)
    fig.savefig(FIG_DIR / "fig_05_temporal_alignment_matrix.png", bbox_inches="tight")
    plt.close(fig)

    with open(EDA_DIR / "eda_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    return summary


def main() -> None:
    data = load_data()
    nat_annual = build_integrated_national_annual(data)
    summary = analyze_and_plot(data, nat_annual)
    print("Stage 3 EDA completed successfully.")
    print(json.dumps(summary, indent=2, ensure_ascii=False)[:3500])


if __name__ == "__main__":
    main()
