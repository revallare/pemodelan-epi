"""
Stage 3 — Reproducible Extraction & Standardization of Processed Datasets
Project: MEASLES-MATHEMATICAL-MODELLING
Decisions: DEC-006, DEC-007, DEC-008, DEC-009

Reads ONLY from 00_SOURCE_DATA/ (read-only) and writes standardized,
audit-verified CSVs to 02_DATA_AUDIT/processed_data/.
"""

import os
import re
from pathlib import Path
import pandas as pd
import pdfplumber

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "00_SOURCE_DATA"
OUT = ROOT / "02_DATA_AUDIT" / "processed_data"
OUT.mkdir(parents=True, exist_ok=True)

# Canonical 34-province names (2017-2022) and 38-province names (2023-2026)
PROVINCE_ALIASES = {
    "Aceh": "Aceh",
    "Sumatera Utara": "Sumatera Utara",
    "Sumatera Barat": "Sumatera Barat",
    "Riau": "Riau",
    "Jambi": "Jambi",
    "Sumatera Selatan": "Sumatera Selatan",
    "Bengkulu": "Bengkulu",
    "Lampung": "Lampung",
    "Kep. Bangka Belitung": "Kepulauan Bangka Belitung",
    "Kepulauan Bangka Belitung": "Kepulauan Bangka Belitung",
    "Kep. Riau": "Kepulauan Riau",
    "Kepulauan Riau": "Kepulauan Riau",
    "DKI Jakarta": "DKI Jakarta",
    "Jakarta": "DKI Jakarta",
    "Jawa Barat": "Jawa Barat",
    "Jawa Tengah": "Jawa Tengah",
    "DI Yogyakarta": "DI Yogyakarta",
    "D.I. Yogyakarta": "DI Yogyakarta",
    "D I Yogyakarta": "DI Yogyakarta",
    "Jawa Timur": "Jawa Timur",
    "Banten": "Banten",
    "Bali": "Bali",
    "Nusa Tenggara Barat": "Nusa Tenggara Barat",
    "Nusa Tenggara Timur": "Nusa Tenggara Timur",
    "Kalimantan Barat": "Kalimantan Barat",
    "Kalimantan Tengah": "Kalimantan Tengah",
    "Kalimantan Selatan": "Kalimantan Selatan",
    "Kalimantan Timur": "Kalimantan Timur",
    "Kalimantan Utara": "Kalimantan Utara",
    "Sulawesi Utara": "Sulawesi Utara",
    "Sulawesi Tengah": "Sulawesi Tengah",
    "Sulawesi Selatan": "Sulawesi Selatan",
    "Sulawesi Tenggara": "Sulawesi Tenggara",
    "Gorontalo": "Gorontalo",
    "Sulawesi Barat": "Sulawesi Barat",
    "Maluku": "Maluku",
    "Maluku Utara": "Maluku Utara",
    "Papua Barat": "Papua Barat",
    "Papua Barat Daya": "Papua Barat Daya",
    "Papua": "Papua",
    "Papua Selatan": "Papua Selatan",
    "Papua Tengah": "Papua Tengah",
    "Papua Pegunungan": "Papua Pegunungan",
    "Indonesia": "Indonesia",
}

MONTHS = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Ags", "Sep", "Okt", "Nov", "Des"]


def canon_prov(name: str) -> str:
    s = re.sub(r"\s+", " ", name.strip())
    if s in PROVINCE_ALIASES:
        return PROVINCE_ALIASES[s]
    raise ValueError(f"Unrecognized province name: {name!r}")


def parse_int_id(val: str) -> int:
    # Indonesian thousands separator is '.'
    s = val.strip().replace(".", "").replace(",", "")
    if s in {"-", "", "..."}:
        return 0
    return int(s)


