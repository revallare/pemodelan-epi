# Stage Report

**Tahap**: `STAGE 5 — COMPUTATIONAL IMPLEMENTATION`  
**Proyek**: `MEASLES-MATHEMATICAL-MODELLING` — *Mathematical Modelling of Measles Transmission in Indonesia*  
**Fokus Wilayah**: Nasional Indonesia (`DEC-005`)  
**Tanggal**: 2026-12-02  
**Berkas Laporan**: `05_COMPUTATIONAL/stage_5_report.md`  
**Arsitektur Kode & Luaran Terstruktur**:
- Modul pemuatan data (*read-only*): `05_COMPUTATIONAL/src/data_loader.py`
- Modul simulasi ODE & ambang $R_c$: `05_COMPUTATIONAL/src/models.py`
- Modul estimasi parameter (MLE *Negative Binomial*): `05_COMPUTATIONAL/src/estimation.py`
- Skrip alur kerja *reproducible* (`SEED = 20261202`): `05_COMPUTATIONAL/notebooks/run_stage5_pipeline.py`
- Tabel & ringkasan hasil: `05_COMPUTATIONAL/results/model_comparison_table.csv`, `best_model_monthly_trajectory_2017_2021.csv`, `stage5_calibration_summary.json`
- Figur hasil (4 figur 300 dpi): `05_COMPUTATIONAL/results/fig_s5_01` s.d. `fig_s5_04`

---

## 1. Objective

Mengimplementasikan secara komputasional dan teruji penuh keluarga model matematika parsimoni yang telah disetujui pada **Stage 4** (`DEC-014`–`DEC-016`) dalam bahasa Python yang modular dan *reproducible* guna menjawab `RQ-2`, `RQ-3`, dan bagian skenario `RQ-4`:
1. Memisahkan secara arsitektural modul simulasi ODE (`src/models.py`) dari modul estimasi parameter (`src/estimation.py`) dan pemuatan data (`src/data_loader.py`).
2. Menjalankan kalibrasi *Maximum Likelihood Estimation* (MLE) berdistribusi *Negative Binomial* pada **60 data insidensi suspek bulanan nasional (`2017-01` s.d. `2021-12`)** untuk seluruh 9 spesifikasi bersarang (`M3_B0` s.d. `M3_B3_R2`, `M2_B3_R1/R2`, dan `M1_B3_R1/R2`).
3. Membandingkan kinerja dan kompleksitas antar-struktur (`SIR` vs `SEIR` vs $SV_1V_2EIR$) serta mekanisme disrupsi COVID-19 (`R1` supresi transmisi $\beta$ vs `R2` supresi pelaporan surveilans $\rho$) menggunakan **AICc, AIC, BIC, RMSE, MAE, dan $\chi^2_{\text{Pearson}}/\text{df}$**.
4. Mengkuantifikasi estimasi $R_0$ intrinsik, $R_c$ tahunan (2017–2025), serta dinamika $R_t(t)$ dan kompartemen laten, diikuti simulasi skenario kebijakan MCV1/MCV2 prospektif **2022–2026** sebagai bahan validasi dan uji sensitivitas di **Stage 6**.

---

## 2. Materials and Sources

Seluruh input data dan konstanta diambil secara *read-only* dari keluaran teraudit Stage 2 dan jangkar Stage 4:
1. [`02_DATA_AUDIT/processed_data/measles_national_monthly_2017_2021.csv`](../02_DATA_AUDIT/processed_data/measles_national_monthly_2017_2021.csv) — 60 titik kasus suspek campak bulanan nasional (`2017-01`: `2.505` hingga `2021-12`: `695`; total `38.665`).
2. [`02_DATA_AUDIT/processed_data/wuenic_indonesia_mcv_2014_2025.csv`](../02_DATA_AUDIT/processed_data/wuenic_indonesia_mcv_2014_2025.csv) — Seri `WUENIC Estimate` MCV1 & MCV2 nasional (`DEC-009`).
3. [`02_DATA_AUDIT/processed_data/population_provincial_2017_2026.csv`](../02_DATA_AUDIT/processed_data/population_provincial_2017_2026.csv) — Populasi nasional BPS 2017–2026 (`261.890.900` hingga `287.198.400` jiwa).
4. [`02_DATA_AUDIT/processed_data/kemenkes_immunization_province_2017_2021.csv`](../02_DATA_AUDIT/processed_data/kemenkes_immunization_province_2017_2021.csv) — Referensi laju rekrutmen *surviving infants* (`2017–2020`) serta pembanding administratif.
5. [`04_MATHEMATICAL_MODEL/math_verification_summary.json`](../04_MATHEMATICAL_MODEL/math_verification_summary.json) — Konstanta terjangkar terverifikasi Stage 4 (`b_mo = 0,0014704 bln⁻¹`, `sigma_mo = 3,38194 bln⁻¹`, `gamma_mo = 3,80469 bln⁻¹`, `eps1 = 0,840`, `eps2 = 0,941`, `v1_0_anchor = 0,12320`, `v2_0_anchor = 0,09555`, `vac_res = 0,02535`).
6. Lingkungan eksekusi Python `3.12.16` dengan pustaka terpasang pada `requirements.txt` (`numpy==2.5.5`, `scipy==1.18.1`, `pandas==3.1.2`, `matplotlib==3.11.2`, `seaborn==0.13.2`). Tidak ada paket tambahan baru yang diinstal.

