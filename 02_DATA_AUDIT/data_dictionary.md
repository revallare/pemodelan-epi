# Kamus Data (*Data Dictionary*) — Stage 2 Data Audit

Dokumen ini mencatat spesifikasi lengkap setiap berkas hasil ekstraksi audit di `02_DATA_AUDIT/processed_data/` beserta asal sumbernya di `00_SOURCE_DATA/` (yang dipertahankan 100% *read-only*).

## Ringkasan Berkas Terstruktur

| Berkas (`02_DATA_AUDIT/processed_data/`) | Baris | Kolom | Sel Kosong (`NaN`) | Resolusi Waktu | Resolusi Geografis | Sumber Asli |
| :--- | :---: | :---: | :---: | :--- | :--- | :--- |
| `immunization_bb4567b_indonesia_2000_2024.csv` | 25 | 12 | 0 | Tahunan (2000–2024) | Nasional Indonesia | Data360 CSV |
| `kemenkes_immunization_province_2017_2021.csv` | 175 | 14 | 32 | Tahunan (2017–2021) | Provinsi (34/38) + Nasional | Profil Kesehatan Indonesia 2017–2021 (5 PDF) |
| `measles_age_vaccination_province_2017_2021.csv` | 175 | 21 | 76 | Tahunan (2017–2021) | Provinsi (34/38) + Nasional | Profil Kesehatan Indonesia 2017–2021 (5 PDF) |
| `measles_annual_summary_province_2017_2021.csv` | 175 | 12 | 453 | Tahunan (2017–2021) | Provinsi (34/38) + Nasional | Profil Kesehatan Indonesia 2017–2021 (5 PDF) |
| `measles_monthly_cases_province_2017_2021.csv` | 175 | 22 | 5 | Bulanan (2017–2021) | Provinsi (34/38) + Nasional | Profil Kesehatan Indonesia 2017–2021 (5 PDF) |
| `measles_national_monthly_2017_2021.csv` | 60 | 6 | 0 | Bulanan (2017–2021) | Nasional Indonesia | Profil Kesehatan Indonesia 2017–2021 (5 PDF) |
| `measles_outbreak_lab_province_2017_2021.csv` | 175 | 23 | 0 | Tahunan (2017–2021) | Provinsi (34/38) + Nasional | Profil Kesehatan Indonesia 2017–2021 (5 PDF) |
| `population_provincial_2017_2026.csv` | 366 | 12 | 25 | Tahunan (2017–2026) | Provinsi (34/38) + Nasional | BPS CSV (10 berkas) |
| `wuenic_indonesia_mcv_2014_2025.csv` | 36 | 10 | 41 | Tahunan (2014–2025) | Nasional Indonesia | WUENIC PDF |

Rincian lengkap tingkat kolom (*column-level*) tersedia pada [`02_DATA_AUDIT/data_dictionary.csv`](data_dictionary.csv) (total 132 definisi variabel).

## Variabel Utama per Domain

### `immunization_bb4567b_indonesia_2000_2024.csv`

| Kolom | Tipe | Satuan | Hilang (`NaN`) | Definisi & Catatan Audit |
| :--- | :--- | :--- | :---: | :--- |
| `IND_ID` | `str` | see source unit | 0/25 | Faithfully preserved column 'IND_ID' from source. |
| `IND_CODE` | `str` | see source unit | 0/25 | Faithfully preserved column 'IND_CODE' from source. |
| `IND_UUID` | `str` | see source unit | 0/25 | Faithfully preserved column 'IND_UUID' from source. |
| `IND_PER_CODE` | `str` | see source unit | 0/25 | Faithfully preserved column 'IND_PER_CODE' from source. |
| `DIM_TIME` | `int64` | calendar year | 0/25 | Year 2000-2024 (identical to WUENIC MCV2 estimates for 2014-2024). |
| `DIM_TIME_TYPE` | `str` | see source unit | 0/25 | Faithfully preserved column 'DIM_TIME_TYPE' from source. |
| `DIM_GEO_CODE_M49` | `int64` | see source unit | 0/25 | Faithfully preserved column 'DIM_GEO_CODE_M49' from source. |
| `DIM_GEO_CODE_TYPE` | `str` | see source unit | 0/25 | Faithfully preserved column 'DIM_GEO_CODE_TYPE' from source. |
| `DIM_PUBLISH_STATE_CODE` | `str` | see source unit | 0/25 | Faithfully preserved column 'DIM_PUBLISH_STATE_CODE' from source. |
| `IND_NAME` | `str` | see source unit | 0/25 | Faithfully preserved column 'IND_NAME' from source. |
| `GEO_NAME_SHORT` | `str` | see source unit | 0/25 | Faithfully preserved column 'GEO_NAME_SHORT' from source. |
| `RATE_PER_100_N` | `float64` | percent (%) | 0/25 | MCV2 immunization coverage percentage (0.0% in 2000-2002 before MCV2 routine rollout in 2003). |