def extract_population() -> pd.DataFrame:
    """Extract and clean BPS 2017-2026 provincial & national population CSVs."""
    pop_dir = SRC / "population"
    rows = []
    for yr in range(2017, 2027):
        matches = list(pop_dir.glob(f"*{yr}.csv"))
        assert len(matches) == 1, f"Expected 1 CSV for {yr}, got {matches}"
        df_raw = pd.read_csv(matches[0], dtype=str)
        census_regime = "SP2010_proj" if yr <= 2019 else ("SP2020_census" if yr == 2020 else "SP2020_proj")
        for _, r in df_raw.iterrows():
            prov_raw = str(r["Provinsi"]).strip()
            if not prov_raw or prov_raw.lower() in {"nan", "keterangan"} or "<" in prov_raw or prov_raw.startswith("kabupaten/"):
                continue
            prov = canon_prov(prov_raw)
            pop_k_raw = str(r["Population (Thousand)"]).strip()
            is_missing = pop_k_raw in {"...", "-", "", "nan"}

            def to_float(x):
                sx = re.sub(r"\s*\(\*+\)\s*", "", str(x).strip())
                if sx in {"...", "-", "", "nan"}:
                    return float("nan")
                return float(sx)

            rows.append({
                "year": yr,
                "province": prov,
                "is_national": prov == "Indonesia",
                "population_thousand": to_float(pop_k_raw),
                "population": to_float(pop_k_raw) * 1000.0 if not is_missing else float("nan"),
                "growth_rate_pct": to_float(r["Population Growth Rate"]),
                "pct_total_pop": to_float(r["Percentage of Total Population"]),
                "density_per_km2": to_float(r["Population Density per sq.km (Km2)"]),
                "sex_ratio": to_float(r["Population Sex Ratio"]),
                "census_regime": census_regime,
                "quality_flag": "MISSING_NEW_PAPUA_PROVINCE" if is_missing else "OK",
            })
            if prov == "Indonesia":
                break

    df = pd.DataFrame(rows)
    out_path = OUT / "population_province_2017_2026.csv"
    df.to_csv(out_path, index=False)
    print(f"[OK] Saved {out_path.name}: {len(df)} rows")
    return df


def extract_wuenic_national() -> pd.DataFrame:
    """Extract national MCV1 & MCV2 from wuenic_idn.pdf (2014-2025) and cross-check BB4567B_ALL_LATEST.csv."""
    bb = pd.read_csv(SRC / "immunization" / "BB4567B_ALL_LATEST.csv")
    bb_idn = bb[(bb["DIM_GEO_CODE_M49"] == 360) & (bb["DIM_TIME"] >= 2014)].set_index("DIM_TIME")["RATE_PER_100_N"]

    with pdfplumber.open(SRC / "immunization" / "wuenic_idn.pdf") as pdf:
        t_mcv1 = pdf.pages[20].extract_tables()[0]  # p.21
        t_mcv2 = pdf.pages[23].extract_tables()[0]  # p.24

    years = [int(y) for y in t_mcv1[0][1:]]
    assert years == [int(y) for y in t_mcv2[0][1:]]

    def row_dict(tbl, label):
        for r in tbl:
            if r[0].replace(" ", "") == label.replace(" ", ""):
                return {int(y): v for y, v in zip(years, r[1:])}
        raise KeyError(label)

    mcv1_est = row_dict(t_mcv1, "Estimate")
    mcv1_goc = row_dict(t_mcv1, "EstimateGoC")
    mcv1_off = row_dict(t_mcv1, "Official")
    mcv1_adm = row_dict(t_mcv1, "Administrative")
    mcv1_srv = row_dict(t_mcv1, "Survey")

    mcv2_est = row_dict(t_mcv2, "Estimate")
    mcv2_goc = row_dict(t_mcv2, "EstimateGoC")
    mcv2_off = row_dict(t_mcv2, "Official")
    mcv2_adm = row_dict(t_mcv2, "Administrative")
    mcv2_srv = row_dict(t_mcv2, "Survey")

    def parse_num(v):
        v = str(v).strip()
        if v in {"-", "*", ""}:
            return float("nan")
        return float(v)

    rows = []
    for yr in years:
        m2_w = parse_num(mcv2_est[yr])
        m2_bb = float(bb_idn.loc[yr]) if yr in bb_idn.index else float("nan")
        if yr <= 2024:
            assert m2_w == m2_bb, f"Mismatch MCV2 {yr}: {m2_w} vs {m2_bb}"
        rows.append({
            "year": yr,
            "mcv1_wuenic_pct": parse_num(mcv1_est[yr]),
            "mcv1_goc": mcv1_goc[yr],
            "mcv1_official_pct": parse_num(mcv1_off[yr]),
            "mcv1_admin_pct": parse_num(mcv1_adm[yr]),
            "mcv1_survey_pct": parse_num(mcv1_srv[yr]),
            "mcv2_wuenic_pct": m2_w,
            "mcv2_bb4567b_pct": m2_bb,
            "mcv2_goc": mcv2_goc[yr],
            "mcv2_official_pct": parse_num(mcv2_off[yr]),
            "mcv2_admin_pct": parse_num(mcv2_adm[yr]),
            "mcv2_survey_pct": parse_num(mcv2_srv[yr]),
            "mcv1_mcv2_gap_wuenic_pp": parse_num(mcv1_est[yr]) - m2_w,
        })

    df = pd.DataFrame(rows)
    out_path = OUT / "immunization_wuenic_national_2014_2025.csv"
    df.to_csv(out_path, index=False)
    print(f"[OK] Saved {out_path.name}: {len(df)} rows")
    return df


