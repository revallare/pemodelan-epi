#!/usr/bin/env python3
"""
Stage 2 Data Audit Pipeline — Mathematical Modelling of Measles Transmission in Indonesia.

Principles:
- Strictly READ-ONLY on 00_SOURCE_DATA/.
- Faithfully extracts raw tables into 02_DATA_AUDIT/processed_data/ without silent deletions or imputations.
- Preserves original units, time resolution, and geographic resolution.
- Performs programmatic consistency, missingness, duplicate, outlier, and cross-source checks.
"""

from __future__ import annotations

import csv
import glob
import json
import os
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pdfplumber
import pymupdf

ROOT = Path(__file__).resolve().parent.parent
SOURCE_DIR = ROOT / "00_SOURCE_DATA"
AUDIT_DIR = ROOT / "02_DATA_AUDIT"
PROCESSED_DIR = AUDIT_DIR / "processed_data"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


PROVINCE_MAP = {
    "aceh": "Aceh",
    "sumatera utara": "Sumatera Utara",
    "sumatera barat": "Sumatera Barat",
    "riau": "Riau",
    "jambi": "Jambi",
    "sumatera selatan": "Sumatera Selatan",
    "bengkulu": "Bengkulu",
    "lampung": "Lampung",
    "kep. bangka belitung": "Kepulauan Bangka Belitung",
    "kepulauan bangka belitung": "Kepulauan Bangka Belitung",
    "bangka belitung": "Kepulauan Bangka Belitung",
    "kepulauan riau": "Kepulauan Riau",
    "kep. riau": "Kepulauan Riau",
    "dki jakarta": "DKI Jakarta",
    "jakarta": "DKI Jakarta",
    "jawa barat": "Jawa Barat",
    "jawa tengah": "Jawa Tengah",
    "di yogyakarta": "DI Yogyakarta",
    "d.i. yogyakarta": "DI Yogyakarta",
    "d.i yogyakarta": "DI Yogyakarta",
    "d i yogyakarta": "DI Yogyakarta",
    "yogyakarta": "DI Yogyakarta",
    "jawa timur": "Jawa Timur",
    "banten": "Banten",
    "bali": "Bali",
    "nusa tenggara barat": "Nusa Tenggara Barat",
    "nusa tenggara timur": "Nusa Tenggara Timur",
    "kalimantan barat": "Kalimantan Barat",
    "kalimantan tengah": "Kalimantan Tengah",
    "kalimantan selatan": "Kalimantan Selatan",
    "kalimantan timur": "Kalimantan Timur",
    "kalimantan utara": "Kalimantan Utara",
    "sulawesi utara": "Sulawesi Utara",
    "sulawesi tengah": "Sulawesi Tengah",
    "sulawesi selatan": "Sulawesi Selatan",
    "sulawesi tenggara": "Sulawesi Tenggara",
    "gorontalo": "Gorontalo",
    "sulawesi barat": "Sulawesi Barat",
    "maluku": "Maluku",
    "maluku utara": "Maluku Utara",
    "papua barat": "Papua Barat",
    "papua barat daya": "Papua Barat Daya",
    "papua": "Papua",
    "papua selatan": "Papua Selatan",
    "papua tengah": "Papua Tengah",
    "papua pegunungan": "Papua Pegunungan",
    "indonesia": "Indonesia",
}


def standardize_province(raw_name: Any) -> str:
    if raw_name is None:
        return ""
    s = re.sub(r"\s+", " ", str(raw_name)).strip()
    key = s.lower()
    return PROVINCE_MAP.get(key, s)


def parse_id_number(val: Any, is_int: bool = False) -> float | int | None:
    """Parse Indonesian-formatted numbers ('.' thousands, ',' decimals) from Kemkes PDFs."""
    if val is None:
        return np.nan
    s = str(val).strip()
    if s in ("", "-", "–", "N/A", "NA", "n/a", "..."):
        return np.nan
    s = s.replace("*", "").strip()
    s = re.sub(r"\s+", "", s)
    if s in ("", "-"):
        return np.nan
    # Handle Indonesian decimal comma vs thousand dot
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    else:
        # In Kemkes PDFs, dots without commas are thousand separators (e.g., 2.505, 261.890.872)
        if re.fullmatch(r"-?\d{1,3}(\.\d{3})+", s):
            s = s.replace(".", "")
    try:
        num = float(s)
        if is_int:
            return int(round(num))
        return num
    except ValueError:
        return np.nan


def parse_en_number(val: Any) -> float:
    """Parse English-formatted numbers ('.' decimals) from BPS/WHO CSVs."""
    if val is None:
        return np.nan
    s = str(val).strip()
    if s in ("", "-", "–", "...", "N/A", "NA"):
        return np.nan
    try:
        return float(s)
    except ValueError:
        return np.nan


# ---------------------------------------------------------------------------
# 1. File Inventory (All 188 files in 00_SOURCE_DATA)
# ---------------------------------------------------------------------------
def build_inventory() -> pd.DataFrame:
    rows = []
    for path in sorted(SOURCE_DIR.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT).as_posix()
        parts = path.relative_to(SOURCE_DIR).parts
        domain = parts[0] if parts else "unknown"
        ext = path.suffix.lower()
        size = path.stat().st_size
        if domain == "literature":
            role = "Primary Literature Corpus (Stage 1)"
            audit_scope = "Reviewed in Stage 1"
        elif domain == "measles_cases":
            role = "Primary Measles Surveillance & Kemenkes Immunization"
            audit_scope = "Core Stage 2 Audit"
        elif domain == "immunization":
            role = "Primary Immunization Coverage (WHO/UNICEF WUENIC)"
            audit_scope = "Core Stage 2 Audit"
        elif domain == "population":
            role = "Primary Demographic Denominators (BPS)"
            audit_scope = "Core Stage 2 Audit"
        elif domain == "360_Indonesia":
            role = "Supplementary WHO/SDG Data360 Archive"
            audit_scope = "Supplementary Relevance Audit"
        else:
            role = "Other"
            audit_scope = "Unclassified"
        rows.append(
            {
                "relative_path": rel,
                "domain": domain,
                "subfolder": parts[1] if len(parts) > 2 else "",
                "filename": path.name,
                "extension": ext,
                "size_bytes": size,
                "role": role,
                "audit_scope": audit_scope,
            }
        )
    inv_df = pd.DataFrame(rows)
    inv_df.to_csv(AUDIT_DIR / "dataset_inventory.csv", index=False)
    return inv_df