### `kemenkes_immunization_province_2017_2021.csv`

| Kolom | Tipe | Satuan | Hilang (`NaN`) | Definisi & Catatan Audit |
| :--- | :--- | :--- | :---: | :--- |
| `year` | `int64` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (year). |
| `source_file` | `str` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (source_file). |
| `province_standard` | `str` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (province_standard). |
| `geo_level` | `str` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (geo_level). |
| `surviving_infants_target` | `int64` | target infants (persons) | 0/175 | Target surviving infant population denominator used by Kemkes. |
| `mcv1_doses_administered` | `int64` | see source unit | 0/175 | Faithfully preserved column 'mcv1_doses_administered' from source. |
| `mcv1_coverage_pct` | `float64` | percent (%) | 0/175 | Routine administrative coverage of Campak/MR1 among infants; can exceed 100% due to denominator mismatch. |
| `dropout_dpt1_mcv1_pct` | `float64` | percentage points (%) | 0/175 | Dropout rate DPT-HB-Hib1 minus Campak/MR1; negative values occur when MCV1 > DPT1. |
| `baduta_target` | `int64` | see source unit | 0/175 | Faithfully preserved column 'baduta_target' from source. |
| `mcv2_doses_administered` | `int64` | see source unit | 0/175 | Faithfully preserved column 'mcv2_doses_administered' from source. |
| `mcv2_coverage_pct` | `float64` | percent (%) | 0/175 | Routine administrative coverage of Campak/MR2 among baduta (18-24m); 2018 Papua Barat=266.0% outlier. |
| `bias_class1_target` | `int64` | see source unit | 0/175 | Faithfully preserved column 'bias_class1_target' from source. |
| `bias_mcv_doses` | `float64` | see source unit | 16/175 | Faithfully preserved column 'bias_mcv_doses' from source. |
| `bias_mcv_coverage_pct` | `float64` | percent (%) | 16/175 | School-based BIAS Class 1 measles/MR coverage; 0 in 2017 Java (MR campaign) and NaN in 16 provinces 2018. |

### `measles_age_vaccination_province_2017_2021.csv`

| Kolom | Tipe | Satuan | Hilang (`NaN`) | Definisi & Catatan Audit |
| :--- | :--- | :--- | :---: | :--- |
| `year` | `int64` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (year). |
| `source_file` | `str` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (source_file). |
| `source_page` | `int64` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (source_page). |
| `province_raw` | `str` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (province_raw). |
| `province_standard` | `str` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (province_standard). |
| `geo_level` | `str` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (geo_level). |
| `age_lt1_vax` | `int64` | vaccinated suspected cases (>=1 dose) | 0/175 | Suspected cases in age_lt1_vax stratum who received >=1 measles vaccine dose. |
| `age_lt1_total` | `int64` | reported suspected cases | 0/175 | Total suspected cases aged <1 year (and similarly 1_4, 5_9, 10_14, gt14). |
| `age_1_4_vax` | `int64` | vaccinated suspected cases (>=1 dose) | 0/175 | Suspected cases in age_1_4_vax stratum who received >=1 measles vaccine dose. |
| `age_1_4_total` | `int64` | reported suspected cases | 0/175 | Total suspected cases aged <1 year (and similarly 1_4, 5_9, 10_14, gt14). |
| `age_5_9_vax` | `int64` | vaccinated suspected cases (>=1 dose) | 0/175 | Suspected cases in age_5_9_vax stratum who received >=1 measles vaccine dose. |
| `age_5_9_total` | `int64` | reported suspected cases | 0/175 | Total suspected cases aged <1 year (and similarly 1_4, 5_9, 10_14, gt14). |
| `age_10_14_vax` | `int64` | vaccinated suspected cases (>=1 dose) | 0/175 | Suspected cases in age_10_14_vax stratum who received >=1 measles vaccine dose. |
| `age_10_14_total` | `int64` | reported suspected cases | 0/175 | Total suspected cases aged <1 year (and similarly 1_4, 5_9, 10_14, gt14). |
| `age_gt14_vax` | `int64` | vaccinated suspected cases (>=1 dose) | 0/175 | Suspected cases in age_gt14_vax stratum who received >=1 measles vaccine dose. |
| `age_gt14_total` | `int64` | reported suspected cases | 0/175 | Total suspected cases aged <1 year (and similarly 1_4, 5_9, 10_14, gt14). |
| `age_unknown_vax` | `float64` | vaccinated suspected cases (>=1 dose) | 35/175 | Suspected cases in age_unknown_vax stratum who received >=1 measles vaccine dose. |
| `age_unknown_total` | `float64` | reported suspected cases | 35/175 | Suspected cases with unknown age (column introduced in 2018; NaN in 2017). |
| `total_vaccinated` | `int64` | cases with >=1 MCV dose | 0/175 | Suspected cases who had received at least 1 dose of measles vaccine. |
| `total_cases` | `int64` | see source unit | 0/175 | Faithfully preserved column 'total_cases' from source. |
| `pct_vaccinated_pdf` | `float64` | percent (%) | 6/175 | Percentage of suspected cases vaccinated (>=1 dose); NaN where 0 cases (2018 Maluku Utara). |