---

## 3. Methods

1. **Integrasi Numerik Bebas Diskontinuitas & Verifikasi Lintas-Solver ([`models.py`](src/models.py))**:
   - Karena seluruh diskontinuitas bertahap tahunan (cakupan WUENIC pada bulan `12, 24, 36, 48`), jendela SIA (`7, 9, 19, 24`), dan rezim pandemi COVID-19 (`39, 57`) jatuh tepat pada batas bulan bilangan bulat, sistem ODE diintegrasikan **sepotong demi sepotong per interval 1 bulan $[k, k+1]$** di mana ruas kanan bersifat $C^\infty$-halus.
   - Kuadratur insidensi bulanan $\int_{k-1}^k N(t)\,\Phi_{\text{baru}}(t)\,dt$ dihitung secara eksak di dalam vektor keadaan ODE melalui variabel akumulasi tambahan (*zero quadrature discretization bias*).
   - Selama pencarian optimasi global, digunakan skema *Runge-Kutta* orde-4 langkah tetap (`n_substeps = 20` per bulan, bebas derau langkah adaptif), lalu setiap solusi optimal dievaluasi ulang menggunakan `scipy.integrate.solve_ivp(..., method="DOP853", rtol=1e-10, atol=1e-12)` untuk memastikan kesesuaian numerik mutlak.
2. **Optimasi Global Deterministik & Penanganan Koordinat ([`estimation.py`](src/estimation.py))**:
   - Fungsi tujuan adalah **Negative Log-Likelihood (NLL)** distribusi *Negative Binomial* atas 60 cacahan insidensi bulanan mentah (`LIT-038`, `DEC-016`).
   - Untuk menghindari lompatan periodik fase $\phi \in [0, 12)$, amplitudo dan fase musiman dioptimalkan dalam koordinat harmonik Kartesius $(c_s, s_s) = (\delta\cos(2\pi\phi/12),\, \delta\sin(2\pi\phi/12))$ di dalam cakram $\sqrt{c_s^2+s_s^2} \le 0{,}85$.
   - Karena $\beta_0$ dan $s_0$ membentuk lembah kopling ketat di sekitar $R_t(0) \approx 1$, ruang pencarian dikondisikan menggunakan koordinat $( \beta_0,\, R_t(0) )$ sambil tetap memberlakukan batas fisik Stage 4 ($s_0 \in [0{,}005,\, 0{,}30]$) secara ketat, serta memakai transformasi logaritmik untuk ($\rho_{\text{eff}}, k_{\text{disp}}$).
   - Setiap model dikalibrasi secara deterministik (`SEED = 20261202` + offset indeks) melalui *Differential Evolution* (`de_maxiter=45, de_popsize=7`) diikuti *multi-start* terstruktur serta *polishing* bertahap `Nelder-Mead` $\to$ `Powell` $\to$ `L-BFGS-B` dengan anggaran evaluasi eksplisit.
3. **Proyeksi Skenario Kebijakan 2022–2026 (`run_stage5_pipeline.py`)**:
   - Menggunakan lintasan WUENIC aktual 2022–2025 dan populasi BPS 2022–2026, disimulasikan empat skenario kontrafaktual untuk 2026 pada model `M3_B3_R2`: `S1` (Status Quo 2025: 85%/78%), `S2` (MCV1 saja 95%, MCV2 tetap 78%), `S3` (Rutin WHO 95%/95%), dan `S4` (Rutin 95%/95% + Kampanye Kejar SIA 2 bulan awal 2026 dengan $u_{\text{SIA}} = 0{,}45\text{ bln}^{-1}$, setara menjangkau $\approx 59\%$ rentan/dropout yang tersisa).

