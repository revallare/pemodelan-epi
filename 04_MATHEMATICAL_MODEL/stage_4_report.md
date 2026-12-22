# Stage Report

**Tahap**: `STAGE 4 — MATHEMATICAL MODEL DEVELOPMENT`  
**Proyek**: `MEASLES-MATHEMATICAL-MODELLING` — *Mathematical Modelling of Measles Transmission in Indonesia*  
**Tanggal**: 2026-12-22  
**Berkas Laporan**: `04_MATHEMATICAL_MODEL/stage_4_report.md`  
**Verifikasi Simbolik**: `04_MATHEMATICAL_MODEL/verify_ngm.py`

---

## 1. Objective

Merumuskan kerangka model matematis transmisi campak di Indonesia yang konsisten secara biologis, terdokumentasi secara matematis, dan layak dikalibrasi terhadap data bulanan pra-COVID-19 (Januari 2017 – Maret 2020, `DEC-010`) pada tingkat Nasional serta uji sensitivitas provinsi (`DEC-011`). Tujuan spesifik Stage 4 meliputi:
1. Menetapkan pertanyaan penelitian final (`RQ-1` s.d. `RQ-4`) berdasarkan bukti literatur (Stage 1B) dan temuan empiris data (Stage 2–3).
2. Membandingkan kesesuaian tiga struktur model kompartemen bertingkat: **M1 (Seasonal SIR)**, **M2 (Seasonal SEIR)**, dan **M3 (Seasonal $SV_1V_2EIR$ 2-Dosis)**.
3. Mendefinisikan seluruh variabel keadaan, parameter, satuan dimensi, kondisi awal, dan persamaan diferensial pengatur (*governing equations*) beserta model observasi insidensi bulanan.
4. Menurunkan $R_0$ intrinsik dan *Control Reproduction Number* ($R_c$) menggunakan metode *Next-Generation Matrix* (NGM) di bawah asumsi yang dinyatakan secara eksplisit.

---

## 2. Materials and Sources

Perumusan model berlandaskan pada:
1. **Bukti Literatur Stage 1B** (`01_LITERATURE_REVIEW/stage_1_report.md` & `literature_matrix.csv`): parameter biologis (`LIT-033`, `LIT-034`), efikasi MCV1/MCV2 (`LIT-035`, WHO 2017), struktur $SV_1V_2EIR$ (`LIT-002`, `LIT-003`, `LIT-021`), *seasonal forcing* (`LIT-023`, `LIT-037`), serta standar model observasi & identifiabilitas (`LIT-024`, `LIT-038`, `LIT-039`).
2. **Dataset Teraudit Stage 2–3** (`02_DATA_AUDIT/processed_data/` & `03_EDA/eda_summary.json`): deret waktu bulanan kasus suspek campak (Jan 2017 – Mar 2020), populasi BPS (`261,89–270,20` juta jiwa pada 2017–2020), serta cakupan WUENIC MCV1 (`88%–90%`) dan MCV2 (`63%–71%`) pada 2017–2019 (serta `72%–92%` / `53%–82%` untuk skenario 2020–2025).
3. **Verifikasi Aljabar Simbolik**: `04_MATHEMATICAL_MODEL/verify_ngm.py` (SymPy).

---

## 3. Methods

1. **Penetapan Pertanyaan Penelitian Final**: Menyelaraskan `RQ-1`–`RQ-4` dari Stage 1B dengan batasan empiris Stage 2–3 (jendela kalibrasi pra-COVID 39 bulan, definisi kasus *suspek*, dan cakupan WUENIC).
2. **Perbandingan Model Bertingkat (*Nested Model Comparison*)**: Menyusun tiga kandidat model deterministik berwaktu kontinu (satuan dasar: **hari**, $t \in [0, T]$) dengan *seasonal forcing* kosinus periodik tahunan ($\omega = 2\pi / 365{,}25\ \text{rad/hari}$) untuk mengakomodasi puncak musiman Jan–Apr (indeks `1,24–1,59`) yang teramati pada Stage 3.
3. **Penurunan NGM & Verifikasi Simbolik**: Menghitung matriks transmisi baru $\mathcal{F}$ dan transisi $\mathcal{V}$ di sekitar *Disease-Free Equilibrium* (DFE) pada rata-rata musiman otonom ($\bar{\beta} = \beta_0$), lalu memverifikasi $R_c = \rho(FV^{-1})$ secara simbolik di SymPy.
4. **Model Observasi & Penanganan Anomali**: Menghubungkan fluks infeksi baru bulanan model ke data kasus suspek terlapor melalui faktor skala pelaporan $\rho$ dan distribusi *Negative Binomial* (dengan sensor atas Desember 2018 $n=16$ sesuai `DEC-009` dan `DEC-010`).