### `measles_annual_summary_province_2017_2021.csv`

| Kolom | Tipe | Satuan | Hilang (`NaN`) | Definisi & Catatan Audit |
| :--- | :--- | :--- | :---: | :--- |
| `year` | `int64` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (year). |
| `source_file` | `str` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (source_file). |
| `source_page` | `int64` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (source_page). |
| `province_raw` | `str` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (province_raw). |
| `province_standard` | `str` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (province_standard). |
| `geo_level` | `str` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (geo_level). |
| `pdf_population` | `float64` | persons | 105/175 | Population denominator printed inside 2017 & 2018 PDFs; NaN in 2019-2021 because PD3I table omits population. |
| `suspected_cases_male` | `float64` | reported suspected cases | 70/175 | Male suspected measles cases (available 2019-2021 only). |
| `suspected_cases_female` | `float64` | reported suspected cases | 70/175 | Female suspected measles cases (available 2019-2021 only). |
| `suspected_cases_total` | `int64` | reported suspected cases | 0/175 | Total annual suspected measles cases; note 2018 Bali/Kalsel swap and 2021 +/-1 Jakarta/Papua Barat discrepancy vs monthly table. |
| `ir_per_100k_pdf` | `float64` | cases per 100,000 population | 103/175 | Reported Incidence Rate per 100,000 population; blank (NaN) in 2021 appendix table. |
| `deaths_pdf` | `float64` | deaths | 105/175 | Reported suspected measles deaths (1 in 2017, 0 in 2018; omitted from PD3I table 2019-2021). |

### `measles_monthly_cases_province_2017_2021.csv`

| Kolom | Tipe | Satuan | Hilang (`NaN`) | Definisi & Catatan Audit |
| :--- | :--- | :--- | :---: | :--- |
| `year` | `int64` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (year). |
| `source_file` | `str` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (source_file). |
| `source_page` | `int64` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (source_page). |
| `province_no` | `float64` | string/integer | 5/175 | Standardized geographic/temporal/provenance key (province_no). |
| `province_raw` | `str` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (province_raw). |
| `province_standard` | `str` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (province_standard). |
| `geo_level` | `str` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (geo_level). |
| `jan` | `int64` | reported suspected cases | 0/175 | Suspected measles cases reported in January (similarly feb..dec for Feb-Dec). |
| `feb` | `int64` | reported suspected cases | 0/175 | Suspected measles cases reported in January (similarly feb..dec for Feb-Dec). |
| `mar` | `int64` | reported suspected cases | 0/175 | Suspected measles cases reported in January (similarly feb..dec for Feb-Dec). |
| `apr` | `int64` | reported suspected cases | 0/175 | Suspected measles cases reported in January (similarly feb..dec for Feb-Dec). |
| `may` | `int64` | reported suspected cases | 0/175 | Suspected measles cases reported in January (similarly feb..dec for Feb-Dec). |
| `jun` | `int64` | reported suspected cases | 0/175 | Suspected measles cases reported in January (similarly feb..dec for Feb-Dec). |
| `jul` | `int64` | reported suspected cases | 0/175 | Suspected measles cases reported in January (similarly feb..dec for Feb-Dec). |
| `aug` | `int64` | reported suspected cases | 0/175 | Suspected measles cases reported in January (similarly feb..dec for Feb-Dec). |
| `sep` | `int64` | reported suspected cases | 0/175 | Suspected measles cases reported in January (similarly feb..dec for Feb-Dec). |
| `oct` | `int64` | reported suspected cases | 0/175 | Suspected measles cases reported in January (similarly feb..dec for Feb-Dec). |
| `nov` | `int64` | reported suspected cases | 0/175 | Suspected measles cases reported in January (similarly feb..dec for Feb-Dec). |
| `dec` | `int64` | reported suspected cases | 0/175 | Suspected measles cases reported in January (similarly feb..dec for Feb-Dec). |
| `reported_total` | `int64` | reported suspected cases | 0/175 | Annual total printed in column Total of the monthly table. |
| `computed_month_sum` | `int64` | reported suspected cases | 0/175 | Programmatic sum of Jan..Dec columns for reconciliation. |
| `month_sum_diff` | `int64` | cases difference | 0/175 | reported_total - computed_month_sum (0 across all 175 rows). |