---

## 4. Results

### 4.1 Verifikasi Integritas Numerik Solver & Konservasi Massa

Pada seluruh 9 model hasil optimasi (`stage5_calibration_summary.json`):
- **Penyimpangan kekekalan massa maksimum** ($|\sum_j x_j - 1|$) sepanjang 60 bulan berada di kisaran **`3,33 × 10⁻¹⁶` s.d. `1,22 × 10⁻¹⁵`** (batas presisi mesin 64-bit).
- **Selisih maksimum lintasan kasus `RK4 (40 sub-langkah)` vs `DOP853 (rtol=1e-10)`** tercatat paling besar **`3,23 × 10⁻⁵` kasus**, sedangkan selisih mutlak *log-likelihood* $|\ell_{\text{DOP853}} - \ell_{\text{RK4}}|$ paling besar hanya **`7,18 × 10⁻⁸`**.

### 4.2 Perbandingan Model Kuantitatif (`model_comparison_table.csv` & `fig_s5_01`)

![Perbandingan Model Bertingkat dan Peringkat AICc](results/fig_s5_01_model_comparison_aicc_fit.png)

| Peringkat (AICc) | ID Model | Struktur | Rezim Pandemi | $p_{\text{tot}}$ ($p_{\text{ODE/obs}}$) | $\ell$ (*Log-Lik*) | AICc | $\Delta$AICc | BIC | RMSE (kasus/bln) | MAE (kasus/bln) | $\chi^2_{\text{Pearson}}/\text{df}$ | $R_0$ Intrinsik | $R_c$ (2019) | $R_c$ (2025) | $\rho_{\text{eff}}$ | $\kappa_{\text{cov}}$ |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **`M2_B3_R2`** | `SEIR` | `R2` ($\rho$) | 8 (7) | **-404,18** | **827,19** | **0,00** | **841,12** | 279,8 | 186,1 | 0,641 | 7,53 | 1,42 | 1,56 | 1,000* | 0,228 |
| **2** | **`M3_B3_R2`** | `SV₁V₂EIR` | `R2` ($\rho$) | 8 (7) | **-404,31** | **827,45** | **+0,26** | **841,38** | 282,1 | **184,7** | **0,632** | 7,47 | 1,41 | 1,55 | **0,311** | 0,235 |
| **3** | `M1_B3_R2` | `SIR` | `R2` ($\rho$) | 8 (7) | -406,46 | 831,74 | +4,55 | 845,67 | 306,4 | 199,8 | 0,646 | 5,91 | 1,12 | 1,22 | 0,382 | 0,263 |
| 4 | `M1_B3_R1` | `SIR` | `R1` ($\beta$) | 8 (7) | -414,43 | 847,68 | +20,49 | 861,61 | **258,5** | 193,1 | 0,771 | 17,75 | 3,36 | 3,68 | 0,079 | 0,901 |
| 5 | `M3_B3_R1` | `SV₁V₂EIR` | `R1` ($\beta$) | 8 (7) | -416,39 | 851,61 | +24,41 | 865,54 | 269,9 | 196,1 | 0,772 | 31,86 | 6,02 | 6,60 | 0,010 | 0,829 |
| 6 | `M2_B3_R1` | `SEIR` | `R1` ($\beta$) | 8 (7) | -416,41 | 851,65 | +24,46 | 865,58 | 263,2 | 190,0 | 0,789 | 31,00 | 5,86 | 6,42 | 0,174 | 0,822 |
| 7 | `M3_B1` | `SV₁V₂EIR` | `R0` (Musiman) | 6 (5) | -424,79 | 863,17 | +35,98 | 874,15 | 345,2 | 235,3 | 0,832 | 7,06 | 1,34 | 1,46 | 0,024 | 1,000 |
| 8 | `M3_B2` | `SV₁V₂EIR` | `R0` (+SIA) | 7 (6) | -424,70 | 865,56 | +38,37 | 878,07 | 344,4 | 233,3 | 0,858 | 7,02 | 1,33 | 1,46 | 1,000* | 1,000 |
| 9 | `M3_B0` | `SV₁V₂EIR` | `R0` (Konstan) | 4 (3) | -429,23 | 867,18 | +39,99 | 874,83 | 357,7 | 289,7 | 0,961 | 6,49 | 1,23 | 1,35 | 1,000* | 1,000 |