---

## 4. Results

### 4.1 Pertanyaan Penelitian Final (*Final Research Questions*)

- **`RQ-1` (Pola Epidemiologis & Kesenjangan Imunisasi)**: Bagaimana pola temporal (musiman pra-COVID vs disrupsi COVID-19), distribusi spasial terstandar populasi (34 provinsi), dan kesenjangan cakupan MCV1–MCV2 di Indonesia pada 2017–2021 (serta WUENIC 2014–2025)? *(Telah dijawab secara deskriptif pada Stage 3).*
- **`RQ-2` (Komparasi Struktur Model)**: Pada data insidensi suspek campak bulanan nasional pra-COVID (Jan 2017 – Mar 2020), manakah di antara **M1 (Seasonal SIR)**, **M2 (Seasonal SEIR)**, dan **M3 (Seasonal $SV_1V_2EIR$)** yang paling parsimoni dan teridentifikasi (*AIC/BIC* dan *profile likelihood/bootstrap*) setelah parameter biologis yang mapan dijangkarkan dari literatur?
- **`RQ-3` (Estimasi Parameter, $R_0$/$R_c$, & Model Observasi)**: Berapakah estimasi laju transmisi dasar ($\beta_0$), amplitudo musiman ($\beta_1$), $R_0$ intrinsik, dan $R_c$ Indonesia pada rezim pra-COVID apabila diestimasi menggunakan model observasi insidensi bulanan *Negative Binomial* dengan pengali pelaporan $\rho$, dan seberapa sensitif estimasi tersebut terhadap asumsi *under-reporting* dan artefak Desember 2018?
- **`RQ-4` (Sensitivitas & Skenario Intervensi MCV1/MCV2)**: Parameter manakah yang paling memengaruhi $R_c$ melalui analisis sensitivitas lokal (indeks ternormalisasi) dan global (LHS-PRCC), serta bagaimana skenario penutupan kesenjangan MCV1–MCV2 (termasuk dampak penurunan cakupan 2020–2021 dan pemulihan WUENIC 2022–2025) memengaruhi ambang $R_c < 1$ dan proyeksi kerentanan?

### 4.2 Perbandingan Kesesuaian Struktur Model (M1 vs M2 vs M3)

| Kriteria | M1: Seasonal SIR | M2: Seasonal SEIR | M3: Seasonal $SV_1V_2EIR$ (2-Dosis) |
| :--- | :--- | :--- | :--- |
| **Kompartemen** | $S, I, R$ (3) | $S, E, I, R$ (4) | $S, V_1, V_2, E, I, R$ (6) |
| **Kesesuaian Biologis Campak** | Rendah: mengabaikan masa laten ~9 hari ($\approx$ masa infeksius ~8 hari), mendistorsi *generation time* | Tinggi: memisahkan fase laten $E$ dan infeksius $I$ secara akurat | **Tertinggi**: memisahkan $E, I$ sekaligus merepresentasikan MCV1 (9 bln, $\varepsilon_1=0{,}84$) & MCV2 (18–24 bln, $\varepsilon_2=0{,}941$) |
| **Parameter Bebas yang Diestimasi** | $\beta_0, \beta_1, \phi, \rho, \kappa, I(0)$ (6) | $\beta_0, \beta_1, \phi, \rho, \kappa, E(0), I(0)$ (atau $I(0)$ dengan $E(0) \approx \frac{\gamma}{\sigma}I(0)$) (6–7) | Sama dengan M2 (6–7), karena $p_1, p_2, \varepsilon_1, \varepsilon_2$ **dijangkarkan** dari WUENIC & literatur |
| **Peran dalam Studi** | Model pembanding *baseline* | Model pembanding berstruktur laten | **Kandidat model utama** untuk menjawab `RQ-2`–`RQ-4` |