def extract_measles_monthly() -> pd.DataFrame:
    """Extract 60-month x 34-province suspected measles cases (2017-2021) with strict sum verification."""
    specs = [
        (2017, SRC / "measles_cases" / "Profil-Kesehatan-Indonesia-2017.pdf", 457),
        (2018, SRC / "measles_cases" / "profil-kesehatan-indonesia-2018.pdf", 510),
        (2019, SRC / "measles_cases" / "Profil-Kesehatan-Indonesia-2019.pdf", 445),
        (2020, SRC / "measles_cases" / "Profil-Kesehatan-Indonesia-2020.pdf", 445),
        (2021, SRC / "measles_cases" / "Profil-Kesehatan-Indonesia-2021.pdf", 495),
    ]

    long_rows = []
    for yr, path, pg in specs:
        with pdfplumber.open(path) as pdf:
            text = pdf.pages[pg - 1].extract_text() or ""

        prov_rows = []
        nat_row = None
        for line in text.splitlines():
            line = line.strip()
            m_prov = re.match(r"^(\d{1,2})\s+(.+?)\s+((?:[\d\.]+\s+){12}[\d\.]+)$", line)
            m_nat = re.match(r"^Indonesia\s+((?:[\d\.]+\s+){12}[\d\.]+)$", line)
            if m_prov:
                no = int(m_prov.group(1))
                prov = canon_prov(m_prov.group(2))
                nums = [parse_int_id(x) for x in m_prov.group(3).split()]
                assert len(nums) == 13, f"Expected 13 nums in {yr} {prov}, got {nums}"
                assert sum(nums[:12]) == nums[12], f"Row sum mismatch {yr} {prov}: {sum(nums[:12])} != {nums[12]}"
                prov_rows.append((no, prov, nums))
            elif m_nat:
                nums = [parse_int_id(x) for x in m_nat.group(1).split()]
                assert len(nums) == 13
                assert sum(nums[:12]) == nums[12]
                nat_row = nums

        assert len(prov_rows) == 34, f"Expected 34 provinces in {yr}, got {len(prov_rows)}"
        assert nat_row is not None, f"Missing Indonesia row in {yr}"

        # Verify column sums across 34 provinces equal Indonesia row
        for m_idx in range(13):
            col_sum = sum(r[2][m_idx] for r in prov_rows)
            assert col_sum == nat_row[m_idx], f"Col sum mismatch {yr} idx {m_idx}: {col_sum} != {nat_row[m_idx]}"

        for no, prov, nums in prov_rows:
            annual_total = nums[12]
            for m_idx, m_name in enumerate(MONTHS, start=1):
                cases = nums[m_idx - 1]
                flags = []
                if yr == 2018 and m_idx == 12:
                    flags.append("DEC_2018_RIGHT_TRUNCATION")
                if yr == 2017 and annual_total == 0:
                    flags.append("PROV_ZERO_REPORT_2017")
                if (yr == 2020 and m_idx >= 4) or (yr == 2021):
                    flags.append("COVID_SURVEILLANCE_DISRUPTION")
                if yr == 2021 and prov == "DKI Jakarta":
                    flags.append("JAKARTA_2021_DISCREPANCY_488_VS_489")

                long_rows.append({
                    "year": yr,
                    "month": m_idx,
                    "month_name": m_name,
                    "date": f"{yr}-{m_idx:02d}-01",
                    "province_no": no,
                    "province": prov,
                    "suspected_cases": cases,
                    "regime": "PRE_COVID" if (yr < 2020 or (yr == 2020 and m_idx <= 3)) else "COVID_DISRUPTION",
                    "quality_flag": ";".join(flags) if flags else "OK",
                })

    df = pd.DataFrame(long_rows)
    out_path = OUT / "measles_monthly_province_2017_2021.csv"
    df.to_csv(out_path, index=False)
    print(f"[OK] Saved {out_path.name}: {len(df)} rows (verified 100% row & column sums)")
    return df


