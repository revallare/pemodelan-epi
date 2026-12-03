#!/usr/bin/env python3
"""
Generate formal Data Dictionary (CSV + Markdown) for all Stage 2 audited source
datasets and raw-extracted tables in 02_DATA_AUDIT/processed_data/.
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
AUDIT_DIR = ROOT / "02_DATA_AUDIT"
PROCESSED_DIR = AUDIT_DIR / "processed_data"


DESCRIPTIONS: dict[tuple[str, str], tuple[str, str, str, str, str]] = {
    # (dataset_file, column_name) -> (source_origin, unit, time_resolution, geo_resolution, definition_and_notes)
    ("measles_national_monthly_2017_2021.csv", "year"): ("Profil Kesehatan Indonesia 2017-2021 (Lampiran 6.23/6.24/62.c)", "calendar year", "Monthly", "National (Indonesia)", "Reporting year (2017-2021)."),
    ("measles_national_monthly_2017_2021.csv", "month"): ("Profil Kesehatan Indonesia 2017-2021", "month index (1-12)", "Monthly", "National (Indonesia)", "Calendar month index from 1 (January) to 12 (December)."),
    ("measles_national_monthly_2017_2021.csv", "year_month"): ("Derived during extraction", "YYYY-MM string", "Monthly", "National (Indonesia)", "ISO year-month label (2017-01 to 2021-12)."),
    ("measles_national_monthly_2017_2021.csv", "suspected_measles_cases"): ("Profil Kesehatan Indonesia 2017-2021", "reported suspected cases (persons)", "Monthly", "National (Indonesia)", "Clinically suspected measles cases (suspek campak) reported nationally per month; NOT exclusively lab-confirmed measles."),
    ("measles_national_monthly_2017_2021.csv", "source_file"): ("Metadata", "filename", "Monthly", "National (Indonesia)", "Exact source PDF filename in 00_SOURCE_DATA/measles_cases/."),
    ("measles_national_monthly_2017_2021.csv", "source_page"): ("Metadata", "1-indexed PDF page", "Monthly", "National (Indonesia)", "1-indexed page number in the PDF where the monthly table resides."),

    ("measles_monthly_cases_province_2017_2021.csv", "jan"): ("Profil Kesehatan Indonesia 2017-2021", "reported suspected cases", "Monthly (columns Jan-Dec)", "Provincial + National", "Suspected measles cases reported in January (similarly feb..dec for Feb-Dec)."),
    ("measles_monthly_cases_province_2017_2021.csv", "reported_total"): ("Profil Kesehatan Indonesia 2017-2021", "reported suspected cases", "Annual sum in monthly table", "Provincial + National", "Annual total printed in column Total of the monthly table."),
    ("measles_monthly_cases_province_2017_2021.csv", "computed_month_sum"): ("Audit check", "reported suspected cases", "Annual", "Provincial + National", "Programmatic sum of Jan..Dec columns for reconciliation."),
    ("measles_monthly_cases_province_2017_2021.csv", "month_sum_diff"): ("Audit check", "cases difference", "Annual", "Provincial + National", "reported_total - computed_month_sum (0 across all 175 rows)."),

    ("measles_annual_summary_province_2017_2021.csv", "pdf_population"): ("Profil Kesehatan Indonesia 2017-2018 (Lampiran 6.22/6.23)", "persons", "Annual", "Provincial + National", "Population denominator printed inside 2017 & 2018 PDFs; NaN in 2019-2021 because PD3I table omits population."),
    ("measles_annual_summary_province_2017_2021.csv", "suspected_cases_male"): ("Profil Kesehatan Indonesia 2019-2021 (Lampiran 62.a)", "reported suspected cases", "Annual", "Provincial + National", "Male suspected measles cases (available 2019-2021 only)."),
    ("measles_annual_summary_province_2017_2021.csv", "suspected_cases_female"): ("Profil Kesehatan Indonesia 2019-2021 (Lampiran 62.a)", "reported suspected cases", "Annual", "Provincial + National", "Female suspected measles cases (available 2019-2021 only)."),
    ("measles_annual_summary_province_2017_2021.csv", "suspected_cases_total"): ("Profil Kesehatan Indonesia 2017-2021", "reported suspected cases", "Annual", "Provincial + National", "Total annual suspected measles cases; note 2018 Bali/Kalsel swap and 2021 +/-1 Jakarta/Papua Barat discrepancy vs monthly table."),
    ("measles_annual_summary_province_2017_2021.csv", "ir_per_100k_pdf"): ("Profil Kesehatan Indonesia 2017-2021", "cases per 100,000 population", "Annual", "Provincial (2017-2018) / National (2017-2020)", "Reported Incidence Rate per 100,000 population; blank (NaN) in 2021 appendix table."),
    ("measles_annual_summary_province_2017_2021.csv", "deaths_pdf"): ("Profil Kesehatan Indonesia 2017-2018", "deaths", "Annual", "Provincial + National", "Reported suspected measles deaths (1 in 2017, 0 in 2018; omitted from PD3I table 2019-2021)."),

    ("measles_age_vaccination_province_2017_2021.csv", "age_lt1_total"): ("Profil Kesehatan Indonesia 2017-2021", "reported suspected cases", "Annual", "Provincial + National", "Total suspected cases aged <1 year (and similarly 1_4, 5_9, 10_14, gt14)."),
    ("measles_age_vaccination_province_2017_2021.csv", "age_unknown_total"): ("Profil Kesehatan Indonesia 2018-2021", "reported suspected cases", "Annual", "Provincial + National", "Suspected cases with unknown age (column introduced in 2018; NaN in 2017)."),
    ("measles_age_vaccination_province_2017_2021.csv", "total_vaccinated"): ("Profil Kesehatan Indonesia 2017-2021", "cases with >=1 MCV dose", "Annual", "Provincial + National", "Suspected cases who had received at least 1 dose of measles vaccine."),
    ("measles_age_vaccination_province_2017_2021.csv", "pct_vaccinated_pdf"): ("Profil Kesehatan Indonesia 2017-2021", "percent (%)", "Annual", "Provincial + National", "Percentage of suspected cases vaccinated (>=1 dose); NaN where 0 cases (2018 Maluku Utara)."),

    ("measles_outbreak_lab_province_2017_2021.csv", "klb_total_events"): ("Profil Kesehatan Indonesia 2017-2021", "outbreak events (KLB)", "Annual", "Provincial + National", "Number of suspected measles outbreaks (>=5 suspected cases within 4 consecutive weeks, epidemiologically linked)."),
    ("measles_outbreak_lab_province_2017_2021.csv", "klb_total_cases"): ("Profil Kesehatan Indonesia 2017-2021", "suspected cases in outbreaks", "Annual", "Provincial + National", "Suspected cases linked to KLB (caveat: 2018 printed 8,429 = total annual suspected cases)."),
    ("measles_outbreak_lab_province_2017_2021.csv", "lab_total_serum_samples"): ("Profil Kesehatan Indonesia 2017-2021", "serum specimens", "Annual", "Provincial + National", "Total blood/serum samples tested from suspected measles outbreaks."),
    ("measles_outbreak_lab_province_2017_2021.csv", "lab_measles_cases"): ("Profil Kesehatan Indonesia 2017-2021", "lab-confirmed measles cases in KLB", "Annual", "Provincial + National", "Outbreak cases lab-confirmed positive for measles IgM."),
    ("measles_outbreak_lab_province_2017_2021.csv", "lab_rubella_cases"): ("Profil Kesehatan Indonesia 2017-2021", "lab-confirmed rubella cases in KLB", "Annual", "Provincial + National", "Outbreak suspected-measles cases lab-confirmed positive for rubella."),

    ("kemenkes_immunization_province_2017_2021.csv", "surviving_infants_target"): ("Profil Kesehatan Indonesia 2017-2021", "target infants (persons)", "Annual", "Provincial + National", "Target surviving infant population denominator used by Kemkes."),
    ("kemenkes_immunization_province_2017_2021.csv", "mcv1_coverage_pct"): ("Profil Kesehatan Indonesia 2017-2021", "percent (%)", "Annual", "Provincial + National", "Routine administrative coverage of Campak/MR1 among infants; can exceed 100% due to denominator mismatch."),
    ("kemenkes_immunization_province_2017_2021.csv", "dropout_dpt1_mcv1_pct"): ("Profil Kesehatan Indonesia 2017-2021", "percentage points (%)", "Annual", "Provincial + National", "Dropout rate DPT-HB-Hib1 minus Campak/MR1; negative values occur when MCV1 > DPT1."),
    ("kemenkes_immunization_province_2017_2021.csv", "mcv2_coverage_pct"): ("Profil Kesehatan Indonesia 2017-2021", "percent (%)", "Annual", "Provincial + National", "Routine administrative coverage of Campak/MR2 among baduta (18-24m); 2018 Papua Barat=266.0% outlier."),
    ("kemenkes_immunization_province_2017_2021.csv", "bias_mcv_coverage_pct"): ("Profil Kesehatan Indonesia 2017-2021", "percent (%)", "Annual", "Provincial + National", "School-based BIAS Class 1 measles/MR coverage; 0 in 2017 Java (MR campaign) and NaN in 16 provinces 2018."),

    ("population_provincial_2017_2026.csv", "population_thousand"): ("BPS Population CSVs (2017-2026)", "thousand persons", "Annual (mid-year/Sept 2020)", "Provincial (34->38) + National", "Official BPS population in thousands; 2017-2019 SUPAS/SP2010-based, 2020-2026 SP2020-based; NaN for 4 new Papua provinces in 2023."),
    ("population_provincial_2017_2026.csv", "population_persons_derived"): ("Derived (population_thousand * 1000)", "persons", "Annual", "Provincial + National", "Explicit unit conversion to persons for incidence rate verification."),
    ("population_provincial_2017_2026.csv", "population_growth_rate_pct"): ("BPS Population CSVs (2017-2026)", "percent per year (%)", "Annual", "Provincial + National", "Annual population growth rate; NaN for Kalimantan Utara in 2020 and 4 new Papua provinces in 2023."),

    ("wuenic_indonesia_mcv_2014_2025.csv", "antigen"): ("wuenic_idn.pdf (2025 revision, July 7, 2026)", "vaccine antigen code", "Annual", "National (Indonesia)", "MCV1 (1st dose measles), RCV1 (1st dose rubella), or MCV2 (2nd dose measles)."),
    ("wuenic_indonesia_mcv_2014_2025.csv", "wuenic_estimate_pct"): ("wuenic_idn.pdf", "percent (%)", "Annual", "National (Indonesia)", "WHO/UNICEF calibrated coverage estimate (excludes SIA/mass campaigns)."),
    ("wuenic_indonesia_mcv_2014_2025.csv", "wuenic_goc_dots"): ("wuenic_idn.pdf", "grade of confidence (1-3 dots)", "Annual", "National (Indonesia)", "1=low empirical support/challenged, 2=moderate, 3=high (R+, D+, S+)."),
    ("wuenic_indonesia_mcv_2014_2025.csv", "official_reported_pct"): ("wuenic_idn.pdf", "percent (%)", "Annual", "National (Indonesia)", "Official coverage reported by national authorities to WHO/UNICEF."),
    ("wuenic_indonesia_mcv_2014_2025.csv", "administrative_reported_pct"): ("wuenic_idn.pdf", "percent (%)", "Annual", "National (Indonesia)", "Unadjusted administrative coverage reported to WHO/UNICEF (103% in 2022 MCV1)."),
    ("wuenic_indonesia_mcv_2014_2025.csv", "survey_reported_pct"): ("wuenic_idn.pdf", "percent (%)", "Annual", "National (Indonesia)", "Coverage from supporting household surveys (Riskesdas/IDHS/Susenas); NaN where unavailable."),

    ("immunization_bb4567b_indonesia_2000_2024.csv", "DIM_TIME"): ("BB4567B_ALL_LATEST.csv", "calendar year", "Annual", "National (Indonesia subset of 205 countries)", "Year 2000-2024 (identical to WUENIC MCV2 estimates for 2014-2024)."),
    ("immunization_bb4567b_indonesia_2000_2024.csv", "RATE_PER_100_N"): ("BB4567B_ALL_LATEST.csv", "percent (%)", "Annual", "National (Indonesia)", "MCV2 immunization coverage percentage (0.0% in 2000-2002 before MCV2 routine rollout in 2003)."),
}


def main() -> None:
    rows = []
    for csv_path in sorted(PROCESSED_DIR.glob("*.csv")):
        df = pd.read_csv(csv_path)
        fname = csv_path.name
        for col in df.columns:
            desc = DESCRIPTIONS.get((fname, col))
            if desc is None:
                # Provide informative fallback for repeated/standard columns
                if col in ("feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"):
                    desc = DESCRIPTIONS[(fname, "jan")]
                elif col.startswith("age_") and col.endswith("_total"):
                    desc = DESCRIPTIONS[(fname, "age_lt1_total")]
                elif col.startswith("age_") and col.endswith("_vax"):
                    desc = ("Profil Kesehatan Indonesia 2017-2021", "vaccinated suspected cases (>=1 dose)", "Annual", "Provincial + National", f"Suspected cases in {col} stratum who received >=1 measles vaccine dose.")
                elif col in ("year", "province_raw", "province_standard", "geo_level", "source_file", "source_page", "province_no"):
                    desc = ("Extracted/Standardized Table Key", "string/integer", "Matches table", "Provincial + National", f"Standardized geographic/temporal/provenance key ({col}).")
                else:
                    desc = ("Source dataset column", "see source unit", "Matches table", "Matches table", f"Faithfully preserved column '{col}' from source.")
            non_null = int(df[col].notna().sum())
            null_cnt = int(df[col].isna().sum())
            sample_vals = df[col].dropna().astype(str).head(3).tolist()
            rows.append(
                {
                    "dataset_file": f"02_DATA_AUDIT/processed_data/{fname}",
                    "column_name": col,
                    "dtype": str(df[col].dtype),
                    "total_rows": int(len(df)),
                    "non_null_count": non_null,
                    "missing_count": null_cnt,
                    "source_origin": desc[0],
                    "unit": desc[1],
                    "time_resolution": desc[2],
                    "geographic_resolution": desc[3],
                    "sample_values": " | ".join(sample_vals),
                    "definition_and_audit_notes": desc[4],
                }
            )
    dd = pd.DataFrame(rows)
    dd.to_csv(AUDIT_DIR / "data_dictionary.csv", index=False)

    # Also produce readable Markdown summary
    md_lines = [
        "# Kamus Data (*Data Dictionary*) — Stage 2 Data Audit",
        "",
        "Dokumen ini mencatat spesifikasi lengkap setiap berkas hasil ekstraksi audit di `02_DATA_AUDIT/processed_data/` beserta asal sumbernya di `00_SOURCE_DATA/` (yang dipertahankan 100% *read-only*).",
        "",
        "## Ringkasan Berkas Terstruktur",
        "",
        "| Berkas (`02_DATA_AUDIT/processed_data/`) | Baris | Kolom | Sel Kosong (`NaN`) | Resolusi Waktu | Resolusi Geografis | Sumber Asli |",
        "| :--- | :---: | :---: | :---: | :--- | :--- | :--- |",
    ]
    for csv_path in sorted(PROCESSED_DIR.glob("*.csv")):
        df = pd.read_csv(csv_path)
        fname = csv_path.name
        t_res = "Bulanan (2017–2021)" if "monthly" in fname else ("Tahunan (2017–2026)" if "population" in fname else ("Tahunan (2014–2025)" if "wuenic" in fname else ("Tahunan (2000–2024)" if "bb4567b" in fname else "Tahunan (2017–2021)")))
        g_res = "Nasional Indonesia" if ("national" in fname or "wuenic" in fname or "bb4567b" in fname) else "Provinsi (34/38) + Nasional"
        src = "BPS CSV (10 berkas)" if "population" in fname else ("WUENIC PDF" if "wuenic" in fname else ("Data360 CSV" if "bb4567b" in fname else "Profil Kesehatan Indonesia 2017–2021 (5 PDF)"))
        md_lines.append(f"| `{fname}` | {len(df)} | {df.shape[1]} | {int(df.isna().sum().sum())} | {t_res} | {g_res} | {src} |")

    md_lines.extend([
        "",
        "Rincian lengkap tingkat kolom (*column-level*) tersedia pada [`02_DATA_AUDIT/data_dictionary.csv`](data_dictionary.csv) (total " + str(len(dd)) + " definisi variabel).",
        "",
        "## Variabel Utama per Domain",
        "",
    ])
    for ds_file, grp in dd.groupby("dataset_file"):
        md_lines.append(f"### `{Path(ds_file).name}`")
        md_lines.append("")
        md_lines.append("| Kolom | Tipe | Satuan | Hilang (`NaN`) | Definisi & Catatan Audit |")
        md_lines.append("| :--- | :--- | :--- | :---: | :--- |")
        for _, r in grp.iterrows():
            md_lines.append(f"| `{r['column_name']}` | `{r['dtype']}` | {r['unit']} | {r['missing_count']}/{r['total_rows']} | {r['definition_and_audit_notes']} |")
        md_lines.append("")

    (AUDIT_DIR / "data_dictionary.md").write_text("\n".join(md_lines), encoding="utf-8")
    print(f"Generated data_dictionary.csv ({len(dd)} rows) and data_dictionary.md.")


if __name__ == "__main__":
    main()
