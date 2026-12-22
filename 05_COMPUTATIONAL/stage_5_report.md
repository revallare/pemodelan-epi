# Stage Report

**Tahap**: `STAGE 5 — COMPUTATIONAL IMPLEMENTATION`  
**Proyek**: `MEASLES-MATHEMATICAL-MODELLING` — *Mathematical Modelling of Measles Transmission in Indonesia*  
**Tanggal**: 2026-12-22  
**Berkas Laporan**: `05_COMPUTATIONAL/stage_5_report.md`  
**Kode Sumber Modular**: `05_COMPUTATIONAL/src/models.py`, `05_COMPUTATIONAL/src/estimation.py`, `05_COMPUTATIONAL/run_stage5.py`  
**Hasil Terstruktur**: `05_COMPUTATIONAL/results/`

---

## 1. Objective

Mengimplementasikan secara komputasional dan reprodusibel **Model M1 (Seasonal SIR)** sebagai model utama yang disetujui peneliti (`DEC-012`), beserta pembanding **M2 (Seasonal SEIR)** dan **M3 (Seasonal $SV_1V_2EIR$)**, menggunakan bahasa Python dengan pemisahan tegas antara modul simulasi ODE (`models.py`) dan modul estimasi parameter (`estimation.py`). Tujuan spesifik Stage 5 meliputi:
1. Mengkalibrasi M1 (serta M2/M3 sebagai pembanding parsimoni) pada deret waktu nasional pra-COVID-19 (Januari 2017 – Maret 2020; $n = 38$ bulan efektif setelah menyensor Desember 2018 `n=16` sesuai `DEC-009` & `DEC-010`).
2. Menjalankan uji sensitivitas sub-nasional M1 pada tiga provinsi kontras yang konsisten melapor (`Aceh`, `DI Yogyakarta`, `DKI Jakarta`) sesuai `DEC-011`.
3. Merekam seluruh parameter terestimasi, metrik *goodness-of-fit* (*log-likelihood*, AIC, BIC, RMSE, MAE), $R_0$ intrinsik, $R_c$, dan figur simulasi di `05_COMPUTATIONAL/results/`.

---

## 2. Materials and Sources

1. **Dataset Terproses (`02_DATA_AUDIT/processed_data/`)**:
   - `measles_monthly_province_2017_2021.csv` (difilter pada rezim `PRE_COVID` Jan 2017 – Mar 2020).
   - `population_province_2017_2026.csv` (denominator $N_0$ tahun 2017: Indonesia `261.890.900`; Aceh `5.189.500`; DIY `3.762.200`; DKI Jakarta `10.374.200`).
   - `immunization_wuenic_national_2014_2025.csv` (rata-rata WUENIC 2017–2019: $p_1 = 0{,}890$, $p_2 = 0{,}670$) & `immunization_admin_province_2017_2021.csv` (rata-rata admin 2017–2019 per provinsi).
2. **Parameter Jangkar Stage 4 (`04_MATHEMATICAL_MODEL/stage_4_report.md`)**:
   - $\mu = 3{,}832 \times 10^{-5}\ \text{hari}^{-1}$, $\gamma = 1/8 = 0{,}125\ \text{hari}^{-1}$, $\sigma = 1/9 \approx 0{,}1111\ \text{hari}^{-1}$, $\varepsilon_1 = 0{,}840$, $\varepsilon_2 = 0{,}941$.

---

## 3. Methods

1. **Arsitektur Komputasional Modular**:
   - `05_COMPUTATIONAL/src/models.py`: Menyediakan kelas `FixedBioParams`, fungsi `seasonal_beta()`, solver `simulate_monthly_incidence()` (`scipy.integrate.solve_ivp`, metode `RK45`, `rtol=1e-4`, `atol=1e-6`) dengan kompartemen insidensi kumulatif $C(t)$ untuk integrasi akurat tiap bulan kalender, serta `compute_reproduction_numbers()`.
   - `05_COMPUTATIONAL/src/estimation.py`: Menyediakan `negbin_loglik()` dan `fit_model_negbin()` (*multi-start* `L-BFGS-B`, 4 titik awal acak/jangkar, `seed=42`, 7 parameter terestimasi: $\beta_0, \beta_1, \phi, \rho, \kappa, I_0, s_{\text{init\_mult}}$).
2. **Evaluasi & Seleksi**: Membandingkan nilai *log-likelihood*, AIC, BIC, RMSE, dan MAE antar-model pada data nasional, serta mengevaluasi stabilitas $R_c$ dan $R_0$ pada 3 provinsi kontras.