### 4.3 Definisi Variabel Keadaan, Parameter, dan Konsistensi Dimensi

Seluruh sistem ODE menggunakan satuan waktu **hari** ($\text{d}$), dengan $N(t) = S + V_1 + V_2 + E + I + R$ (untuk M3).

#### Tabel 1. Variabel Keadaan (*State Variables*)
| Simbol | Definisi Epidemiologis | Satuan | Model |
| :---: | :--- | :---: | :--- |
| $S(t)$ | Individu rentan tanpa vaksinasi (*unvaccinated susceptible*) | jiwa | M1, M2, M3 |
| $V_1(t)$ | Individu penerima MCV1 saja (proteksi parsial $\varepsilon_1$) | jiwa | M3 |
| $V_2(t)$ | Individu penerima MCV1 + MCV2 (proteksi tinggi $\varepsilon_2$) | jiwa | M3 |
| $E(t)$ | Individu terpapar dalam masa laten (terinfeksi, belum menular) | jiwa | M2, M3 |
| $I(t)$ | Individu infeksius aktif (menular) | jiwa | M1, M2, M3 |
| $R(t)$ | Individu pulih dengan imunitas seumur hidup | jiwa | M1, M2, M3 |

#### Tabel 2. Parameter Model, Nilai Jangkar (*Fixed/Prior*), dan Parameter Terestimasi
| Simbol | Definisi | Satuan | Nilai / Rentang | Status Estimasi | Sumber |
| :---: | :--- | :---: | :---: | :--- | :--- |
| $\Lambda, \mu$ | Laju rekrutmen demografis ($\Lambda = \mu N_0$) & mortalitas alami ($\mu = 1/(71{,}5 \times 365{,}25)$) | jiwa/hari, $\text{hari}^{-1}$ | $\mu = 3{,}832 \times 10^{-5}\ \text{hari}^{-1}$ | **Dijangkarkan** | BPS (usia harapan hidup ~71,5 thn) |
| $\sigma$ | Laju progresi laten $\to$ infeksius ($1/9\text{ hari}$) | $\text{hari}^{-1}$ | $0{,}1111$ (rentang $0{,}10\text{–}0{,}125$) | **Dijangkarkan** | `LIT-033`, `LIT-034` |
| $\gamma$ | Laju pemulihan infeksius $\to$ pulih ($1/8\text{ hari}$) | $\text{hari}^{-1}$ | $0{,}1250$ | **Dijangkarkan** | `LIT-034` |
| $p_1$ | Cakupan MCV1 kohort (rata-rata WUENIC 2017–2019) | tak berdimensi | $0{,}890$ ($0{,}88\text{–}0{,}90$) | **Dijangkarkan** (data) | `wuenic_idn.pdf` (2017–2019) |
| $p_2$ | Cakupan MCV2 kohort (rata-rata WUENIC 2017–2019) | tak berdimensi | $0{,}670$ ($0{,}63\text{–}0{,}71$) | **Dijangkarkan** (data) | `wuenic_idn.pdf` (2017–2019) |
| $\varepsilon_1$ | Efikasi MCV1 usia 9 bulan (reduksi kerentanan) | tak berdimensi | $0{,}840$ (IQR $0{,}72\text{–}0{,}95$) | **Dijangkarkan** | `LIT-035`, WHO (2017) |
| $\varepsilon_2$ | Efikasi MCV2 2-dosis (reduksi kerentanan) | tak berdimensi | $0{,}941$ (IQR $0{,}883\text{–}0{,}983$) | **Dijangkarkan** | `LIT-035` |
| $\beta_0$ | Laju transmisi efektif rata-rata | $\text{hari}^{-1}$ | $> 0$ (dicari) | **Diestimasi** | Kalibrasi Stage 5 |
| $\beta_1$ | Amplitudo *seasonal forcing* | tak berdimensi | $[0, 0{,}8]$ | **Diestimasi** | Kalibrasi Stage 5 |
| $\phi$ | Pergeseran fase musiman (puncak transmisi) | hari | $[0, 365{,}25)$ | **Diestimasi** | Kalibrasi Stage 5 |
| $\rho$ | Pengali observasi (fraksi pelaporan × proporsi suspek) | tak berdimensi | $(0, 1]$ | **Diestimasi** (+ uji sensitivitas) | `LIT-036`, `LIT-009` |
| $\kappa$ | Parameter dispersi *Negative Binomial* | tak berdimensi | $> 0$ | **Diestimasi** | `LIT-038` |

