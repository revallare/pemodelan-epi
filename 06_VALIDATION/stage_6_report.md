# Stage Report

**Tahap**: `STAGE 6 — VALIDATION AND SENSITIVITY ANALYSIS`  
**Proyek**: `MEASLES-MATHEMATICAL-MODELLING` — *Mathematical Modelling of Measles Transmission in Indonesia*  
**Tanggal**: 2026-12-22  
**Berkas Laporan**: `06_VALIDATION/stage_6_report.md`  
**Skrip Reprodusibel**: `06_VALIDATION/run_stage6.py`  
**Hasil & Figur**: `06_VALIDATION/stage6_summary.json`, `06_VALIDATION/*.csv`, `06_VALIDATION/figures/`

---

## 1. Objective

Melaksanakan validasi kuantitatif, evaluasi ketidakpastian dan identifiabilitas praktis (*practical identifiability*), serta analisis sensitivitas lokal dan global terhadap **Model M1 (Seasonal SIR)** (`DEC-012`, `DEC-013`) guna:
1. Menguji kemampuan generalisasi di luar sampel melalui *temporal holdout validation* (latih Jan 2017–Des 2018 $\to$ uji Jan 2019–Mar 2020) beserta cakupan interval prediksi 95%.
2. Memeriksa kecukupan struktur melalui diagnosis residual Pearson (ACF & uji Ljung-Box) dan uji sensitivitas terhadap penyensoran artefak Desember 2018 ($n=16$).
3. Mengukur ketidakpastian parameter ($\beta_0, \beta_1, \rho, \kappa, R_0, R_c$) dan kolinearitas antar-parameter melalui *parametric bootstrap* ($n=40$).
4. Mengidentifikasi parameter paling berpengaruh terhadap $R_c$ melalui indeks sensitivitas lokal ternormalisasi dan **LHS-PRCC** ($n=1.000$), serta memproyeksikan lintasan $R_c$ nasional menggunakan data cakupan WUENIC 2017–2025.

---

## 2. Materials and Sources

1. **Keluaran Stage 5 (`05_COMPUTATIONAL/results/`)**: `calibrated_parameters.csv`, `national_model_predictions.csv`, serta modul simulasi `models.py` dan estimasi `estimation.py`.
2. **Dataset Terproses (`02_DATA_AUDIT/processed_data/`)**: `measles_monthly_province_2017_2021.csv`, `population_province_2017_2026.csv`, dan `immunization_wuenic_national_2014_2025.csv`.
3. **Skrip Validasi**: `06_VALIDATION/run_stage6.py`.

---

## 3. Methods

1. **Validasi *Temporal Holdout* & Metrik Galat**: Model M1 dikalibrasi ulang pada sub-seri Jan 2017 – Des 2018 (23 observasi valid; Des 2018 disensor), lalu memprediksi 15 bulan ke depan (Jan 2019 – Mar 2020). Kinerja diukur dengan **RMSE**, **MAE**, **sMAPE**, dan **cakupan empiris 95% Prediction Interval (PI)** berbasis distribusi *Negative Binomial*.
2. **Diagnosis Residual**: Residual Pearson $r_k = (y_k - \mu_k)/\sqrt{\mu_k + \mu_k^2/\kappa}$ dievaluasi menggunakan autokorelasi lag-1 dan uji Ljung-Box (`statsmodels`).
3. ***Parametric Bootstrap* ($n = 40$)**: Membangkitkan 40 deret waktu sintetik dari distribusi *Negative Binomial* MLE M1, mengestimasi ulang seluruh 7 parameter pada setiap replikasi (`seed=123`), dan menghitung persentil 2,5%–97,5% serta matriks korelasi antar-parameter.
4. **Sensitivitas Lokal & Global (LHS-PRCC)**: Menghitung indeks sensitivitas lokal $\Upsilon_p^{R_c} = \frac{\partial R_c}{\partial p}\cdot\frac{p}{R_c}$ dan menjalankan 1.000 sampel *Latin Hypercube Sampling* (`seed=42`) dengan *Partial Rank Correlation Coefficient* (PRCC) terhadap $R_c$.