*\*Menunjukkan estimasi parameter batas atas ($\rho_{\text{eff}} \to 1{,}0$) akibat lemahnya identifiabilitas skala mutlak dari data insidensi agregat saja.*

Tiga temuan utama muncul secara jelas dan terkuantifikasi dari perbandingan 9 model tersebut:
1. **Superioritas Rezim Surveilans Pandemi `R2` ($\Delta\text{AICc} > 20$)**:
   - Menempatkan 1 pengali pandemi $\kappa_{\text{cov}}$ pada fraksi pelaporan surveilans $\rho(t)$ (`R2`) mengungguli penempatannya pada transmisi $\beta(t)$ (`R1`) sebesar **`24,16` poin AICc** pada `M3` (`827,45` vs `851,61`) dan **`24,46` poin AICc** pada `M2`, serta mengungguli model tanpa faktor pandemi (`M3_B0–B2`) sebesar `35,7–39,7` poin AICc!
   - Secara mekanistik, `R2` mengestimasi $\kappa_{\text{cov}} = \mathbf{0{,}228\text{--}0{,}235}$ (penurunan sensitivitas pelaporan surveilans sebesar **`~76,5%–77,2%`** selama `Apr 2020–Sep 2021`), sehingga langsung menjelaskan patahan tajam `Mar -> Apr 2020` (`598 -> 124` prediksi vs `650 -> 168` observasi) sekaligus lonjakan cepat saat pelaporan pulih pada `Okt–Des 2021` (`614 -> 736 -> 885` pada `M3_B3_R2` vs `450 -> 610 -> 695` observasi).
2. **Keunggulan Biologis Kompartemen Laten $E$ (`M2`/`M3` vs `M1`, `RQ-2`)**:
   - Pada rezim pemenang `R2`, model berfase laten **`M2_B3_R2` (`AICc = 827,19`)** dan **`M3_B3_R2` (`AICc = 827,45`)** mengungguli **`M1_B3_R2` (`SIR`, `AICc = 831,74`)** sebesar **`4,29` s.d. `4,55` poin AICc**. Menghilangkan kompartemen $E$ memendekkan *generation time* efektif dan membiaskan estimasi $R_0$ ke bawah menjadi `5,91` (vs `7,47–7,53` pada `SEIR`/`SV₁V₂EIR`).
3. **Kesetaraan Statistik `M2_B3_R2` vs `M3_B3_R2` ($\Delta\text{AICc} = 0{,}26$) & Justifikasi Pemilihan `M3_B3_R2` sebagai Model Operasional Kebijakan**:
   - Secara statistik murni, `M2_B3_R2` menempati peringkat #1 tipis ($\Delta\text{AICc} = 0{,}258$, praktis setara secara teoretis karena kedua model bersarang sama-sama mengoptimalkan $\eta_{\text{SIA}} \to 0{,}000$), namun `M2_B3_R2` menyentuh batas atas artifisial $\rho_{\text{eff}} = 1{,}000$ (*100% pelaporan* — tidak realistis secara epidemiologis menurut `LIT-009`/`LIT-010`).
   - Sebaliknya, **`M3_B3_R2`** mencapai kualitas fit setara (`LL = -404,31` vs `-404,18`; **MAE lebih rendah** `184,7` vs `186,1`; $\chi^2_{\text{Pearson}}/\text{df} = 0{,}632$), memberikan estimasi interior $\rho_{\text{eff}} = \mathbf{0{,}311}$ (~31,1% pelaporan efektif), serta **secara eksplisit memisahkan $V_1$ (MCV1) dan $V_2$ (MCV2)** sehingga langsung dapat menjawab `RQ-4`. Kedua model akan tetap dibawa ke uji profil identifiabilitas & sensitivitas **Stage 6**.

---

### 4.3 Diagnostik Fit, Parameter Terkalibrasi, dan Dinamika Kompartemen (`fig_s5_02` & `fig_s5_03`)

![Diagnostik Kalibrasi, Residual, dan Rt(t)](results/fig_s5_02_best_model_fit_and_rt.png)

![Dinamika Kompartemen Laten, Rentan, dan Insidensi Sejati vs Terlapor](results/fig_s5_03_latent_compartments_and_states.png)