### `measles_national_monthly_2017_2021.csv`

| Kolom | Tipe | Satuan | Hilang (`NaN`) | Definisi & Catatan Audit |
| :--- | :--- | :--- | :---: | :--- |
| `year` | `int64` | calendar year | 0/60 | Reporting year (2017-2021). |
| `month` | `int64` | month index (1-12) | 0/60 | Calendar month index from 1 (January) to 12 (December). |
| `year_month` | `str` | YYYY-MM string | 0/60 | ISO year-month label (2017-01 to 2021-12). |
| `suspected_measles_cases` | `int64` | reported suspected cases (persons) | 0/60 | Clinically suspected measles cases (suspek campak) reported nationally per month; NOT exclusively lab-confirmed measles. |
| `source_file` | `str` | filename | 0/60 | Exact source PDF filename in 00_SOURCE_DATA/measles_cases/. |
| `source_page` | `int64` | 1-indexed PDF page | 0/60 | 1-indexed page number in the PDF where the monthly table resides. |

### `measles_outbreak_lab_province_2017_2021.csv`

| Kolom | Tipe | Satuan | Hilang (`NaN`) | Definisi & Catatan Audit |
| :--- | :--- | :--- | :---: | :--- |
| `year` | `int64` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (year). |
| `source_file` | `str` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (source_file). |
| `province_standard` | `str` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (province_standard). |
| `geo_level` | `str` | string/integer | 0/175 | Standardized geographic/temporal/provenance key (geo_level). |
| `klb_total_events` | `int64` | outbreak events (KLB) | 0/175 | Number of suspected measles outbreaks (>=5 suspected cases within 4 consecutive weeks, epidemiologically linked). |
| `klb_specimens_gt5` | `int64` | see source unit | 0/175 | Faithfully preserved column 'klb_specimens_gt5' from source. |
| `klb_full_investigation` | `int64` | see source unit | 0/175 | Faithfully preserved column 'klb_full_investigation' from source. |
| `klb_reported_central` | `int64` | see source unit | 0/175 | Faithfully preserved column 'klb_reported_central' from source. |
| `klb_total_cases` | `int64` | suspected cases in outbreaks | 0/175 | Suspected cases linked to KLB (caveat: 2018 printed 8,429 = total annual suspected cases). |
| `klb_deaths` | `int64` | see source unit | 0/175 | Faithfully preserved column 'klb_deaths' from source. |
| `lab_total_serum_samples` | `int64` | serum specimens | 0/175 | Total blood/serum samples tested from suspected measles outbreaks. |
| `lab_measles_freq` | `int64` | see source unit | 0/175 | Faithfully preserved column 'lab_measles_freq' from source. |
| `lab_measles_cases` | `int64` | lab-confirmed measles cases in KLB | 0/175 | Outbreak cases lab-confirmed positive for measles IgM. |
| `lab_rubella_freq` | `int64` | see source unit | 0/175 | Faithfully preserved column 'lab_rubella_freq' from source. |
| `lab_rubella_cases` | `int64` | lab-confirmed rubella cases in KLB | 0/175 | Outbreak suspected-measles cases lab-confirmed positive for rubella. |
| `lab_mixed_freq` | `int64` | see source unit | 0/175 | Faithfully preserved column 'lab_mixed_freq' from source. |
| `lab_mixed_cases` | `int64` | see source unit | 0/175 | Faithfully preserved column 'lab_mixed_cases' from source. |
| `lab_negative_freq` | `int64` | see source unit | 0/175 | Faithfully preserved column 'lab_negative_freq' from source. |
| `lab_negative_cases` | `int64` | see source unit | 0/175 | Faithfully preserved column 'lab_negative_cases' from source. |
| `lab_pending_freq` | `int64` | see source unit | 0/175 | Faithfully preserved column 'lab_pending_freq' from source. |
| `lab_pending_cases` | `int64` | see source unit | 0/175 | Faithfully preserved column 'lab_pending_cases' from source. |
| `lab_no_specimen_freq` | `int64` | see source unit | 0/175 | Faithfully preserved column 'lab_no_specimen_freq' from source. |
| `lab_no_specimen_cases` | `int64` | see source unit | 0/175 | Faithfully preserved column 'lab_no_specimen_cases' from source. |