# ---------------------------------------------------------------------------
# 2. Audit & Parse BPS Population CSVs (2017–2026)
# ---------------------------------------------------------------------------
def audit_population() -> tuple[pd.DataFrame, dict[str, Any]]:
    pop_files = sorted(
        (SOURCE_DIR / "population").glob("*.csv"),
        key=lambda p: int(re.search(r"(\d{4})\.csv$", p.name).group(1)),
    )
    records = []
    file_checks = []
    for fpath in pop_files:
        yr = int(re.search(r"(\d{4})\.csv$", fpath.name).group(1))
        with open(fpath, encoding="utf-8-sig") as f:
            raw_rows = list(csv.reader(f))
        header = raw_rows[0]
        footnotes = []
        data_count = 0
        for idx, r in enumerate(raw_rows[1:], start=2):
            c0 = (r[0] if r else "").strip()
            if (
                not c0
                or c0.startswith("<")
                or c0.lower().startswith("keterangan")
                or c0[0].isdigit()
                or "Laju" in c0
                or "Dalam Negeri" in c0
                or "kabupaten" in c0
            ):
                if c0:
                    footnotes.append(c0)
                continue
            data_count += 1
            prov_std = standardize_province(c0)
            geo_level = "NATIONAL" if prov_std == "Indonesia" else "PROVINCE"
            vals = r[1:] + [""] * max(0, 5 - len(r[1:]))
            records.append(
                {
                    "year": yr,
                    "source_file": fpath.name,
                    "province_raw": c0,
                    "province_standard": prov_std,
                    "geo_level": geo_level,
                    "population_thousand": parse_en_number(vals[0]),
                    "population_persons_derived": (
                        parse_en_number(vals[0]) * 1000.0
                        if not pd.isna(parse_en_number(vals[0]))
                        else np.nan
                    ),
                    "population_growth_rate_pct": parse_en_number(vals[1]),
                    "pct_of_total_population": parse_en_number(vals[2]),
                    "population_density_per_km2": parse_en_number(vals[3]),
                    "population_sex_ratio": parse_en_number(vals[4]),
                    "raw_population_str": vals[0].strip(),
                }
            )
        file_checks.append(
            {
                "year": yr,
                "filename": fpath.name,
                "columns": header,
                "sex_ratio_col_name": header[5] if len(header) > 5 else "",
                "data_rows": data_count,
                "footnote_rows": len(footnotes),
            }
        )

    df = pd.DataFrame(records)
    # Sum reconciliation check per year
    reconcile = []
    for yr, grp in df.groupby("year"):
        provs = grp[grp["geo_level"] == "PROVINCE"]
        nat = grp[grp["geo_level"] == "NATIONAL"]
        nat_val = float(nat["population_thousand"].iloc[0]) if len(nat) else np.nan
        prov_sum = float(provs["population_thousand"].sum(skipna=True))
        missing_pop_provs = provs[provs["population_thousand"].isna()]["province_standard"].tolist()
        missing_any_cols = {
            col: int(grp[col].isna().sum())
            for col in [
                "population_thousand",
                "population_growth_rate_pct",
                "pct_of_total_population",
                "population_density_per_km2",
                "population_sex_ratio",
            ]
            if grp[col].isna().sum() > 0
        }
        reconcile.append(
            {
                "year": int(yr),
                "province_count": int(len(provs)),
                "national_reported_thousand": nat_val,
                "province_sum_thousand": round(prov_sum, 3),
                "diff_thousand": round(nat_val - prov_sum, 3),
                "missing_population_provinces": missing_pop_provs,
                "missing_counts_by_col": missing_any_cols,
            }
        )

    # Check 2019->2020 series break (SUPAS 2015 vs SP 2020)
    nat_series = df[df["geo_level"] == "NATIONAL"].sort_values("year")[
        ["year", "population_thousand", "population_growth_rate_pct"]
    ]
    df.to_csv(PROCESSED_DIR / "population_provincial_2017_2026.csv", index=False)

    summary = {
        "total_rows": int(len(df)),
        "years": sorted(df["year"].unique().tolist()),
        "file_checks": file_checks,
        "annual_reconciliation": reconcile,
        "national_series": nat_series.to_dict(orient="records"),
    }
    return df, summary