Parameter terkalibrasi rinci untuk dua model teratas (`M2_B3_R2` & `M3_B3_R2`):
- **Laju transmisi dasar $\beta_0$**: `28,69 bln⁻¹` (`M2_B3_R2`) / `28,44 bln⁻¹` (`M3_B3_R2`), menghasilkan **$R_0$ intrinsik model agregat nasional = `7,53` (`M2`) / `7,47` (`M3`)**.
- **Musiman ($\delta, \phi$)**: $\delta = 0{,}070\text{--}0{,}072$ dengan fase transmisi $\phi = 10{,}61\text{--}10{,}68$ bulan (puncak kontak pada Oktober–November), yang akibat pergeseran fase laten-infeksius ODE menghasilkan puncak insidensi terlapor pada **Januari–Februari** serta membawa **$R_t(t)$ berosilasi di rentang `0,901–1,107`** (rata-rata $\approx 1{,}00$, meningkat bertahap pada 2020–2021 seiring turunnya cakupan WUENIC ke 76% dan 72%).
- **Kerentanan awal & evolusi kompartemen (`fig_s5_03`)**: $s_0 = 0{,}1045$ (`M3`) / $s_{\text{eff}}(0) = 0{,}1298$, meningkat ke **`13,86%`** pada akhir 2021 akibat penurunan MCV1/MCV2 2020–2021.
- **Laju SIA 2017–2018 ($\eta_{\text{SIA}} \to 0{,}000$)**: Pada skala agregat nasional 60 bulan, pengali $\eta_{\text{SIA}}$ tertarik menuju nol oleh lonjakan ulang tahun 2019 (`8.819` kasus, lebih tinggi dari `8.429` pada 2018) yang terjadi tepat sesudah kampanye fase 2 luar Jawa akhir 2018 (dibahas kritis pada Bagian 5 dan 6).
- **Pemisahan prevalensi aktif vs insidensi sejati vs kasus terlapor (`fig_s5_03B`)**: Model secara konsisten membedakan *prevalensi aktif sesaat* $N(t)\,i(t)$ (~310–2.100 jiwa) dari *insidensi laten bulanan sejati* ($\int N(t)\sigma e\,dt \approx 1.184\text{--}8.161$ infeksi baru/bln) dan *kasus suspek terlapor* $C_{\text{obs}}(k)$.
- **Diagnostik residual (`fig_s5_02B`)**: Seluruh 60 bulan observasi berada di dalam selang prediktif **95% Negative Binomial** dengan $\chi^2_{\text{Pearson}}/\text{df} = 0{,}63\text{--}0{,}64$ (tidak ada *under-dispersion* atau *lack-of-fit* ekstrem; hanya bulan anomalistik `2018-12 = 16` yang menyentuh $-2\text{ SD}$).

---

### 4.4 Simulasi Skenario Kebijakan prospektif 2022–2026 & Peta Ambang $R_c$ (`fig_s5_04`)

![Proyeksi Skenario Kebijakan 2022–2026 dan Peta Kontur Rc(MCV1, MCV2)](results/fig_s5_04_forward_scenarios_2022_2026.png)

> **Catatan Kejujuran Ilmiah**: Bagian `2022–2026*` adalah **simulasi skenario mekanistik (*forward scenario*)** menggunakan cakupan WUENIC 2022–2025 dan populasi BPS 2022–2026 di bawah parameter `M3_B3_R2` tanpa mengasumsikan kampanye BIAN 2022 di luar angka rutin WUENIC; bagian ini **bukan** validasi *out-of-sample* karena data kasus 2022–2026 tidak tersedia di repositori.