### `population_provincial_2017_2026.csv`

| Kolom | Tipe | Satuan | Hilang (`NaN`) | Definisi & Catatan Audit |
| :--- | :--- | :--- | :---: | :--- |
| `year` | `int64` | string/integer | 0/366 | Standardized geographic/temporal/provenance key (year). |
| `source_file` | `str` | string/integer | 0/366 | Standardized geographic/temporal/provenance key (source_file). |
| `province_raw` | `str` | string/integer | 0/366 | Standardized geographic/temporal/provenance key (province_raw). |
| `province_standard` | `str` | string/integer | 0/366 | Standardized geographic/temporal/provenance key (province_standard). |
| `geo_level` | `str` | string/integer | 0/366 | Standardized geographic/temporal/provenance key (geo_level). |
| `population_thousand` | `float64` | thousand persons | 4/366 | Official BPS population in thousands; 2017-2019 SUPAS/SP2010-based, 2020-2026 SP2020-based; NaN for 4 new Papua provinces in 2023. |
| `population_persons_derived` | `float64` | persons | 4/366 | Explicit unit conversion to persons for incidence rate verification. |
| `population_growth_rate_pct` | `float64` | percent per year (%) | 5/366 | Annual population growth rate; NaN for Kalimantan Utara in 2020 and 4 new Papua provinces in 2023. |
| `pct_of_total_population` | `float64` | see source unit | 4/366 | Faithfully preserved column 'pct_of_total_population' from source. |
| `population_density_per_km2` | `float64` | see source unit | 4/366 | Faithfully preserved column 'population_density_per_km2' from source. |
| `population_sex_ratio` | `float64` | see source unit | 4/366 | Faithfully preserved column 'population_sex_ratio' from source. |
| `raw_population_str` | `str` | see source unit | 0/366 | Faithfully preserved column 'raw_population_str' from source. |

### `wuenic_indonesia_mcv_2014_2025.csv`

| Kolom | Tipe | Satuan | Hilang (`NaN`) | Definisi & Catatan Audit |
| :--- | :--- | :--- | :---: | :--- |
| `year` | `int64` | string/integer | 0/36 | Standardized geographic/temporal/provenance key (year). |
| `antigen` | `str` | vaccine antigen code | 0/36 | MCV1 (1st dose measles), RCV1 (1st dose rubella), or MCV2 (2nd dose measles). |
| `wuenic_estimate_pct` | `float64` | percent (%) | 3/36 | WHO/UNICEF calibrated coverage estimate (excludes SIA/mass campaigns). |
| `wuenic_goc_dots` | `int64` | grade of confidence (1-3 dots) | 0/36 | 1=low empirical support/challenged, 2=moderate, 3=high (R+, D+, S+). |
| `wuenic_goc_raw` | `str` | see source unit | 0/36 | Faithfully preserved column 'wuenic_goc_raw' from source. |
| `official_reported_pct` | `float64` | percent (%) | 7/36 | Official coverage reported by national authorities to WHO/UNICEF. |
| `administrative_reported_pct` | `float64` | percent (%) | 3/36 | Unadjusted administrative coverage reported to WHO/UNICEF (103% in 2022 MCV1). |
| `survey_reported_pct` | `float64` | percent (%) | 28/36 | Coverage from supporting household surveys (Riskesdas/IDHS/Susenas); NaN where unavailable. |
| `survey_raw` | `str` | see source unit | 0/36 | Faithfully preserved column 'survey_raw' from source. |
| `source_pdf_page` | `int64` | see source unit | 0/36 | Faithfully preserved column 'source_pdf_page' from source. |