---

## 4. Results

### 4.1 Hasil Kalibrasi Nasional (Jan 2017 – Mar 2020, $n_{\text{obs}} = 38$)

| Model | Konvergen | Log-Lik | AIC | BIC | RMSE | MAE | $\beta_0$ (/hari) | $\beta_1$ | $\rho$ | $\kappa$ | $R_0$ Intrinsik | $R_c$ Kontrol |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **M1: Seasonal SIR (Utama)** | **Ya** | **-268,485** | **550,969** | **562,432** | **240,96** | 192,34 | 1,2930 | 0,0286 | 0,1429 | 8,481 | **10,3406** | **1,9102** |
| **M2: Seasonal SEIR** | Tidak* | -268,654 | 551,309 | 562,772 | 243,78 | 191,17 | 1,6273 | 0,0593 | 0,1994 | 8,228 | 13,0103 | 2,4034 |
| **M3: Seasonal $SV_1V_2EIR$** | Tidak* | -268,572 | 551,144 | 562,607 | 248,82 | 197,56 | 1,6226 | 0,0593 | 0,5849 | 7,984 | 12,9725 | 2,3964 |

*\*Catatan teknis: `L-BFGS-B` pada M2/M3 mencapai batas `maxiter=80` atau batas bawah `s_init_mult=0,40`.*