def parse_float_id(val: str) -> float:
    s = val.strip().rstrip("*").replace(".", "").replace(",", ".")
    if s in {"-", "", "...", "TAD"}:
        return float("nan")
    return float(s)


def extract_immunization_admin_province() -> pd.DataFrame:
    """Extract provincial MCV1 (bayi) and MCV2 (baduta) administrative coverage (2017-2021)."""
    mcv1_specs = [
        (2017, SRC / "measles_cases" / "Profil-Kesehatan-Indonesia-2017.pdf", 414, "legacy_18"),
        (2018, SRC / "measles_cases" / "profil-kesehatan-indonesia-2018.pdf", 467, "legacy_18"),
        (2019, SRC / "measles_cases" / "Profil-Kesehatan-Indonesia-2019.pdf", 406, "lp_27"),
        (2020, SRC / "measles_cases" / "Profil-Kesehatan-Indonesia-2020.pdf", 403, "lp_27"),
        (2021, SRC / "measles_cases" / "Profil-Kesehatan-Indonesia-2021.pdf", 451, "lp_27"),
    ]
    mcv2_specs = [
        (2017, SRC / "measles_cases" / "Profil-Kesehatan-Indonesia-2017.pdf", 418, "legacy_5"),
        (2018, SRC / "measles_cases" / "profil-kesehatan-indonesia-2018.pdf", 471, "legacy_5"),
        (2019, SRC / "measles_cases" / "Profil-Kesehatan-Indonesia-2019.pdf", 409, "lp_15"),
        (2020, SRC / "measles_cases" / "Profil-Kesehatan-Indonesia-2020.pdf", 406, "lp_15"),
        (2021, SRC / "measles_cases" / "Profil-Kesehatan-Indonesia-2021.pdf", 454, "lp_15"),
    ]

    def parse_table_rows(path, pg, expected_len):
        with pdfplumber.open(path) as pdf:
            text = pdf.pages[pg - 1].extract_text() or ""
        tok_pat = r"(?:[\d\.,\-]+\**|TAD)"
        out = {}
        for line in text.splitlines():
            line = line.strip()
            m_prov = re.match(rf"^(\d{{1,2}})\s+(.+?)\s+((?:{tok_pat}\s+){{{expected_len - 1}}}{tok_pat})$", line)
            m_nat = re.match(rf"^Indonesia\s+((?:{tok_pat}\s+){{{expected_len - 1}}}{tok_pat})$", line)
            if m_prov:
                prov = canon_prov(m_prov.group(2))
                out[prov] = m_prov.group(3).split()
            elif m_nat:
                out["Indonesia"] = m_nat.group(1).split()
        assert len(out) == 35, f"Expected 35 rows (34 prov + Indonesia) on p.{pg} of {path.name}, got {len(out)}"
        return out

    records = {}
    for yr, path, pg, mode in mcv1_specs:
        n_tok = 18 if mode == "legacy_18" else 27
        tbl = parse_table_rows(path, pg, n_tok)
        for prov, toks in tbl.items():
            if mode == "legacy_18":
                target, doses, pct = parse_int_id(toks[1]), parse_int_id(toks[12]), parse_float_id(toks[13])
            else:
                target, doses, pct = parse_int_id(toks[2]), parse_int_id(toks[19]), parse_float_id(toks[20])
            records[(yr, prov)] = {
                "year": yr,
                "province": prov,
                "is_national": prov == "Indonesia",
                "mcv1_target_infant": target,
                "mcv1_doses_infant": doses,
                "mcv1_admin_pct": pct,
            }

    for yr, path, pg, mode in mcv2_specs:
        n_tok = 5 if mode == "legacy_5" else 15
        tbl = parse_table_rows(path, pg, n_tok)
        for prov, toks in tbl.items():
            if mode == "legacy_5":
                target, doses, pct = parse_int_id(toks[0]), parse_int_id(toks[3]), parse_float_id(toks[4])
            else:
                target, doses, pct = parse_int_id(toks[2]), parse_int_id(toks[-2]), parse_float_id(toks[-1])
            rec = records[(yr, prov)]
            rec["mcv2_target_baduta"] = target
            rec["mcv2_doses_baduta"] = doses
            rec["mcv2_admin_pct"] = pct
            rec["mcv1_mcv2_gap_admin_pp"] = round(rec["mcv1_admin_pct"] - pct, 2)
            rec["quality_flag"] = "ADMIN_OVER_100" if (rec["mcv1_admin_pct"] > 100 or pct > 100) else "OK"

    df = pd.DataFrame(records.values()).sort_values(["year", "is_national", "province"]).reset_index(drop=True)
    out_path = OUT / "immunization_admin_province_2017_2021.csv"
    df.to_csv(out_path, index=False)
    print(f"[OK] Saved {out_path.name}: {len(df)} rows")
    return df