# ---------------------------------------------------------------------------
# 3. Audit Immunization Data (BB4567B_ALL_LATEST.csv & wuenic_idn.pdf)
# ---------------------------------------------------------------------------
def audit_immunization() -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    bb_path = SOURCE_DIR / "immunization" / "BB4567B_ALL_LATEST.csv"
    bb_df = pd.read_csv(bb_path)
    idn_bb = bb_df[
        bb_df["GEO_NAME_SHORT"].str.contains("Indonesia", case=False, na=False)
        | (bb_df["DIM_GEO_CODE_M49"] == 360)
    ].copy()
    idn_bb = idn_bb.sort_values("DIM_TIME").reset_index(drop=True)
    idn_bb.to_csv(PROCESSED_DIR / "immunization_bb4567b_indonesia_2000_2024.csv", index=False)

    # Parse wuenic_idn.pdf pages 21 (MCV1), 23 (RCV1), 24 (MCV2)
    w_path = SOURCE_DIR / "immunization" / "wuenic_idn.pdf"
    doc = pymupdf.open(w_path)
    w_records = []
    page_antigens = {21: "MCV1", 23: "RCV1", 24: "MCV2"}
    for pg_num, antigen in page_antigens.items():
        lines = [l.strip() for l in doc[pg_num - 1].get_text("text").splitlines() if l.strip()]
        # Find header years (12 years: 2014..2025)
        yr_start = None
        for idx, line in enumerate(lines):
            if line == "2014" and idx + 11 < len(lines) and lines[idx + 11] == "2025":
                yr_start = idx
                break
        if yr_start is None:
            raise RuntimeError(f"Could not parse year header in wuenic_idn.pdf page {pg_num}")
        years = [int(lines[yr_start + k]) for k in range(12)]
        cursor = yr_start + 12

        def read_row(label: str) -> list[str]:
            nonlocal cursor
            assert lines[cursor] == label, f"Expected {label}, got {lines[cursor]} on p.{pg_num}"
            vals = lines[cursor + 1 : cursor + 13]
            cursor += 13
            return vals

        est = read_row("Estimate")
        goc = read_row("Estimate GoC")
        off = read_row("Official")
        adm = read_row("Administrative")
        srv = read_row("Survey")
        for i, yr in enumerate(years):
            w_records.append(
                {
                    "year": yr,
                    "antigen": antigen,
                    "wuenic_estimate_pct": parse_en_number(est[i]),
                    "wuenic_goc_dots": goc[i].count("•"),
                    "wuenic_goc_raw": goc[i],
                    "official_reported_pct": parse_en_number(off[i]),
                    "administrative_reported_pct": parse_en_number(adm[i]),
                    "survey_reported_pct": parse_en_number(srv[i]) if srv[i] not in ("-", "*") else np.nan,
                    "survey_raw": srv[i],
                    "source_pdf_page": pg_num,
                }
            )
    w_df = pd.DataFrame(w_records)
    w_df.to_csv(PROCESSED_DIR / "wuenic_indonesia_mcv_2014_2025.csv", index=False)

    # Cross-check BB4567B vs WUENIC MCV2
    mcv2_w = w_df[w_df["antigen"] == "MCV2"].set_index("year")["wuenic_estimate_pct"]
    bb_idn_idx = idn_bb.set_index("DIM_TIME")["RATE_PER_100_N"]
    common_years = sorted(set(mcv2_w.index).intersection(bb_idn_idx.index))
    diffs = {
        int(y): round(float(bb_idn_idx.loc[y] - mcv2_w.loc[y]), 4)
        for y in common_years
        if abs(bb_idn_idx.loc[y] - mcv2_w.loc[y]) > 1e-6
    }

    summary = {
        "bb4567b_total_rows": int(len(bb_df)),
        "bb4567b_unique_countries": int(bb_df["GEO_NAME_SHORT"].nunique()),
        "bb4567b_indicators": bb_df["IND_CODE"].unique().tolist(),
        "bb4567b_year_range": [int(bb_df["DIM_TIME"].min()), int(bb_df["DIM_TIME"].max())],
        "bb4567b_missing_per_col": {k: int(v) for k, v in bb_df.isna().sum().to_dict().items()},
        "bb4567b_duplicates": int(bb_df.duplicated(subset=["IND_CODE", "DIM_TIME", "DIM_GEO_CODE_M49"]).sum()),
        "bb4567b_indonesia_rows": int(len(idn_bb)),
        "wuenic_pdf_pages": len(doc),
        "wuenic_revision": "2025 revision (July 7, 2026)",
        "wuenic_vs_bb4567b_mcv2_diffs_2014_2024": diffs,
        "wuenic_outliers_over_100": w_df[w_df["administrative_reported_pct"] > 100][
            ["year", "antigen", "administrative_reported_pct"]
        ].to_dict(orient="records"),
    }
    return idn_bb, w_df, summary


# ---------------------------------------------------------------------------
# 4. Audit & Extract 5 Profil Kesehatan Indonesia PDFs (2017–2021)
# ---------------------------------------------------------------------------
PDF_MAP = {
    2017: {
        "path": SOURCE_DIR / "measles_cases" / "Profil-Kesehatan-Indonesia-2017.pdf",
        "imm1": 414,
        "do": 415,
        "imm2": 418,
        "bias": 419,
        "annual": 456,
        "monthly": 457,
        "age_vax": 458,
        "klb": 459,
        "klb_lab": 460,
    },
    2018: {
        "path": SOURCE_DIR / "measles_cases" / "profil-kesehatan-indonesia-2018.pdf",
        "imm1": 467,
        "do": 468,
        "imm2": 471,
        "bias": 472,
        "annual": 509,
        "monthly": 510,
        "age_vax": 511,
        "klb": 512,
        "klb_lab": 513,
    },
    2019: {
        "path": SOURCE_DIR / "measles_cases" / "Profil-Kesehatan-Indonesia-2019.pdf",
        "imm1": 406,
        "do": 407,
        "imm2": 409,
        "bias": 410,
        "annual": 443,
        "monthly": 445,
        "age_vax": 446,
        "klb": 447,
        "klb_lab": 448,
    },
    2020: {
        "path": SOURCE_DIR / "measles_cases" / "Profil-Kesehatan-Indonesia-2020.pdf",
        "imm1": 403,
        "do": 404,
        "imm2": 406,
        "bias": 407,
        "annual": 443,
        "monthly": 445,
        "age_vax": 446,
        "klb": 447,
        "klb_lab": 448,
    },
    2021: {
        "path": SOURCE_DIR / "measles_cases" / "Profil-Kesehatan-Indonesia-2021.pdf",
        "imm1": 451,
        "do": 452,
        "imm2": 454,
        "bias": 455,
        "annual": 493,
        "monthly": 495,
        "age_vax": 496,
        "klb": 497,
        "klb_lab": 498,
    },
}