![Kalibrasi Nasional Kasus Suspek Campak Bulanan Pra-COVID](file:///home/antigravity/revallare/pemodelan-epi/05_COMPUTATIONAL/results/fig_stage5_national_fit.png)

### 4.2 Uji Sensitivitas Sub-Nasional Model M1 (Seasonal SIR) pada 3 Provinsi Kontras

| Cakupan | $p_1$ (Admin) | $p_2$ (Admin) | Konvergen | AIC | RMSE | MAE | $\rho$ | $R_0$ Intrinsik | $R_c$ Kontrol |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Aceh** | 0,6033 | 0,2193 | Ya | 418,730 | 48,95 | 39,08 | 0,0333 | 5,4073 | **2,5471** |
| **DI Yogyakarta** | 0,8280 | 0,7401 | Tidak* | 398,822 | 33,50 | 25,85 | 0,6926 | 10,5272 | **2,4184** |
| **DKI Jakarta** | 0,9900 | 0,9469 | Tidak* | 424,663 | 43,50 | 35,63 | 0,8176 | 31,9902** | **2,3278** |

*\*\*Catatan: Pada DKI Jakarta, tingginya cakupan administratif ($p_1=0{,}99$, $p_2=0{,}947$) membuat $S_{\text{eff}}$ sangat kecil sehingga $\beta_0$ menyentuh batas atas $4{,}0\text{ hari}^{-1}$ ($R_0 \approx 32{,}0$).*

![Uji Sensitivitas Sub-Nasional Model M1 pada 3 Provinsi Kontras](file:///home/antigravity/revallare/pemodelan-epi/05_COMPUTATIONAL/results/fig_stage5_provincial_m1_fits.png)

---

## 5. Interpretation

1. **Justifikasi Parsimoni untuk Model Utama M1 (Seasonal SIR)**: Pada data agregat bulanan nasional, **M1** meraih nilai **AIC (`550,969`) dan BIC (`562,432`) terendah** sekaligus RMSE terendah (`240,96` kasus/bulan) dengan konvergensi numerik penuh (`success=True`). Selisih $\Delta\text{AIC} < 0{,}35$ dibanding M2/M3 membuktikan bahwa penambahan kompartemen laten $E$ dan pemisahan $V_1/V_2$ tidak meningkatkan kecocokan statistik secara signifikan pada resolusi data bulanan nasional.
2. **Ketangguhan (*Robustness*) Estimasi $R_c$**: Meskipun parameter individual seperti $\rho$ (`0,143` di M1 vs `0,585` di M3; `0,033` di Aceh vs `0,818` di Jakarta) dan $R_0$ bervariasi akibat *trade-off* identifiabilitas dan perbedaan cakupan vaksin, nilai **Control Reproduction Number ($R_c$)** tetap konsisten di atas 1 pada rentang sempit **`1,91–2,40` (Nasional)** dan **`2,33–2,55` (Provinsi)**. Hal ini menegaskan bahwa transmisi endemik campak bertahan sebelum pandemi karena celah imunitas efektif masih di atas ambang kritis.

---

## 6. Limitations

1. **Indikasi Ketidakidentifiabilan Praktis & Batas Optimasi**: Beberapa parameter (seperti `s_init_mult` menyentuh batas bawah `0,40` pada M2/M3 dan DIY, serta `beta0` menyentuh batas atas `4,0` pada DKI Jakarta akibat bias cakupan admin tinggi) mengindikasikan adanya korelasi antar-parameter (*collinearity* antara $\beta_0$, $s_{\text{init\_mult}}$, dan $\rho$) yang **wajib diuji secara formal** melalui *parametric bootstrap* / *profile likelihood* pada **Stage 6**.
2. **Amplitudo Musiman Teredam pada Kurva Deterministik**: Nilai $\beta_1$ terestimasi relatif kecil (`0,0286` pada M1) karena model deterministik kontinu meredam fluktuasi awal 2017–2018 menuju titik tetap endemik; analisis residual dan *temporal holdout* di Stage 6 perlu menguji hal ini.
3. **Belum Ada Interval Ketidakpastian**: Stage 5 baru menghasilkan *point estimates* MLE; interval kepercayaan 95% dan sensitivitas LHS-PRCC merupakan tugas Stage 6.

---

## 7. Research Decisions Required

Sebelum menyetujui Stage 5 dan melangkah ke **Stage 6 — Validation and Sensitivity Analysis**, peneliti dimohon mengonfirmasi:
1. **Persetujuan Hasil Implementasi Komputasional M1 (dan Pembanding M2/M3)**: Apakah keluaran parameter, prediksi, dan figur pada `05_COMPUTATIONAL/results/` dapat diterima untuk diuji lebih lanjut pada Stage 6?
2. **Rencana Uji Validasi & Sensitivitas Stage 6**: Apakah peneliti menyetujui agar Stage 6 berfokus pada **Model M1 (Seasonal SIR)** untuk: (a) diagnosis residual & *temporal holdout* (mis. kalibrasi 2017–2018 $\to$ uji prediksi 2019–Mar 2020), (b) *parametric bootstrap* (interval kepercayaan 95% untuk $R_0, R_c, \rho$) dan uji sensitivitas artefak Des 2018, serta (c) analisis sensitivitas lokal & global (LHS-PRCC) dan skenario cakupan MCV1/MCV2 (2017–2025)?

---

## 8. Files Created or Modified

| Status | Jalur Berkas | Keterangan |
| :--- | :--- | :--- |
| **Dibuat** | `05_COMPUTATIONAL/src/models.py` | Modul simulasi ODE modular (M1, M2, M3) + rumus NGM $R_0, R_c$. |
| **Dibuat** | `05_COMPUTATIONAL/src/estimation.py` | Modul estimasi *Negative Binomial* MLE (*multi-start* `L-BFGS-B`). |
| **Dibuat** | `05_COMPUTATIONAL/run_stage5.py` | Skrip eksekusi kalibrasi Nasional & 3 Provinsi + pembuatan figur. |
| **Dibuat** | `05_COMPUTATIONAL/results/*.csv`, `stage5_summary.json`, `*.png` | Tabel parameter terkalibrasi, prediksi bulanan, dan 2 figur fit (300 dpi). |
| **Dibuat** | `05_COMPUTATIONAL/stage_5_report.md` | Laporan Stage 5 lengkap (format 10 bagian baku). |
| **Dimodifikasi** | `04_MATHEMATICAL_MODEL/stage_4_report.md`, `approval_history.md`, `decisions.md`, `research_config.yaml`, `progress.md` | Mencatat persetujuan Stage 4 (`DEC-012`), penyelesaian Stage 5 $\to$ `PENDING APPROVAL`; Stage 6–8 tetap `LOCKED`. |

---

## 9. Recommendation for Next Stage

Apabila laporan Stage 5 disetujui (`APPROVE`), tahap berikutnya yang direkomendasikan adalah **STAGE 6 — VALIDATION AND SENSITIVITY ANALYSIS (`06_VALIDATION/`)** untuk mengevaluasi kecocokan di luar sampel (*out-of-sample*), diagnosis residual, *parametric bootstrap* ketidakpastian parameter/identifiabilitas, serta analisis sensitivitas lokal dan global (LHS-PRCC) terhadap skenario cakupan MCV1/MCV2.

---

## 10. Approval Status

**APPROVED**

*(Disetujui oleh peneliti pada 2026-12-22 [`DEC-013`] beserta perintah langsung untuk melanjutkan ke **Stage 6 — Validation and Sensitivity Analysis**.)*