---

## 4. Results

### 4.1 Validasi *Temporal Holdout*, Diagnosis Residual, & Sensitivitas Des 2018

- **Kinerja *Out-of-Sample* (Jan 2019 – Mar 2020, 15 bulan)**:
  - Estimasi fase latih (2017–2018): $R_0 = 9{,}711$, $R_c = 1{,}794$.
  - Galat uji: **RMSE = `249,48`**, **MAE = `219,59`**, **sMAPE = `33,11%`**, dan **cakupan empiris 95% PI = `93,33%`** (14/15 bulan uji tercakup dalam interval prediksi).
- **Diagnosis Residual (Fit Penuh Pra-COVID)**:
  - $\text{ACF}(\text{lag}=1) = 0{,}1931$ (Ljung-Box $p(\text{lag}=1) = 0{,}2312$, tidak signifikan). Namun pada lag menengah, Ljung-Box signifikan ($p(\text{lag}=3) = 0{,}0095$; $p(\text{lag}=6) = 0{,}0128$), menandakan masih adanya struktur siklus multi-bulan yang belum sepenuhnya tertangkap oleh satu harmonik kosinus.
- **Sensitivitas Penyensoran Des 2018 ($n=16$)**:
  - Memasukkan Des 2018 tanpa penyensoran menurunkan parameter dispersi $\kappa$ hampir setengahnya (`8,481` $\to$ `4,193`, overdispersi buatan membesar) dan menggeser $\rho$ (`0,143` $\to$ `0,239`), sementara $R_0$ (`10,341` $\to$ `10,761`) dan $R_c$ (`1,910` $\to$ `1,988`) relatif stabil. Ini membenarkan keputusan `DEC-009` untuk menyensor titik artefak tersebut.