### 4.4 Persamaan Pengatur (*Governing Equations*)

Dengan fungsi transmisi musiman $\beta(t) = \beta_0 \left[1 + \beta_1 \cos\left(\frac{2\pi(t - \phi)}{365{,}25}\right)\right]$ dan $\lambda(t) = \beta(t)\frac{I(t)}{N(t)}$ (satuan $\text{hari}^{-1}$):

#### Model M3: Seasonal $SV_1V_2EIR$ (Kandidat Utama)
Rekrutmen kohort $\Lambda = \mu N_0$ didistribusikan sesuai cakupan MCV1 ($p_1$) dan MCV2 ($p_2 \le p_1$): proporsi $(1-p_1)$ tidak divaksinasi masuk $S$, proporsi $(p_1 - p_2)$ hanya mendapat MCV1 (*dropout* MCV2) masuk $V_1$, dan proporsi $p_2$ mendapat MCV1+MCV2 masuk $V_2$:
$$\begin{aligned}
\frac{dS}{dt} &= \Lambda(1 - p_1) - \lambda(t) S - \mu S \\
\frac{dV_1}{dt} &= \Lambda(p_1 - p_2) - (1 - \varepsilon_1)\lambda(t) V_1 - \mu V_1 \\
\frac{dV_2}{dt} &= \Lambda p_2 - (1 - \varepsilon_2)\lambda(t) V_2 - \mu V_2 \\
\frac{dE}{dt} &= \lambda(t)\big[S + (1 - \varepsilon_1)V_1 + (1 - \varepsilon_2)V_2\big] - (\sigma + \mu)E \\
\frac{dI}{dt} &= \sigma E - (\gamma + \mu)I \\
\frac{dR}{dt} &= \gamma I - \mu R
\end{aligned}$$
*(Model **M2: Seasonal SEIR** diperoleh sebagai kasus khusus dengan menggabungkan $S_{\text{tot}}$ menerima $\Lambda(1 - p_{\text{eff}})$ dan $R$ menerima $\Lambda p_{\text{eff}}$ di mana $p_{\text{eff}} = \varepsilon_1(p_1 - p_2) + \varepsilon_2 p_2$. Model **M1: Seasonal SIR** diperoleh dari M2 dengan meniadakan kompartemen $E$ sehingga $\lambda(t) S_{\text{tot}}$ langsung masuk ke $I$.)*

#### Kondisi Awal ($t = 0$: 1 Januari 2017)
Untuk menjaga parsimoni, proporsi awal $S(0), V_1(0), V_2(0)$ disetel di sekitar profil imunitas historis ($1 - p_1$, $p_1 - p_2$, $p_2$ dikalikan $(N_0 - E(0) - I(0) - R_{\text{nat}}(0))$), sedangkan $I(0)$ (dan $E(0) = \frac{\gamma}{\sigma} I(0)$ pada kondisi kuasi-stasioner awal) diestimasi dari data bulan awal 2017.

#### Model Observasi Insidensi Bulanan
Untuk setiap bulan kalender ke-$k$ pada interval $[t_{k-1}, t_k]$ (panjang tepat hari kalender bulan tersebut):
$$\mu_{\text{obs}}(t_k) = \rho \int_{t_{k-1}}^{t_k} \sigma E(t)\,dt \quad \text{(M2/M3)}, \qquad \mu_{\text{obs}}(t_k) = \rho \int_{t_{k-1}}^{t_k} \beta(t)\frac{S(t)I(t)}{N(t)}\,dt \quad \text{(M1)}$$
$$C_{\text{obs}}(t_k) \sim \text{NegativeBinomial}\big(\mu_{\text{obs}}(t_k), \kappa\big), \qquad \text{Var}[C_{\text{obs}}(t_k)] = \mu_{\text{obs}}(t_k) + \frac{\mu_{\text{obs}}(t_k)^2}{\kappa}$$
Titik Desember 2018 ($k = 24$, $n = 16$) **dikecualikan dari fungsi *log-likelihood*** (*censored*) sesuai `DEC-009` dan `DEC-010`, namun tetap ditampilkan pada plot dan diuji sensitivitasnya.