| Skenario Kebijakan (Berlaku Mulai 2026) | MCV1 / MCV2 (`2026`) | Kampanye Kejar (SIA 2026) | $R_c$ Ekuilibrium Jangka Panjang | Proyeksi Kasus Terlapor `2026` | Proyeksi Infeksi Sejati `2026` | $R_t$ (`Des 2026`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`S1`: Status Quo WUENIC 2025** | `85% / 78%` | Tidak | **1,548** ($>1$) | 562.706 | 1.809.141 | 1,079 ($>1$) |
| **`S2`: Naikkan MCV1 saja ke 95%** | `95% / 78%` | Tidak | **0,920** ($<1$) | 540.252 | 1.736.950 | 1,069 ($>1$) |
| **`S3`: Target Rutin WHO (`95%/95%`)** | `95% / 95%` | Tidak | **0,792** ($<1$) | 535.799 | 1.722.635 | 1,067 ($>1$) |
| **`S4`: Rutin `95%/95%` + Kampanye Kejar SIA 2026** | `95% / 95%` | **Ya** (2 bln, $\approx 59\%$ rentan) | **0,792** ($<1$) | **72.495** (**-86,5%** vs S3) | **233.078** | **0,568** ($<1$) |

---

## 5. Interpretation

1. **Disrupsi Surveilans Pandemi Adalah Sinyal Terkuat di Data 2017–2021**:
   - Penurunan 86,5% kasus bulanan pada `Apr 2020–Sep 2021` jauh lebih akurat dijelaskan oleh kejatuhan kapasitas pelaporan/surveilans (`R2`: $\kappa_{\text{cov}} \approx 0{,}235$, $\Delta\text{AICc} > 24$) dibandingkan penurunan kontak transmisi murni (`R1`), karena `R1` gagal mereplikasi lonjakan balik instan pada Q4 2021 tanpa mendorong $R_0$ ke angka tidak masuk akal (`31,0–31,9`).
   - Implikasi biologisnya sangat penting bagi kesehatan masyarakat: apabila kasus terlapor 2020–2021 rendah terutama karena surveilans teralihkan (`R2`) sementara cakupan WUENIC MCV1/MCV2 anjlok (`76%–72%` dan `60%–53%`), maka akumulasi kerentanan tetap terjadi dan memicu risiko resurgensi pasca-2021 — konsisten dengan temuan empiris CDC MMWR `LIT-007` (Chacko et al., 2023) tentang lonjakan campak Indonesia tahun 2022!
2. **Fenomena *Practical Non-Identifiability* pada Skala Pelaporan $\rho_{\text{eff}}$ (`LIT-039`)**:
   - Fakta bahwa `M2_B3_R2` ($\rho_{\text{eff}} = 1{,}00$) dan `M3_B3_R2` ($\rho_{\text{eff}} = 0{,}311$) menghasilkan skor `AICc` yang hampir identik sementara **$R_0$ (`7,47–7,53`)**, **$R_c(2019)$ (`1,41–1,42`)**, dan **$\kappa_{\text{cov}}$ (`0,228–0,235`)** sangat stabil memvalidasi secara empiris tesis utama Roosa & Chowell (`LIT-039`). Pada Stage 6, profil *likelihood* terhadap $\rho_{\text{eff}}$ harus diuji secara eksplisit bersama sensitivitas proporsi rubela (`DEC-013`).
3. **Mengapa Rutin `95%/95%` Tanpa Kampanye Kejar Belum Cukup dalam Jangka Pendek (`fig_s5_04`)**:
   - Pada model dinamis, cakupan rutin hanya memengaruhi kohor kelahiran baru ($\approx 1{,}76\%/\text{tahun}$). Utang kekebalan (*immunity gap*) yang sudah menumpuk pada anak usia >1 tahun selama 2020–2025 membuat $R_t$ tetap $>1$ pada tahun 2026 (`1,067` di `S3`) walaupun imunisasi bayi 2026 dinaikkan ke `95%/95%` — **hanya jika dipadukan dengan kampanye kejar SIA (`S4`)**, $R_t$ langsung ditekan ke `0,568 < 1` dalam satu tahun!
4. **Interpretasi Nilai Kalibrasi $R_0 \approx 7{,}47\text{--}7{,}53$**:
   - Nilai ini **bukan** kontradiksi terhadap $R_0 \in [12, 18]$ pada kota berdensitas ultra-tinggi pra-vaksinasi (`LIT-025`, `LIT-032`), melainkan $R_0$ *agregat makro nasional* yang memodelkan rata-rata kepadatan kepulauan Indonesia di bawah pencampuran homogen (`s0 ≈ 0,104`).

---

## 6. Limitations

1. **Ketidakpastian Skala Absolut $\rho_{\text{eff}}$ & Ketiadaan Data Lab Bulanan**: Seperti ditunjukkan `M2` vs `M3`, kurva agregat 60 bulan tidak dapat mengunci $\rho_{\text{eff}}$ secara tunggal tanpa informasi tambahan (akan diuji melalui *profile likelihood*, *parametric bootstrap*, dan rentang positivitas KLB `10%–67%` pada **Stage 6**).
2. **Agregasi Nasional Mengaburkan Efek SIA 2017–2018 ($\eta_{\text{SIA}} \to 0$)**: Karena `2017 SIA` menyasar Pulau Jawa saja dan `2018 SIA` menyasar luar Jawa dengan penolakan/penundaan di beberapa provinsi (mis. Aceh), pada tingkat agregat nasional sinyal penurunan pasca-kampanye 2017/2018 tertutup oleh lonjakan regional bergiliran pada 2018–2019 (termasuk anjloknya pelaporan ekstrem Desember 2018 ke `16` lalu lonjakan ke `948` pada Januari 2019).
3. **Residual Desember 2018 & Ketiadaan *Out-of-Sample* 2022–2025**: Proyeksi 2022–2026 pada Figur 4 mengilustrasikan skenario mekanistik tanpa memasukkan efek kampanye BIAN 2022 secara terpisah di luar WUENIC, sehingga wajib dibaca sebagai *skenario kontrafaktual kebijakan*, bukan prediksi kasus nyata 2022–2026.
4. **Validasi Kuantitatif *Holdout*, *Bootstrap*, dan Sensitivitas Belum Dijalankan**: Sesuai pemisahan tahap (`AGENTS.md` Bagian 4), seluruh uji *out-of-sample/regime-aware holdout*, *parametric bootstrap CI*, *profile likelihood*, serta *LHS-PRCC* dan sensitivitas parameter biologis/rubela merupakan mandat khusus **Stage 6** (masih `LOCKED`).

---

## 7. Research Decisions Required

Peneliti dimohon meninjau hasil **Stage 5 — Computational Implementation** ini dan memutuskan arahan sebelum **Stage 6 — Validation and Sensitivity Analysis** dibuka:
1. **Penetapan Model Kerja Utama (`M3_B3_R2`) Bersama Pembandingnya (`M2_B3_R2`) untuk Stage 6**:
   - Mengingat `M2_B3_R2` (`AICc = 827,19`) dan `M3_B3_R2` (`AICc = 827,45`, $\Delta\text{AICc} = 0{,}26$) setara secara statistik sementara `M3_B3_R2` terhindar dari batas tidak realistis $\rho_{\text{eff}} = 1{,}0$ dan memisahkan MCV1/MCV2 (`RQ-4`), apakah kedua model top ini (**dengan `M3_B3_R2` sebagai model kebijakan utama dan `M2_B3_R2` sebagai pembanding struktural**) disetujui untuk dibawa ke **Stage 6**?
2. **Strategi Validasi & Uji Identifiabilitas pada Stage 6**:
   - Karena Stage 2/3 membuktikan adanya patahan surveilans `Apr 2020–Sep 2021` dan Stage 5 menemukan *ridge* identifiabilitas pada $\rho_{\text{eff}}$, apakah pada **Stage 6** kita melaksanakan: (i) validasi *regime-aware* (*calibration pre-COVID* `2017-01` s.d. `2020-03` untuk menilai stabilitas parameter transmisi sebelum disrupsi COVID-19), (ii) *profile likelihood* pada $(\beta_0, \rho_{\text{eff}}, \kappa_{\text{cov}})$ + **parametric bootstrap** (mis. 200–300 replikasi *Negative Binomial*) untuk interval kepercayaan 95%, serta (iii) analisis sensitivitas penuh (`LHS-PRCC`, variasi $1/\sigma, 1/\gamma, \varepsilon_1, \varepsilon_2$, cakupan Kemenkes vs WUENIC, serta skenario kontaminasi rubela `DEC-013`)?

---

## 8. Files Created or Modified

| Status | Jalur Berkas | Keterangan |
| :--- | :--- | :--- |
| **Dibuat** | `05_COMPUTATIONAL/src/__init__.py` | Inisialisasi paket komputasional Stage 5. |
| **Dibuat** | `05_COMPUTATIONAL/src/data_loader.py` | Modul pemuatan *read-only* dataset teraudit Stage 2 & konstanta Stage 4. |
| **Dibuat** | `05_COMPUTATIONAL/src/models.py` | Modul simulasi ODE murni (`M1: SIR`, `M2: SEIR`, `M3: SV1V2EIR`) dan kalkulasi $R_0/R_c/R_t$. |
| **Dibuat** | `05_COMPUTATIONAL/src/estimation.py` | Modul MLE *Negative Binomial*, kondisioning $R_t(0)$, dan evaluasi `AIC/AICc/BIC` + verifikasi `DOP853`. |
| **Dibuat** | `05_COMPUTATIONAL/notebooks/run_stage5_pipeline.py` | Skrip *reproducible* lengkap (`SEED=20261202`) untuk kalibrasi 9 model, skenario, & plot 300 dpi. |
| **Dibuat** | `05_COMPUTATIONAL/results/model_comparison_table.csv` | Tabel peringkat lengkap 9 model bersarang (`AICc, BIC, RMSE, MAE, R0, Rc`, dan parameter). |
| **Dibuat** | `05_COMPUTATIONAL/results/best_model_monthly_trajectory_2017_2021.csv` | Seri 60 bulan observasi, prediksi, insidensi sejati, $R_t(t)$, dan selang prediktif 95% NB. |
| **Dibuat** | `05_COMPUTATIONAL/results/stage5_calibration_summary.json` | Ringkasan JSON penuh kalibrasi 9 model, diagnostik numerik, dan hasil 4 skenario 2022–2026. |
| **Dibuat** | `05_COMPUTATIONAL/results/fig_s5_01_model_comparison_aicc_fit.png` s.d. `fig_s5_04_forward_scenarios_2022_2026.png` | Empat figur resolusi publikasi (300 dpi) untuk perbandingan model, diagnostik residual, dinamika kompartemen, dan skenario kebijakan. |
| **Dibuat** | `05_COMPUTATIONAL/stage_5_report.md` | Laporan lengkap Stage 5 dalam format baku 10 bagian (`AGENTS.md` Bagian 6). |
| **Dimodifikasi** | `research_config.yaml` | Memperbarui `workflow.current_stage` ke `"STAGE_5_COMPUTATIONAL"`, `current_approval_status` ke `"PENDING APPROVAL"`, `next_unlocked_stage` ke `null`, dan `stage_5_computational.status` ke `"PENDING APPROVAL"`. Stage 6–8 tetap `LOCKED`. |
| **Dimodifikasi** | `09_RESEARCH_LOG/progress.md` | Memperbarui pelacak tahap dan log aktivitas Stage 5 (`PENDING APPROVAL`). |
| **Tidak Dimodifikasi** | `00_SOURCE_DATA/*` & `requirements.txt` | Seluruh 188 berkas sumber asli utuh 100% (*read-only*); tidak ada perubahan dependensi paket. |

---

## 9. Recommendation for Next Stage

Apabila **Stage 5 — Computational Implementation** ini disetujui (`APPROVE`), tahap berikutnya yang direkomendasikan untuk dibuka adalah **STAGE 6 — VALIDATION AND SENSITIVITY ANALYSIS (`06_VALIDATION/`)** guna menguji ketahanan temuan Stage 5 melalui uji *profile likelihood* dan *parametric bootstrap* (kuantifikasi ketidakpastian parameter dan identifiabilitas $\rho_{\text{eff}}$ vs $R_0$), uji sensitivitas biologis ($1/\sigma, 1/\gamma, \varepsilon_1, \varepsilon_2$), uji dampak kontaminasi rubela pada data KLB (`10%–67%`, `DEC-013`), pembandingan cakupan administratif Kemenkes vs WUENIC, serta analisis sensitivitas global `LHS-PRCC`.

---

## 10. Approval Status

**APPROVED** *(Disetujui secara eksplisit oleh peneliti pada 2026-12-02)*

### Keputusan Peneliti yang Ditetapkan (`DEC-017` – `DEC-018`)
1. **Penetapan Model Kerja Utama (`M3_B3_R2`) & Pembanding (`M2_B3_R2`) (`DEC-017`)**: **Disetujui** — Menetapkan **`M3_B3_R2`** ($SV_1V_2EIR$ rezim supresi pelaporan `R2`, $\text{AICc} = 827{,}45$, interior $\rho_{\text{eff}} = 0{,}311$, memisahkan MCV1/MCV2) sebagai model operasional kebijakan utama bersama **`M2_B3_R2`** (`SEIR`, $\text{AICc} = 827{,}19$) sebagai pembanding struktural untuk evaluasi Stage 6.
2. **Protokol Validasi & Analisis Sensitivitas Stage 6 (`DEC-018`)**: **Disetujui** — Melaksanakan rangkaian lengkap Stage 6 yang mencakup: (i) validasi *regime-aware* (`pra-COVID` `2017-01` s.d. `2020-03`), (ii) *profile likelihood* dan *parametric bootstrap* *Negative Binomial* untuk ketidakpastian & identifiabilitas $(\beta_0, \rho_{\text{eff}}, \kappa_{\text{cov}})$, serta (iii) analisis sensitivitas rentang biologis ($1/\sigma, 1/\gamma, \varepsilon_1, \varepsilon_2$), kontaminasi rubela KLB (`10%–67%`, `DEC-013`), pembanding cakupan Kemenkes Adm vs WUENIC, dan `LHS-PRCC`.

*(Persetujuan Stage 5 ini **hanya** membuka izin **Stage 6 — Validation and Sensitivity Analysis**. Stage 7–8 tetap berstatus `LOCKED`.)*