def extract_prov_rows(table: list[list[Any]]) -> list[list[Any]]:
    """Extract 34 province rows (1..34) and the Indonesia summary row."""
    out = []
    for r in table:
        c0 = (r[0] or "").strip() if r and r[0] is not None else ""
        c1 = (r[1] or "").strip() if r and len(r) > 1 and r[1] is not None else ""
        # Handle merged header+row1 in 2019/2020 imm1 where '(1)\n1' is in cell 0
        if "\n" in c0 and c0.startswith("(1)"):
            split_row = []
            for cell in r:
                if cell is None:
                    split_row.append(None)
                else:
                    parts = str(cell).splitlines()
                    split_row.append(parts[-1].strip() if len(parts) > 1 else cell)
            r = split_row
            c0 = (r[0] or "").strip()
            c1 = (r[1] or "").strip()
        if re.fullmatch(r"\d{1,2}", c0) and 1 <= int(c0) <= 34:
            out.append(r)
        elif c0.lower() == "indonesia":
            out.append(r)
    return out


def audit_kemkes_pdfs(pop_df: pd.DataFrame, wuenic_df: pd.DataFrame) -> dict[str, Any]:
    monthly_records = []
    annual_records = []
    age_vax_records = []
    klb_records = []
    imm_records = []

    months_cols = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]

    for yr, cfg in PDF_MAP.items():
        with pdfplumber.open(cfg["path"]) as pdf:
            # --- A. Monthly Table ---
            t_mon = pdf.pages[cfg["monthly"] - 1].extract_tables()[0]
            for r in extract_prov_rows(t_mon):
                is_nat = (r[0] or "").strip().lower() == "indonesia"
                prov_raw = "Indonesia" if is_nat else (r[1] or "").strip()
                prov_std = standardize_province(prov_raw)
                m_vals = [parse_id_number(r[2 + i], is_int=True) for i in range(12)]
                rep_tot = parse_id_number(r[14], is_int=True)
                comp_sum = int(sum(v for v in m_vals if not pd.isna(v)))
                rec = {
                    "year": yr,
                    "source_file": cfg["path"].name,
                    "source_page": cfg["monthly"],
                    "province_no": np.nan if is_nat else int(r[0]),
                    "province_raw": prov_raw,
                    "province_standard": prov_std,
                    "geo_level": "NATIONAL" if is_nat else "PROVINCE",
                }
                for m_name, m_val in zip(months_cols, m_vals):
                    rec[m_name] = m_val
                rec["reported_total"] = rep_tot
                rec["computed_month_sum"] = comp_sum
                rec["month_sum_diff"] = int(rep_tot - comp_sum) if not pd.isna(rep_tot) else np.nan
                monthly_records.append(rec)

            # --- B. Annual / PD3I Summary Table ---
            t_ann = pdf.pages[cfg["annual"] - 1].extract_tables()[0]
            ir_footer_2019_2021 = np.nan
            if yr >= 2019:
                for r in t_ann:
                    if r and r[0] and "insidens rate" in str(r[0]).lower():
                        ir_footer_2019_2021 = parse_id_number(r[11])
            for r in extract_prov_rows(t_ann):
                is_nat = (r[0] or "").strip().lower() == "indonesia"
                prov_raw = "Indonesia" if is_nat else (r[1] or "").strip()
                prov_std = standardize_province(prov_raw)
                if yr in (2017, 2018):
                    annual_records.append(
                        {
                            "year": yr,
                            "source_file": cfg["path"].name,
                            "source_page": cfg["annual"],
                            "province_raw": prov_raw,
                            "province_standard": prov_std,
                            "geo_level": "NATIONAL" if is_nat else "PROVINCE",
                            "pdf_population": parse_id_number(r[2], is_int=True),
                            "suspected_cases_male": np.nan,
                            "suspected_cases_female": np.nan,
                            "suspected_cases_total": parse_id_number(r[3], is_int=True),
                            "ir_per_100k_pdf": parse_id_number(r[4]),
                            "deaths_pdf": parse_id_number(r[5], is_int=True),
                        }
                    )
                else:
                    val_11 = parse_id_number(r[11], is_int=True)
                    if is_nat and pd.isna(val_11):
                        # pull from 'Jumlah' row
                        jumlah_row = [row for row in t_ann if row and row[0] and row[0].strip().lower() == "jumlah"][0]
                        male = parse_id_number(jumlah_row[9], is_int=True)
                        female = parse_id_number(jumlah_row[10], is_int=True)
                        tot = parse_id_number(jumlah_row[11], is_int=True)
                    else:
                        male = parse_id_number(r[9], is_int=True)
                        female = parse_id_number(r[10], is_int=True)
                        tot = val_11
                    annual_records.append(
                        {
                            "year": yr,
                            "source_file": cfg["path"].name,
                            "source_page": cfg["annual"],
                            "province_raw": prov_raw,
                            "province_standard": prov_std,
                            "geo_level": "NATIONAL" if is_nat else "PROVINCE",
                            "pdf_population": np.nan,
                            "suspected_cases_male": male,
                            "suspected_cases_female": female,
                            "suspected_cases_total": tot,
                            "ir_per_100k_pdf": ir_footer_2019_2021 if is_nat else np.nan,
                            "deaths_pdf": np.nan,
                        }
                    )

            # --- C. Age & Vaccination Table ---
            t_age = pdf.pages[cfg["age_vax"] - 1].extract_tables()[0]
            for r in extract_prov_rows(t_age):
                is_nat = (r[0] or "").strip().lower() == "indonesia"
                prov_raw = "Indonesia" if is_nat else (r[1] or "").strip()
                prov_std = standardize_province(prov_raw)
                if yr == 2017:
                    # 15 cols: 2..11 age pairs, 12=Total Divaksinasi, 13=Total Kasus, 14=Proporsi
                    rec = {
                        "year": yr,
                        "source_file": cfg["path"].name,
                        "source_page": cfg["age_vax"],
                        "province_raw": prov_raw,
                        "province_standard": prov_std,
                        "geo_level": "NATIONAL" if is_nat else "PROVINCE",
                        "age_lt1_vax": parse_id_number(r[2], is_int=True),
                        "age_lt1_total": parse_id_number(r[3], is_int=True),
                        "age_1_4_vax": parse_id_number(r[4], is_int=True),
                        "age_1_4_total": parse_id_number(r[5], is_int=True),
                        "age_5_9_vax": parse_id_number(r[6], is_int=True),
                        "age_5_9_total": parse_id_number(r[7], is_int=True),
                        "age_10_14_vax": parse_id_number(r[8], is_int=True),
                        "age_10_14_total": parse_id_number(r[9], is_int=True),
                        "age_gt14_vax": parse_id_number(r[10], is_int=True),
                        "age_gt14_total": parse_id_number(r[11], is_int=True),
                        "age_unknown_vax": np.nan,
                        "age_unknown_total": np.nan,
                        "total_vaccinated": parse_id_number(r[12], is_int=True),
                        "total_cases": parse_id_number(r[13], is_int=True),
                        "pct_vaccinated_pdf": parse_id_number(r[14]),
                    }
                else:
                    # 17 cols: 2..13 age pairs, 14=Total Kasus, 15=Total Divaksinasi, 16=Proporsi
                    rec = {
                        "year": yr,
                        "source_file": cfg["path"].name,
                        "source_page": cfg["age_vax"],
                        "province_raw": prov_raw,
                        "province_standard": prov_std,
                        "geo_level": "NATIONAL" if is_nat else "PROVINCE",
                        "age_lt1_vax": parse_id_number(r[2], is_int=True),
                        "age_lt1_total": parse_id_number(r[3], is_int=True),
                        "age_1_4_vax": parse_id_number(r[4], is_int=True),
                        "age_1_4_total": parse_id_number(r[5], is_int=True),
                        "age_5_9_vax": parse_id_number(r[6], is_int=True),
                        "age_5_9_total": parse_id_number(r[7], is_int=True),
                        "age_10_14_vax": parse_id_number(r[8], is_int=True),
                        "age_10_14_total": parse_id_number(r[9], is_int=True),
                        "age_gt14_vax": parse_id_number(r[10], is_int=True),
                        "age_gt14_total": parse_id_number(r[11], is_int=True),
                        "age_unknown_vax": parse_id_number(r[12], is_int=True),
                        "age_unknown_total": parse_id_number(r[13], is_int=True),
                        "total_cases": parse_id_number(r[14], is_int=True),
                        "total_vaccinated": parse_id_number(r[15], is_int=True),
                        "pct_vaccinated_pdf": parse_id_number(r[16]),
                    }
                age_vax_records.append(rec)

            # --- D. KLB & Lab Confirmation Tables ---
            t_klb = pdf.pages[cfg["klb"] - 1].extract_tables()[0]
            t_lab = pdf.pages[cfg["klb_lab"] - 1].extract_tables()[0]
            klb_rows = {
                standardize_province("Indonesia" if (r[0] or "").strip().lower() == "indonesia" else r[1]): r
                for r in extract_prov_rows(t_klb)
            }
            lab_rows = {
                standardize_province("Indonesia" if (r[0] or "").strip().lower() == "indonesia" else r[1]): r
                for r in extract_prov_rows(t_lab)
            }
            for prov_std, r_k in klb_rows.items():
                r_l = lab_rows[prov_std]
                klb_records.append(
                    {
                        "year": yr,
                        "source_file": cfg["path"].name,
                        "province_standard": prov_std,
                        "geo_level": "NATIONAL" if prov_std == "Indonesia" else "PROVINCE",
                        "klb_total_events": parse_id_number(r_k[2], is_int=True),
                        "klb_specimens_gt5": parse_id_number(r_k[3], is_int=True),
                        "klb_full_investigation": parse_id_number(r_k[4], is_int=True),
                        "klb_reported_central": parse_id_number(r_k[5], is_int=True),
                        "klb_total_cases": parse_id_number(r_k[6], is_int=True),
                        "klb_deaths": parse_id_number(r_k[7], is_int=True),
                        "lab_total_serum_samples": parse_id_number(r_l[2], is_int=True),
                        "lab_measles_freq": parse_id_number(r_l[3], is_int=True),
                        "lab_measles_cases": parse_id_number(r_l[4], is_int=True),
                        "lab_rubella_freq": parse_id_number(r_l[5], is_int=True),
                        "lab_rubella_cases": parse_id_number(r_l[6], is_int=True),
                        "lab_mixed_freq": parse_id_number(r_l[7], is_int=True),
                        "lab_mixed_cases": parse_id_number(r_l[8], is_int=True),
                        "lab_negative_freq": parse_id_number(r_l[9], is_int=True),
                        "lab_negative_cases": parse_id_number(r_l[10], is_int=True),
                        "lab_pending_freq": parse_id_number(r_l[11], is_int=True),
                        "lab_pending_cases": parse_id_number(r_l[12], is_int=True),
                        "lab_no_specimen_freq": parse_id_number(r_l[13], is_int=True),
                        "lab_no_specimen_cases": parse_id_number(r_l[14], is_int=True),
                    }
                )

            # --- E. Immunization Tables (MCV1, DO, MCV2, BIAS Class 1) ---
            t_i1 = pdf.pages[cfg["imm1"] - 1].extract_tables()[0]
            t_do = pdf.pages[cfg["do"] - 1].extract_tables()[0]
            t_i2 = pdf.pages[cfg["imm2"] - 1].extract_tables()[0]
            t_bi = pdf.pages[cfg["bias"] - 1].extract_tables()[0]

            i1_map = {
                standardize_province("Indonesia" if (r[0] or "").strip().lower() == "indonesia" else r[1]): r
                for r in extract_prov_rows(t_i1)
            }
            do_map = {
                standardize_province("Indonesia" if (r[0] or "").strip().lower() == "indonesia" else r[1]): r
                for r in extract_prov_rows(t_do)
            }
            i2_map = {
                standardize_province("Indonesia" if (r[0] or "").strip().lower() == "indonesia" else r[1]): r
                for r in extract_prov_rows(t_i2)
            }
            bi_map = {
                standardize_province("Indonesia" if (r[0] or "").strip().lower() == "indonesia" else r[1]): r
                for r in extract_prov_rows(t_bi)
            }

            for prov_std, r1 in i1_map.items():
                rdo = do_map[prov_std]
                r2 = i2_map[prov_std]
                rbi = bi_map[prov_std]
                if yr in (2017, 2018):
                    surv_inf = parse_id_number(r1[3], is_int=True)
                    mcv1_n = parse_id_number(r1[14], is_int=True)
                    mcv1_pct = parse_id_number(r1[15])
                    baduta_target = parse_id_number(r2[2], is_int=True)
                    mcv2_n = parse_id_number(r2[5], is_int=True)
                    mcv2_pct = parse_id_number(r2[6])
                else:
                    surv_inf = parse_id_number(r1[4], is_int=True)
                    mcv1_n = parse_id_number(r1[21], is_int=True)
                    mcv1_pct = parse_id_number(r1[22])
                    baduta_target = parse_id_number(r2[4], is_int=True)
                    mcv2_n = parse_id_number(r2[15], is_int=True)
                    mcv2_pct = parse_id_number(r2[16])

                # Dropout table always has current year at col index 6
                do_dpt1_mcv1 = parse_id_number(rdo[6])
                # BIAS Class 1 target & Campak Kelas 1
                if yr in (2017, 2018, 2019, 2020):
                    bias_target = parse_id_number(rbi[2], is_int=True)
                    bias_n = parse_id_number(rbi[4], is_int=True)
                    bias_pct = parse_id_number(rbi[5])
                else:
                    bias_target = parse_id_number(rbi[2], is_int=True)
                    bias_n = parse_id_number(rbi[5], is_int=True)
                    bias_pct = parse_id_number(rbi[6])

                imm_records.append(
                    {
                        "year": yr,
                        "source_file": cfg["path"].name,
                        "province_standard": prov_std,
                        "geo_level": "NATIONAL" if prov_std == "Indonesia" else "PROVINCE",
                        "surviving_infants_target": surv_inf,
                        "mcv1_doses_administered": mcv1_n,
                        "mcv1_coverage_pct": mcv1_pct,
                        "dropout_dpt1_mcv1_pct": do_dpt1_mcv1,
                        "baduta_target": baduta_target,
                        "mcv2_doses_administered": mcv2_n,
                        "mcv2_coverage_pct": mcv2_pct,
                        "bias_class1_target": bias_target,
                        "bias_mcv_doses": bias_n,
                        "bias_mcv_coverage_pct": bias_pct,
                    }
                )

    df_mon = pd.DataFrame(monthly_records)
    df_ann = pd.DataFrame(annual_records)
    df_age = pd.DataFrame(age_vax_records)
    df_klb = pd.DataFrame(klb_records)
    df_imm = pd.DataFrame(imm_records)

    # Save national 60-month tidy series separately
    nat_mon = df_mon[df_mon["geo_level"] == "NATIONAL"].copy()
    nat_long_rows = []
    for _, row in nat_mon.iterrows():
        for m_idx, m_col in enumerate(months_cols, start=1):
            nat_long_rows.append(
                {
                    "year": int(row["year"]),
                    "month": m_idx,
                    "year_month": f"{int(row['year'])}-{m_idx:02d}",
                    "suspected_measles_cases": int(row[m_col]),
                    "source_file": row["source_file"],
                    "source_page": int(row["source_page"]),
                }
            )
    df_nat_mon = pd.DataFrame(nat_long_rows)

    df_mon.to_csv(PROCESSED_DIR / "measles_monthly_cases_province_2017_2021.csv", index=False)
    df_nat_mon.to_csv(PROCESSED_DIR / "measles_national_monthly_2017_2021.csv", index=False)
    df_ann.to_csv(PROCESSED_DIR / "measles_annual_summary_province_2017_2021.csv", index=False)
    df_age.to_csv(PROCESSED_DIR / "measles_age_vaccination_province_2017_2021.csv", index=False)
    df_klb.to_csv(PROCESSED_DIR / "measles_outbreak_lab_province_2017_2021.csv", index=False)
    df_imm.to_csv(PROCESSED_DIR / "kemenkes_immunization_province_2017_2021.csv", index=False)

    # ---- Quantitative Audit Checks ----
    # 1. Sum check within monthly table: province rows sum to Indonesia per month, and 12 months sum to Total
    mon_row_mismatches = df_mon[df_mon["month_sum_diff"] != 0][
        ["year", "province_standard", "reported_total", "computed_month_sum", "month_sum_diff"]
    ].to_dict(orient="records")

    mon_prov_vs_nat_mismatches = []
    for yr, grp in df_mon.groupby("year"):
        provs = grp[grp["geo_level"] == "PROVINCE"]
        nat = grp[grp["geo_level"] == "NATIONAL"].iloc[0]
        for col in months_cols + ["reported_total"]:
            p_sum = int(provs[col].sum())
            n_val = int(nat[col])
            if p_sum != n_val:
                mon_prov_vs_nat_mismatches.append(
                    {"year": int(yr), "column": col, "province_sum": p_sum, "indonesia_row": n_val}
                )

    # 2. Cross-table reconciliation (Annual vs Monthly vs Age/Vax)
    cross_table_mismatches = []
    merged = (
        df_ann[["year", "province_standard", "suspected_cases_total"]]
        .merge(df_mon[["year", "province_standard", "reported_total"]], on=["year", "province_standard"])
        .merge(df_age[["year", "province_standard", "total_cases"]], on=["year", "province_standard"])
    )
    for _, r in merged.iterrows():
        vals = {int(r["suspected_cases_total"]), int(r["reported_total"]), int(r["total_cases"])}
        if len(vals) > 1:
            cross_table_mismatches.append(
                {
                    "year": int(r["year"]),
                    "province": r["province_standard"],
                    "annual_table": int(r["suspected_cases_total"]),
                    "monthly_table": int(r["reported_total"]),
                    "age_vax_table": int(r["total_cases"]),
                }
            )

    # 3. Age-group sum vs total_cases in age_vax table
    age_sum_mismatches = []
    for _, r in df_age.iterrows():
        age_tot_cols = ["age_lt1_total", "age_1_4_total", "age_5_9_total", "age_10_14_total", "age_gt14_total", "age_unknown_total"]
        vax_cols = ["age_lt1_vax", "age_1_4_vax", "age_5_9_vax", "age_10_14_vax", "age_gt14_vax", "age_unknown_vax"]
        s_cases = int(sum(0 if pd.isna(r[c]) else r[c] for c in age_tot_cols))
        s_vax = int(sum(0 if pd.isna(r[c]) else r[c] for c in vax_cols))
        if s_cases != int(r["total_cases"]) or s_vax != int(r["total_vaccinated"]):
            age_sum_mismatches.append(
                {
                    "year": int(r["year"]),
                    "province": r["province_standard"],
                    "reported_cases": int(r["total_cases"]),
                    "age_sum": s_cases,
                    "reported_vax": int(r["total_vaccinated"]),
                    "vax_sum": s_vax,
                }
            )

    # 4. National annual IR recomputation against BPS & PDF populations
    nat_pop = pop_df[pop_df["geo_level"] == "NATIONAL"].set_index("year")["population_persons_derived"]
    nat_ann = df_ann[df_ann["geo_level"] == "NATIONAL"].sort_values("year")
    ir_recheck = []
    for _, r in nat_ann.iterrows():
        yr = int(r["year"])
        cases = int(r["suspected_cases_total"])
        bps_p = float(nat_pop.loc[yr])
        pdf_p = float(r["pdf_population"]) if not pd.isna(r["pdf_population"]) else np.nan
        ir_bps = round(cases / bps_p * 100000.0, 4)
        ir_pdf_calc = round(cases / pdf_p * 100000.0, 4) if not pd.isna(pdf_p) else np.nan
        ir_recheck.append(
            {
                "year": yr,
                "suspected_cases": cases,
                "bps_population": int(bps_p),
                "pdf_population": int(pdf_p) if not pd.isna(pdf_p) else None,
                "ir_pdf_table": None if pd.isna(r["ir_per_100k_pdf"]) else float(r["ir_per_100k_pdf"]),
                "ir_recomputed_bps_per_100k": ir_bps,
                "ir_recomputed_pdf_pop_per_100k": ir_pdf_calc,
            }
        )

    # 5. KLB lab consistency & measles positivity
    klb_nat = df_klb[df_klb["geo_level"] == "NATIONAL"].sort_values("year")
    klb_summary = []
    for _, r in klb_nat.iterrows():
        sum_lab_cases = int(
            r["lab_measles_cases"]
            + r["lab_rubella_cases"]
            + r["lab_mixed_cases"]
            + r["lab_negative_cases"]
            + r["lab_pending_cases"]
            + r["lab_no_specimen_cases"]
        )
        klb_summary.append(
            {
                "year": int(r["year"]),
                "klb_events": int(r["klb_total_events"]),
                "klb_cases_reported": int(r["klb_total_cases"]),
                "klb_deaths": int(r["klb_deaths"]),
                "serum_samples": int(r["lab_total_serum_samples"]),
                "measles_pos_cases": int(r["lab_measles_cases"]),
                "rubella_pos_cases": int(r["lab_rubella_cases"]),
                "mixed_pos_cases": int(r["lab_mixed_cases"]),
                "negative_cases": int(r["lab_negative_cases"]),
                "pending_cases": int(r["lab_pending_cases"]),
                "sum_lab_classified_cases": sum_lab_cases,
            }
        )

    # 6. Immunization outliers (>100% or negative DO) & Kemenkes vs WUENIC comparison
    imm_outliers = df_imm[
        (df_imm["mcv1_coverage_pct"] > 100)
        | (df_imm["mcv2_coverage_pct"] > 100)
        | (df_imm["bias_mcv_coverage_pct"] > 100)
        | (df_imm["dropout_dpt1_mcv1_pct"] < 0)
    ][
        [
            "year",
            "province_standard",
            "mcv1_coverage_pct",
            "mcv2_coverage_pct",
            "bias_mcv_coverage_pct",
            "dropout_dpt1_mcv1_pct",
        ]
    ].to_dict(orient="records")

    imm_nat = df_imm[df_imm["geo_level"] == "NATIONAL"].merge(
        wuenic_df[wuenic_df["antigen"] == "MCV1"][
            ["year", "wuenic_estimate_pct", "official_reported_pct", "administrative_reported_pct"]
        ].rename(
            columns={
                "wuenic_estimate_pct": "wuenic_mcv1_est",
                "official_reported_pct": "wuenic_mcv1_off",
                "administrative_reported_pct": "wuenic_mcv1_adm",
            }
        ),
        on="year",
    ).merge(
        wuenic_df[wuenic_df["antigen"] == "MCV2"][
            ["year", "wuenic_estimate_pct", "official_reported_pct", "administrative_reported_pct"]
        ].rename(
            columns={
                "wuenic_estimate_pct": "wuenic_mcv2_est",
                "official_reported_pct": "wuenic_mcv2_off",
                "administrative_reported_pct": "wuenic_mcv2_adm",
            }
        ),
        on="year",
    )

    # Check province sum vs Indonesia in Kemkes immunization tables
    imm_sum_checks = []
    for yr, grp in df_imm.groupby("year"):
        provs = grp[grp["geo_level"] == "PROVINCE"]
        nat = grp[grp["geo_level"] == "NATIONAL"].iloc[0]
        imm_sum_checks.append(
            {
                "year": int(yr),
                "surv_inf_prov_sum": int(provs["surviving_infants_target"].sum()),
                "surv_inf_nat": int(nat["surviving_infants_target"]),
                "mcv1_prov_sum": int(provs["mcv1_doses_administered"].sum()),
                "mcv1_nat": int(nat["mcv1_doses_administered"]),
                "mcv2_prov_sum": int(provs["mcv2_doses_administered"].sum()),
                "mcv2_nat": int(nat["mcv2_doses_administered"]),
            }
        )

    summary = {
        "monthly_row_sum_mismatches": mon_row_mismatches,
        "monthly_province_vs_national_mismatches": mon_prov_vs_nat_mismatches,
        "cross_table_total_cases_mismatches": cross_table_mismatches,
        "age_vax_sum_mismatches": age_sum_mismatches,
        "national_ir_recheck": ir_recheck,
        "klb_lab_national_summary": klb_summary,
        "immunization_provincial_outliers_or_negative_do": imm_outliers,
        "immunization_national_kemenkes_vs_wuenic": imm_nat[
            [
                "year",
                "mcv1_coverage_pct",
                "wuenic_mcv1_adm",
                "wuenic_mcv1_off",
                "wuenic_mcv1_est",
                "mcv2_coverage_pct",
                "wuenic_mcv2_adm",
                "wuenic_mcv2_off",
                "wuenic_mcv2_est",
                "bias_mcv_coverage_pct",
            ]
        ].to_dict(orient="records"),
        "immunization_sum_checks": imm_sum_checks,
        "national_60_months_count": int(len(df_nat_mon)),
        "national_60_months_missing": int(df_nat_mon["suspected_measles_cases"].isna().sum()),
    }
    return summary