### 4.5 Penurunan Analitik $R_0$ dan $R_c$ (Next-Generation Matrix)

**Asumsi Eksplisit Penurunan**: (1) Sistem otonom dievaluasi pada rata-rata musiman $\bar{\beta} = \beta_0$; (2) Populasi total konstan $N(t) = N_0$ ($\Lambda = \mu N_0$, kematian akibat campak diabaikan pada skala populasi); (3) Pencampuran homogen (*homogeneous mixing*).

Pada **Disease-Free Equilibrium (DFE)** untuk M3 ($E^* = I^* = R^* = 0$):
$$\frac{S^*}{N_0} = 1 - p_1, \qquad \frac{V_1^*}{N_0} = p_1 - p_2, \qquad \frac{V_2^*}{N_0} = p_2$$
Fraksi kerentanan efektif di DFE adalah:
$$S_{\text{eff}}(p_1, p_2) = (1 - p_1) + (1 - \varepsilon_1)(p_1 - p_2) + (1 - \varepsilon_2)p_2 = 1 - \varepsilon_1 p_1 - (\varepsilon_2 - \varepsilon_1)p_2$$
Untuk sub-sistem terinfeksi $(E, I)$, matriks infeksi baru $F$ dan matriks transisi $V$ di DFE adalah:
$$F = \begin{pmatrix} 0 & \beta_0 S_{\text{eff}}(p_1, p_2) \\ 0 & 0 \end{pmatrix}, \qquad V = \begin{pmatrix} \sigma + \mu & 0 \\ -\sigma & \gamma + \mu \end{pmatrix}$$
Invers $V^{-1}$ dan matriks generasi berikutnya $K = F V^{-1}$ menghasilkan jari-jari spektral (**Control Reproduction Number** $R_c$):
$$R_c = \rho(F V^{-1}) = \underbrace{\frac{\beta_0 \sigma}{(\sigma + \mu)(\gamma + \mu)}}_{R_0\ \text{intrinsik}} \cdot \Big[1 - \varepsilon_1 p_1 - (\varepsilon_2 - \varepsilon_1)p_2\Big]$$
*(Untuk M1 [SIR], $R_0^{\text{SIR}} = \frac{\beta_0}{\gamma + \mu}$ dan $R_c^{\text{SIR}} = R_0^{\text{SIR}}(1 - p_{\text{eff}})$. Seluruh persamaan diverifikasi 100% secara simbolik melalui `04_MATHEMATICAL_MODEL/verify_ngm.py`.)*

---

## 5. Interpretation

1. **Pemisahan Tegas $R_0$ Intrinsik vs $R_c$**: Persamaan $R_c = R_0 [1 - \varepsilon_1 p_1 - (\varepsilon_2 - \varepsilon_1)p_2]$ langsung menjelaskan mekanisme epidemiologis Indonesia: dengan rata-rata WUENIC 2017–2019 ($p_1 = 0{,}89$, $p_2 = 0{,}67$, $\varepsilon_1 = 0{,}84$, $\varepsilon_2 = 0{,}941$), fraksi kerentanan efektif di DFE masih sebesar $S_{\text{eff}} \approx 0{,}230$ (23,0%), yang pada penyakit ber-$R_0$ tinggi seperti campak sudah cukup untuk mempertahankan transmisi endemik/musiman ($R_c \ge 1$).
2. **Alasan Mengapa M3 Tetap Teridentifikasi**: Karena parameter biologis ($\sigma, \gamma, \mu$) dan parameter vaksin ($p_1, p_2, \varepsilon_1, \varepsilon_2$) dijangkarkan dari literatur & WUENIC, jumlah parameter bebas M3 sama persis dengan M2 (6–7 parameter), sehingga menghindari jebakan *over-parameterization* (`LIT-039`).

