"""
Stage 3 — Exploratory Data Analysis (EDA)
Project: MEASLES-MATHEMATICAL-MODELLING

Reads ONLY from 02_DATA_AUDIT/processed_data/ (and never 00_SOURCE_DATA/).
Generates reproducible summary statistics (03_EDA/eda_summary.json)
and publication-quality figures (03_EDA/figures/*.png).
"""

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

ROOT = Path(__file__).resolve().parent.parent
PROC = ROOT / "02_DATA_AUDIT" / "processed_data"
FIG_DIR = ROOT / "03_EDA" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", context="notebook", font_scale=1.05)


def load_data():
    df_m = pd.read_csv(PROC / "measles_monthly_province_2017_2021.csv", parse_dates=["date"])
    df_ann = pd.read_csv(PROC / "measles_annual_summary_2017_2021.csv")
    df_pop = pd.read_csv(PROC / "population_province_2017_2026.csv")
    df_w = pd.read_csv(PROC / "immunization_wuenic_national_2014_2025.csv")
    df_adm = pd.read_csv(PROC / "immunization_admin_province_2017_2021.csv")
    return df_m, df_ann, df_pop, df_w, df_adm


def main():
    df_m, df_ann, df_pop, df_w, df_adm = load_data()

    # 1. National monthly series
    nat_m = (
        df_m.groupby(["date", "year", "month", "month_name", "regime"], as_index=False)["suspected_cases"]
        .sum()
        .sort_values("date")
    )
    nat_m["rolling_3m"] = nat_m["suspected_cases"].rolling(3, center=True).mean()

    pre = nat_m[nat_m["regime"] == "PRE_COVID"]
    pre_no_dec18 = pre[~((pre["year"] == 2018) & (pre["month"] == 12))]
    cov = nat_m[nat_m["regime"] == "COVID_DISRUPTION"]

    # Seasonal index on pre-COVID (excluding Dec 2018 truncation artifact)
    overall_pre_mean = pre_no_dec18["suspected_cases"].mean()
    seasonal = (
        pre_no_dec18.groupby(["month", "month_name"], as_index=False)["suspected_cases"]
        .agg(["mean", "median", "std", "count"])
        .reset_index()
        .sort_values("month")
    )
    seasonal["seasonal_index"] = seasonal["mean"] / overall_pre_mean

    # 2. Provincial annual cases & BPS-standardized IR (2017-2021)
    prov_ann = df_m.groupby(["year", "province"], as_index=False).agg(
        suspected_cases=("suspected_cases", "sum"),
        months_positive=("suspected_cases", lambda s: int((s > 0).sum())),
    )
    pop_prov = df_pop[(~df_pop["is_national"]) & (df_pop["year"].between(2017, 2021))][
        ["year", "province", "population", "density_per_km2", "census_regime"]
    ]
    prov_ann = prov_ann.merge(pop_prov, on=["year", "province"], how="left")
    prov_ann["ir_per_100k"] = (prov_ann["suspected_cases"] / prov_ann["population"]) * 100_000.0

    # Merge provincial admin MCV1/MCV2
    adm_prov = df_adm[~df_adm["is_national"]][
        ["year", "province", "mcv1_admin_pct", "mcv2_admin_pct", "mcv1_mcv2_gap_admin_pp"]
    ]
    prov_ann = prov_ann.merge(adm_prov, on=["year", "province"], how="left")

    # Save merged provincial annual panel for downstream Stage 4/5 use
    prov_ann.to_csv(PROC / "measles_province_annual_panel_2017_2021.csv", index=False)

    # Provincial summary across 2017-2021 & pre-COVID 2017-2019
    prov_summary = (
        prov_ann.groupby("province", as_index=False)
        .agg(
            total_cases_2017_2021=("suspected_cases", "sum"),
            mean_ir_2017_2021=("ir_per_100k", "mean"),
            years_zero_reported=("suspected_cases", lambda s: int((s == 0).sum())),
            total_months_positive=("months_positive", "sum"),
            mean_mcv1_admin=("mcv1_admin_pct", "mean"),
            mean_mcv2_admin=("mcv2_admin_pct", "mean"),
        )
        .sort_values("total_cases_2017_2021", ascending=False)
    )
    pre_ir = (
        prov_ann[prov_ann["year"].between(2017, 2019)]
        .groupby("province", as_index=False)["ir_per_100k"]
        .mean()
        .rename(columns={"ir_per_100k": "mean_ir_2017_2019"})
    )
    prov_summary = prov_summary.merge(pre_ir, on="province", how="left")

    # Consistent reporting provinces (0 zero-years & >=40 positive months out of 60)
    consistent_provs = prov_summary[
        (prov_summary["years_zero_reported"] == 0) & (prov_summary["total_months_positive"] >= 40)
    ].sort_values("total_cases_2017_2021", ascending=False)

    # Correlations (ecological, descriptive only)
    valid_corr = prov_summary[prov_summary["years_zero_reported"] == 0]
    rho_mcv1, p_mcv1 = stats.spearmanr(valid_corr["mean_mcv1_admin"], valid_corr["mean_ir_2017_2019"])
    rho_mcv2, p_mcv2 = stats.spearmanr(valid_corr["mean_mcv2_admin"], valid_corr["mean_ir_2017_2019"])

    # --- FIGURE 1: National Monthly Time Series ---
    fig, ax = plt.subplots(figsize=(12, 5.2))
    ax.axvspan(pd.Timestamp("2020-04-01"), pd.Timestamp("2021-12-31"), color="#fde0dd", alpha=0.55, label="Disrupsi Surveilans COVID-19 (Apr 2020–Des 2021)")
    ax.plot(nat_m["date"], nat_m["suspected_cases"], color="#1f78b4", marker="o", markersize=4, linewidth=1.6, label="Kasus Suspek Bulanan")
    ax.plot(nat_m["date"], nat_m["rolling_3m"], color="#08306b", linestyle="--", linewidth=1.5, label="Rata-rata Bergerak 3 Bulan")
    dec18 = nat_m[(nat_m["year"] == 2018) & (nat_m["month"] == 12)].iloc[0]
    ax.scatter([dec18["date"]], [dec18["suspected_cases"]], color="#e31a1c", s=70, zorder=5)
    ax.annotate("Artefak Des 2018\n(n=16; tarik data 10 Jan 2019)", xy=(dec18["date"], dec18["suspected_cases"]),
                xytext=(pd.Timestamp("2018-04-01"), 320),
                arrowprops=dict(arrowstyle="->", color="#e31a1c", lw=1.2),
                fontsize=9, fontweight="bold", color="#b2182b")
    ax.axvline(pd.Timestamp("2020-04-01"), color="#b2182b", linestyle=":", linewidth=1.2)
    ax.set_title("Deret Waktu Nasional Kasus Suspek Campak Bulanan di Indonesia (Jan 2017 – Des 2021)", fontweight="bold")
    ax.set_ylabel("Jumlah Kasus Suspek Campak")
    ax.set_xlabel("Bulan")
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=6))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.legend(loc="upper right", frameon=True)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig1_national_monthly_timeseries.png", dpi=300)
    plt.close(fig)

    # --- FIGURE 2: Pre-COVID Seasonality ---
    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    order = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Ags", "Sep", "Okt", "Nov", "Des"]
    sns.boxplot(data=pre_no_dec18, x="month_name", y="suspected_cases", order=order, color="#a6cee3", ax=ax, width=0.55)
    ax.plot(range(12), seasonal.set_index("month_name").loc[order, "mean"].values, color="#08519c", marker="D", linewidth=2, label="Rata-rata Bulanan (Pra-COVID, tanpa Des 2018)")
    ax.axhline(overall_pre_mean, color="#636363", linestyle="--", linewidth=1, label=f"Rata-rata Keseluruhan ({overall_pre_mean:.0f} kasus/bln)")
    ax.set_title("Profil Musiman Kasus Suspek Campak Pra-COVID-19 (Jan 2017 – Mar 2020, tanpa artefak Des 2018)", fontweight="bold")
    ax.set_xlabel("Bulan Kalender")
    ax.set_ylabel("Kasus Suspek Campak")
    ax.legend(loc="upper right")
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig2_pre_covid_seasonality.png", dpi=300)
    plt.close(fig)

    # --- FIGURE 3: Provincial IR Heatmap ---
    piv_ir = prov_ann.pivot(index="province", columns="year", values="ir_per_100k")
    piv_ir = piv_ir.loc[prov_summary["province"].values]
    fig, ax = plt.subplots(figsize=(9.5, 11.5))
    sns.heatmap(piv_ir, annot=True, fmt=".2f", cmap="YlOrRd", linewidths=0.4, cbar_kws={"label": "IR Suspek Campak per 100.000 Penduduk (BPS)"}, ax=ax)
    ax.set_title("Peta Panas Laju Insidensi (IR) Suspek Campak 34 Provinsi (2017–2021)\n(Nilai 0.00 menandakan pelaporan nol pada tahun tersebut)", fontweight="bold")
    ax.set_xlabel("Tahun")
    ax.set_ylabel("Provinsi (diurutkan berdasarkan total kasus 2017–2021)")
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig3_provincial_ir_heatmap.png", dpi=300)
    plt.close(fig)

    # --- FIGURE 4: National WUENIC vs Admin MCV1 & MCV2 (2014-2025) ---
    fig, ax = plt.subplots(figsize=(11, 5.2))
    ax.plot(df_w["year"], df_w["mcv1_wuenic_pct"], marker="o", lw=2.2, color="#1b9e77", label="MCV1 WUENIC (2025 rev.)")
    ax.plot(df_w["year"], df_w["mcv1_admin_pct"], marker="^", lw=1.4, ls="--", color="#66c2a5", label="MCV1 Administratif")
    ax.plot(df_w["year"], df_w["mcv2_wuenic_pct"], marker="s", lw=2.2, color="#7570b3", label="MCV2 WUENIC (2025 rev.)")
    ax.plot(df_w["year"], df_w["mcv2_admin_pct"], marker="v", lw=1.4, ls="--", color="#8da0cb", label="MCV2 Administratif")
    ax.axhline(95, color="#d95f02", linestyle=":", linewidth=1.6, label="Ambang Kekebalan Kelompok WHO (95%)")
    ax.axvspan(2020, 2021.5, color="#f0f0f0", alpha=0.7, label="Periode Akut Pandemi COVID-19")
    ax.set_ylim(20, 110)
    ax.set_xticks(df_w["year"])
    ax.set_title("Cakupan Imunisasi Campak Nasional MCV1 & MCV2: WUENIC vs Administratif (2014–2025)", fontweight="bold")
    ax.set_xlabel("Tahun")
    ax.set_ylabel("Cakupan (%)")
    ax.legend(loc="lower right", ncol=2, frameon=True)
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig4_mcv1_mcv2_national_wuenic.png", dpi=300)
    plt.close(fig)

    # --- FIGURE 5: Provincial MCV1 vs MCV2 and MCV2 vs Pre-COVID IR ---
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
    c_mask = prov_summary["years_zero_reported"] == 0
    axes[0].scatter(prov_summary.loc[~c_mask, "mean_mcv1_admin"], prov_summary.loc[~c_mask, "mean_mcv2_admin"],
                    color="#bdbdbd", alpha=0.8, s=55, label="Provinsi dgn >=1 tahun nol-lapor")
    axes[0].scatter(prov_summary.loc[c_mask, "mean_mcv1_admin"], prov_summary.loc[c_mask, "mean_mcv2_admin"],
                    color="#2b8cbe", s=65, edgecolor="k", linewidth=0.5, label="Provinsi konsisten melapor (0 tahun nol)")
    axes[0].axhline(95, color="#d95f02", ls=":", lw=1.2)
    axes[0].axvline(95, color="#d95f02", ls=":", lw=1.2)
    axes[0].set_title("Rata-rata Cakupan Admin MCV1 vs MCV2 (2017–2021)", fontweight="bold")
    axes[0].set_xlabel("Rata-rata MCV1 Administratif (%)")
    axes[0].set_ylabel("Rata-rata MCV2 Administratif (%)")
    axes[0].legend(loc="lower right", fontsize=8.5)

    axes[1].scatter(prov_summary.loc[c_mask, "mean_mcv2_admin"], prov_summary.loc[c_mask, "mean_ir_2017_2019"],
                    color="#e6550d", s=65, edgecolor="k", linewidth=0.5)
    for _, r in prov_summary.loc[c_mask].nlargest(6, "mean_ir_2017_2019").iterrows():
        axes[1].annotate(r["province"], (r["mean_mcv2_admin"], r["mean_ir_2017_2019"]), fontsize=8, xytext=(4, 3), textcoords="offset points")
    axes[1].set_title(f"MCV2 Admin vs IR Pra-COVID 2017–2019 (Prov. Konsisten)\nSpearman rho = {rho_mcv2:.3f} (p = {p_mcv2:.3f})", fontweight="bold")
    axes[1].set_xlabel("Rata-rata MCV2 Administratif 2017–2021 (%)")
    axes[1].set_ylabel("Rata-rata IR Suspek Campak 2017–2019 (/100k)")
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig5_provincial_mcv_vs_ir.png", dpi=300)
    plt.close(fig)

    summary = {
        "national_monthly": {
            "total_months": int(len(nat_m)),
            "total_cases_2017_2021": int(nat_m["suspected_cases"].sum()),
            "pre_covid_months": int(len(pre)),
            "pre_covid_mean_with_dec18": round(float(pre["suspected_cases"].mean()), 2),
            "pre_covid_median_with_dec18": float(pre["suspected_cases"].median()),
            "pre_covid_mean_no_dec18": round(float(pre_no_dec18["suspected_cases"].mean()), 2),
            "pre_covid_median_no_dec18": float(pre_no_dec18["suspected_cases"].median()),
            "covid_months": int(len(cov)),
            "covid_mean": round(float(cov["suspected_cases"].mean()), 2),
            "covid_median": float(cov["suspected_cases"].median()),
            "pct_drop_mean_pre_to_covid": round(100.0 * (1.0 - cov["suspected_cases"].mean() / pre_no_dec18["suspected_cases"].mean()), 2),
        },
        "seasonality_pre_covid_no_dec18": seasonal[["month", "month_name", "mean", "median", "seasonal_index"]].round(3).to_dict(orient="records"),
        "annual_summary": df_ann.to_dict(orient="records"),
        "top_10_provinces_by_cases": prov_summary.head(10).round(3).to_dict(orient="records"),
        "top_10_provinces_by_mean_ir_2017_2021": prov_summary.sort_values("mean_ir_2017_2021", ascending=False).head(10).round(3).to_dict(orient="records"),
        "consistent_provinces_count": int(len(consistent_provs)),
        "consistent_provinces_top10": consistent_provs.head(10).round(3).to_dict(orient="records"),
        "ecological_correlations_consistent_provs": {
            "n_provinces": int(len(valid_corr)),
            "spearman_mcv1_vs_ir_2017_2019": {"rho": round(float(rho_mcv1), 4), "p_value": round(float(p_mcv1), 4)},
            "spearman_mcv2_vs_ir_2017_2019": {"rho": round(float(rho_mcv2), 4), "p_value": round(float(p_mcv2), 4)},
        },
        "wuenic_national_summary": {
            "mcv1_2017_2025_min": float(df_w[df_w["year"] >= 2017]["mcv1_wuenic_pct"].min()),
            "mcv1_2017_2025_max": float(df_w[df_w["year"] >= 2017]["mcv1_wuenic_pct"].max()),
            "mcv2_2017_2025_min": float(df_w[df_w["year"] >= 2017]["mcv2_wuenic_pct"].min()),
            "mcv2_2017_2025_max": float(df_w[df_w["year"] >= 2017]["mcv2_wuenic_pct"].max()),
            "mean_mcv1_mcv2_gap_2017_2021_pp": round(float(df_w[df_w["year"].between(2017, 2021)]["mcv1_mcv2_gap_wuenic_pp"].mean()), 2),
        },
    }

    with open(ROOT / "03_EDA" / "eda_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print("[OK] EDA complete. Summary saved to 03_EDA/eda_summary.json and 5 figures in 03_EDA/figures/")


if __name__ == "__main__":
    main()