# ---------------------------------------------------------------------------
# 5. Audit All 36 Folders in 00_SOURCE_DATA/360_Indonesia
# ---------------------------------------------------------------------------
def audit_360_indonesia() -> tuple[pd.DataFrame, dict[str, Any]]:
    base = SOURCE_DIR / "360_Indonesia"
    records = []
    for d in sorted(base.iterdir()):
        if not d.is_dir():
            continue
        metas = list(d.glob("*Metadata*.csv"))
        datas = list(d.glob("*Dataset*.csv"))
        name, short_name, ind_code = "", "", ""
        if metas:
            with open(metas[0], encoding="utf-8-sig") as f:
                for r in csv.DictReader(f):
                    prop = r.get("Property", "")
                    if prop == "Name":
                        name = r.get("Value", "")
                    elif prop == "Short name":
                        short_name = r.get("Value", "")
                    elif prop == "Indicator codes":
                        ind_code = re.sub(r"\s+", " ", r.get("Value", "")).strip()
        row_count, yr_min, yr_max, geos, missing_cells = 0, None, None, [], 0
        overlap_2017_2021 = 0
        if datas:
            df = pd.read_csv(datas[0])
            row_count = int(len(df))
            if "DIM_TIME" in df.columns:
                yr_min = int(df["DIM_TIME"].min())
                yr_max = int(df["DIM_TIME"].max())
                overlap_2017_2021 = int(df["DIM_TIME"].isin([2017, 2018, 2019, 2020, 2021]).sum())
            if "GEO_NAME_SHORT" in df.columns:
                geos = sorted(df["GEO_NAME_SHORT"].dropna().unique().tolist())
            missing_cells = int(df.isna().sum().sum())

        folder_name = d.name
        fid = folder_name.split("_")[0]
        if fid == "F8E084C":
            relevance = "Contextual Benchmark (Non-Measles Vaccine: DTP3)"
            include_recommendation = "Secondary Context Only"
        elif fid in ("217795A", "45CA7C8", "5C8435F", "B9C6C79", "2322814", "5F8A486", "FC5231F"):
            relevance = "Indirect Health-System / Child-Health Context (Non-Measles)"
            include_recommendation = "Background Context Only (Not Model Input)"
        else:
            relevance = "Out of Measles Scope (NCD / Violence / Environment / Other Infectious)"
            include_recommendation = "Exclude from Measles Modelling"

        records.append(
            {
                "folder_name": folder_name,
                "indicator_uuid": fid,
                "indicator_code": ind_code,
                "indicator_name": name,
                "short_name": short_name,
                "dataset_rows": row_count,
                "year_min": yr_min,
                "year_max": yr_max,
                "rows_in_2017_2021": overlap_2017_2021,
                "geo_coverage": "; ".join(geos),
                "missing_cells": missing_cells,
                "measles_relevance": relevance,
                "audit_recommendation": include_recommendation,
            }
        )
    df360 = pd.DataFrame(records)
    df360.to_csv(AUDIT_DIR / "sdg360_indonesia_audit.csv", index=False)
    summary = {
        "total_folders": int(len(df360)),
        "total_files": sum(1 for _ in base.rglob("*") if _.is_file()),
        "relevance_breakdown": df360["measles_relevance"].value_counts().to_dict(),
        "all_national_only": bool((df360["geo_coverage"] == "Indonesia").all()),
        "contains_measles_specific_indicator": False,
    }
    return df360, summary


def main() -> None:
    inv_df = build_inventory()
    pop_df, pop_summary = audit_population()
    idn_bb_df, wuenic_df, imm_summary = audit_immunization()
    kemkes_summary = audit_kemkes_pdfs(pop_df, wuenic_df)
    df360, s360_summary = audit_360_indonesia()

    full_summary = {
        "inventory": {
            "total_source_files": int(len(inv_df)),
            "by_domain": inv_df["domain"].value_counts().to_dict(),
        },
        "population": pop_summary,
        "immunization_global_wuenic": imm_summary,
        "kemkes_profil_kesehatan": kemkes_summary,
        "sdg360_indonesia": s360_summary,
    }
    with open(AUDIT_DIR / "audit_checks_summary.json", "w", encoding="utf-8") as f:
        json.dump(full_summary, f, indent=2, ensure_ascii=False)
    print("Stage 2 Data Audit pipeline completed successfully.")
    print(json.dumps(full_summary, indent=2, ensure_ascii=False)[:4000])


if __name__ == "__main__":
    main()