![Validasi Temporal Holdout dan Residual Pearson M1](file:///home/antigravity/revallare/pemodelan-epi/06_VALIDATION/figures/fig_stage6_holdout_residuals.png)

### 4.2 Ketidakpastian Parameter (*Parametric Bootstrap*) & Identifiabilitas

| Parameter | MLE (Stage 5) | Median Bootstrap | 95% CI Bootstrap | Catatan Identifiabilitas |
| :--- | :---: | :---: | :---: | :--- |
| $\beta_0$ (/hari) | 1,2930 | 1,3011 | `[1,0068 ; 1,6367]` | Teridentifikasi sedang (terkait $s_{\text{init\_mult}}$) |
| $\beta_1$ (amplitudo) | 0,0286 | 0,0281 | `[0,0153 ; 0,0456]` | Teridentifikasi jelas positif |
| $\rho$ (pengali obs.) | 0,1429 | 0,1407 | `[0,1101 ; 0,1793]` | Teridentifikasi cukup ketat (~11%–18%) |
| $\kappa$ (dispersi) | 8,4810 | 9,9460 | `[6,2918 ; 16,2506]` | Mengonfirmasi overdispersi sedang |
| $R_0$ Intrinsik | 10,3406 | 10,4056 | `[8,0517 ; 13,0899]` | Rentang konsisten dengan empiris LMIC |
| **$R_c$ Kontrol** | **1,9102** | **1,9222** | **`[1,4874 ; 2,4181]`** | **Signifikan > 1** pada seluruh 95% CI |

![Distribusi Bootstrap Rc dan Matriks Korelasi Identifiabilitas](file:///home/antigravity/revallare/pemodelan-epi/06_VALIDATION/figures/fig_stage6_bootstrap_identifiability.png)

### 4.3 Analisis Sensitivitas Lokal, LHS-PRCC, & Skenario WUENIC 2017–2025

- **Sensitivitas Lokal Ternormalisasi ($\Upsilon_p^{R_c}$)** & **LHS-PRCC ($n=1.000$, seluruh $p < 10^{-6}$)**:
  1. **`p1` (Cakupan MCV1)**: $\Upsilon = -4{,}047$, **$\text{PRCC} = -0,9593$** *(paling dominan)*.
  2. **`beta0` (Laju Transmisi)**: $\Upsilon = +1{,}000$, **$\text{PRCC} = +0,9142$**.
  3. **`gamma` (Laju Pemulihan)**: $\Upsilon = -0{,}9997$, **$\text{PRCC} = -0,8595$**.
  4. **`eps2` (Efikasi MCV2)**: $\Upsilon = -3{,}4129$, **$\text{PRCC} = -0,6988$**.
  5. **`p2` (Cakupan MCV2)**: $\Upsilon = -0{,}3663$, **$\text{PRCC} = -0,6187$**.
  6. **`eps1` (Efikasi MCV1)**: $\Upsilon = -1{,}0004$, **$\text{PRCC} = -0,4317$**.
- **Proyeksi $R_c$ Menggunakan WUENIC Aktual 2017–2025** (pada $R_0 = 10{,}34$):
  - **2017–2019 (Pra-pandemi)**: $R_c = 1{,}865\text{–}1{,}955$.
  - **2020–2021 (Penurunan pandemi)**: MCV1 turun ke `76%`$\to$`72%` dan MCV2 ke `60%`$\to$`53%`, mendorong **$R_c$ melonjak ke `3,113` (2020) dan `3,533` (2021)**.
  - **2022–2025 (Pemulihan parsial)**: $R_c = 1{,}608$ (2022), `2,497` (2023), `2,101` (2024), dan `2,143` (2025, MCV1 85% & MCV2 78%).

![LHS-PRCC dan Kontur Ambang Rc < 1 pada Skenario WUENIC 2017-2025](file:///home/antigravity/revallare/pemodelan-epi/06_VALIDATION/figures/fig_stage6_sensitivity_mcv_scenarios.png)

---

## 5. Interpretation

1. **Validitas Prediktif yang Terukur (Bukan Sekadar *Visual Fit*)**: Model M1 menunjukkan kinerja *out-of-sample* yang memadai (cakupan 95% PI sebesar `93,3%` dan `sMAPE 33,1%`), namun residual Ljung-Box lag 3–6 mengindikasikan bahwa dinamika bulanan riil mengandung variasi non-sinusoidal (mis. fluktuasi stokastik KLB lokal) yang tidak direduksi penuh oleh model deterministik.
2. **Ketangguhan $R_c > 1$ dan Risiko Resurgensi Pasca-Pandemi**: Seluruh interval kepercayaan 95% *bootstrap* menempatkan $R_c \in [1{,}49;\ 2{,}42]$ (jauh di atas 1). Lebih jauh, proyeksi skenario WUENIC menjelaskan secara kuantitatif mengapa Indonesia mengalami lonjakan KLB campak pada 2022 (`LIT-007`): penurunan cakupan 2020–2021 menggandakan $R_c$ efektif hingga `3,53`, dan hingga 2025 ($R_c \approx 2{,}14$) cakupan MCV1 (85%) dan MCV2 (78%) **masih belum cukup** untuk menembus garis ambang $R_c < 1$.
3. **Prioritas Intervensi dari LHS-PRCC**: Karena `p1 (MCV1)` memiliki PRCC terkuat (`-0,959`) sekaligus menjadi prasyarat kohort bagi `p2 (MCV2)` ($\text{PRCC} = -0,619$), menjaga MCV1 tetap tinggi ($\ge 95\%$) sambil menutup *dropout* MCV2 ($\ge 95\%$) adalah syarat mutlak mencapai eliminasi.

---

## 6. Limitations

1. **Autokorelasi Residual Lag 3–6**: Menunjukkan keterbatasan model ODE deterministik satu-harmonik dalam menangkap variabilitas KLB spasial yang teragregasi ke tingkat nasional.
2. **Asumsi $R_0$ Konstan pada Proyeksi Skenario 2020–2025**: Proyeksi $R_c$ tahun 2020–2025 mengasumsikan laju kontak dasar $\beta_0$ kembali ke tingkat pra-pandemi (mengabaikan penurunan mobilitas sementara selama PPKM 2020–2021).
3. **Ukuran Replika *Bootstrap* ($n=40$)**: Dipilih demi efisiensi komputasi; cukup untuk mengestimasi 95% CI persentil yang stabil untuk $R_c$ dan $\rho$, namun persentil ekstrem dapat lebih halus dengan $n \ge 200$.

---

## 7. Research Decisions Required

Sebelum menyetujui Stage 6 dan melangkah ke **Stage 7 — Discussion**, peneliti dimohon mengonfirmasi:
1. **Penerimaan Hasil Validasi & Analisis Sensitivitas Stage 6**: Apakah bukti *temporal holdout*, *parametric bootstrap*, sensitivitas Des 2018, dan LHS-PRCC + skenario WUENIC 2017–2025 diterima sebagai dasar interpretasi ilmiah pada Stage 7?
2. **Arah Pembahasan Stage 7**: Apakah peneliti menyetujui agar Stage 7 membandingkan temuan $R_0 \approx 10{,}4$ (`95% CI: 8,1–13,1`), $R_c \approx 1{,}92$ (`95% CI: 1,49–2,42`), dan $\rho \approx 0{,}14$ dengan studi Indonesia/LMIC dari Stage 1B (`LIT-001`–`LIT-003`, `LIT-007`, `LIT-009`, `LIT-025`, `LIT-040`) tanpa melebih-lebihkan klaim kausal?

---

## 8. Files Created or Modified

| Status | Jalur Berkas | Keterangan |
| :--- | :--- | :--- |
| **Dibuat** | `06_VALIDATION/run_stage6.py` | Skrip validasi holdout, residual, *bootstrap*, LHS-PRCC, dan skenario WUENIC 2017–2025. |
| **Dibuat** | `06_VALIDATION/stage6_summary.json`, `bootstrap_m1_samples.csv`, `lhs_prcc_results.csv`, `wuenic_2017_2025_rc_scenarios.csv` | Seluruh keluaran numerik Stage 6. |
| **Dibuat** | `06_VALIDATION/figures/fig_stage6_*.png` (3 berkas) | Figur holdout & residual, bootstrap & identifiabilitas, serta LHS-PRCC & kontur $R_c < 1$ (300 dpi). |
| **Dibuat** | `06_VALIDATION/stage_6_report.md` | Laporan Stage 6 lengkap (format 10 bagian baku). |
| **Dimodifikasi** | `05_COMPUTATIONAL/stage_5_report.md`, `approval_history.md`, `decisions.md`, `research_config.yaml`, `progress.md` | Mencatat persetujuan Stage 5 (`DEC-013`), penyelesaian Stage 6 $\to$ `PENDING APPROVAL`; Stage 7–8 tetap `LOCKED`. |

---

## 9. Recommendation for Next Stage

Apabila laporan Stage 6 disetujui (`APPROVE`), tahap berikutnya adalah **STAGE 7 — DISCUSSION (`07_DISCUSSION/`)** untuk menyintesis implikasi epidemiologis temuan Stage 3–6 terhadap literatur Stage 1B, membahas keterbatasan dan penjelasan alternatif secara kritis, serta merumuskan rekomendasi kebijakan berbasis bukti sebelum penyusunan manuskrip pada Stage 8.

---

## 10. Approval Status

**APPROVED**

*(Disetujui oleh peneliti pada 2026-12-22 [`DEC-014`] beserta perintah langsung untuk melanjutkan ke **Stage 7 — Discussion**.)*