def extract_measles_annual_summary(df_monthly: pd.DataFrame, df_pop: pd.DataFrame) -> pd.DataFrame:
    """Build national annual summary (2017-2021) with BPS-recalculated IR and KLB/lab confirmation."""
    # National KLB & Lab confirmation verified from Lampiran 6.25-6.26 (2017), 6.26-6.27 (2018), 62.e-62.f (2019-2021)
    klb_lab_specs = [
        (2017, 5.77, 1173, 555, 2106),
        (2018, 3.18, 296, 350, 704),
        (2019, 3.29, 54, 27, 184),
        (2020, 1.25, 5, 11, 51),
        (2021, 0.48, 4, 58, 73),
    ]
    nat_cases = df_monthly.groupby("year")["suspected_cases"].sum().to_dict()
    zero_provs = (
        df_monthly.groupby(["year", "province"])["suspected_cases"]
        .sum()
        .reset_index()
        .query("suspected_cases == 0")
        .groupby("year")["province"]
        .count()
        .to_dict()
    )
    pop_nat = df_pop[df_pop["is_national"]].set_index("year")["population"].to_dict()

    rows = []
    for yr, ir_rep, lab_measles, lab_rubella, lab_total in klb_lab_specs:
        cases = int(nat_cases[yr])
        pop = float(pop_nat[yr])
        ir_bps = (cases / pop) * 100_000.0
        rows.append({
            "year": yr,
            "suspected_cases_total": cases,
            "population_bps": pop,
            "ir_reported_kemenkes_per_100k": ir_rep,
            "ir_recalculated_bps_per_100k": round(ir_bps, 3),
            "provinces_zero_cases": int(zero_provs.get(yr, 0)),
            "klb_lab_measles_pos": lab_measles,
            "klb_lab_rubella_pos": lab_rubella,
            "klb_lab_serum_total": lab_total,
            "klb_measles_pos_pct": round(100.0 * lab_measles / lab_total, 2),
            "klb_rubella_pos_pct": round(100.0 * lab_rubella / lab_total, 2),
            "quality_flag": "IR_DISCREPANCY_2021" if yr == 2021 else ("RIGHT_TRUNCATION_DEC_2018" if yr == 2018 else "OK"),
        })

    df = pd.DataFrame(rows)
    out_path = OUT / "measles_annual_summary_2017_2021.csv"
    df.to_csv(out_path, index=False)
    print(f"[OK] Saved {out_path.name}: {len(df)} rows")
    return df


if __name__ == "__main__":
    df_pop = extract_population()
    extract_wuenic_national()
    df_monthly = extract_measles_monthly()
    extract_immunization_admin_province()
    extract_measles_annual_summary(df_monthly, df_pop)