---

## 6. Limitations

1. **Pencampuran Homogen (*Homogeneous Mixing*)**: Model tidak memisahkan kelompok umur atau kontak sekolah secara eksplisit karena data bulanan provinsi tidak terstratifikasi umur per bulan.
2. **Definisi Kasus *Suspek* pada Pengali $\rho$**: Nilai $\rho$ dalam kalibrasi nasional menggabungkan *under-reporting* dan proporsi non-campak (rubela/negatif) dalam kasus suspek; hal ini wajib didiskusikan transparan dan diuji sensitivitasnya pada Stage 6–7.
3. **Aproksimasi Otonom untuk $R_c$**: Rumus NGM di atas mengevaluasi $R_c$ pada $\bar{\beta} = \beta_0$; pada Stage 5–6 kita juga akan mengevaluasi $R_{\text{eff}}(t)$ sesaat (*time-varying*) menggunakan $\beta(t)$ dan $S_{\text{eff}}(t)/N_0$.

---

## 7. Research Decisions Required

Sebelum menyetujui Stage 4 dan melangkah ke **Stage 5 — Computational Implementation**, peneliti dimohon mengonfirmasi:
1. **Persetujuan Struktur Model M1 (SIR), M2 (SEIR), dan M3 ($SV_1V_2EIR$)**: Apakah ketiga model beserta asumsi *leaky susceptibility reduction* dan *seasonal forcing* $\beta(t)$ disetujui untuk diimplementasikan dan dibandingkan di Stage 5?
2. **Persetujuan Penjangkaran Parameter Biologis & Model Observasi *Negative Binomial***: Apakah peneliti menyetujui penjangkaran ($\sigma = 1/9\text{ d}^{-1}$, $\gamma = 1/8\text{ d}^{-1}$, $\varepsilon_1 = 0{,}84$, $\varepsilon_2 = 0{,}941$, $\mu = 3{,}832 \times 10^{-5}\text{ d}^{-1}$) serta penggunaan *likelihood* *Negative Binomial* (dengan sensor Des 2018)?

---

## 8. Files Created or Modified

| Status | Jalur Berkas | Keterangan |
| :--- | :--- | :--- |
| **Dibuat** | `04_MATHEMATICAL_MODEL/verify_ngm.py` | Skrip SymPy untuk verifikasi simbolik DFE, matriks $F, V$, dan rumus tertutup $R_0, R_c$ (M1, M2, M3). |
| **Dibuat** | `04_MATHEMATICAL_MODEL/stage_4_report.md` | Laporan lengkap pengembangan model matematis Stage 4 (format 10 bagian baku). |
| **Dimodifikasi** | `research_config.yaml` & `09_RESEARCH_LOG/progress.md` | Memperbarui Stage 4 $\to$ `PENDING APPROVAL`; Stage 5–8 tetap `LOCKED`. |

---

## 9. Recommendation for Next Stage

Apabila laporan Stage 4 disetujui (`APPROVE`), tahap berikutnya adalah **STAGE 5 — COMPUTATIONAL IMPLEMENTATION (`05_COMPUTATIONAL/`)** untuk:
1. Mengimplementasikan solver ODE (`scipy.integrate.solve_ivp`) dan estimator *Negative Binomial MLE* (optimasi multi-start) secara modular di `05_COMPUTATIONAL/src/` (memisahkan simulasi dari estimasi parameter sesuai `AGENTS.md`).
2. Menjalankan kalibrasi M1, M2, dan M3 pada data nasional Jan 2017 – Mar 2020 (serta uji sensitivitas 2–3 provinsi kontras sesuai `DEC-011`) dan membandingkan *AIC/BIC*.
3. Menyimpan seluruh keluaran parameter dan figur simulasi awal di `05_COMPUTATIONAL/results/`.

---

## 10. Approval Status

**APPROVED**

*(Disetujui oleh peneliti pada 2026-12-22 dengan pilihan fokus utama pada **Model M1 (Seasonal SIR)** [`DEC-012`] serta perintah langsung untuk melanjutkan ke **Stage 5 — Computational Implementation**.)*
