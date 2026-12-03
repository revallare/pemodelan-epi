# Stage Report

**Tahap**: `STAGE 4 — MATHEMATICAL MODEL DEVELOPMENT`  
**Proyek**: `MEASLES-MATHEMATICAL-MODELLING` — *Mathematical Modelling of Measles Transmission in Indonesia*  
**Fokus Wilayah**: Nasional Indonesia (`DEC-005`)  
**Tanggal**: 2026-12-02  
**Berkas Laporan**: `04_MATHEMATICAL_MODEL/stage_4_report.md`  
**Lampiran Verifikasi Analitik-Simbolik**:
- `04_MATHEMATICAL_MODEL/verify_stage4_math.py`
- `04_MATHEMATICAL_MODEL/math_verification_summary.json`

---

## 1. Objective

Mengembangkan kerangka model matematika transmisi campak di Indonesia yang **parsimoni, konsisten secara biologis dan dimensional, serta teridentifikasi secara praktis (*practically identifiable*)** untuk jendela kalibrasi **60 bulan (`2017-01` s.d. `2021-12`)** dan simulasi skenario imunisasi **2022–2025/2026**, sesuai mandat `AGENTS.md` Bagian 4 Tahap 4 dan prinsip kesederhanaan yang ditetapkan pada `DEC-011`–`DEC-013`:
1. Menetapkan **Pertanyaan Penelitian Final (`RQ-1`–`RQ-4`)** dan tujuan model berdasarkan bukti literatur Stage 1B, audit data Stage 2, dan temuan EDA Stage 3.
2. Membandingkan kesesuaian **SIR (`M1`)**, **SEIR (`M2`)**, dan **ekstensi dua-dosis parsimoni $SV_1V_2EIR$ (`M3`)** beserta tangga mekanisme bertingkat (`B0`–`B3`).
3. Mendefinisikan seluruh variabel keadaan, parameter terjangkar, parameter terestimasi, satuan waktu/dimensi, asumsi, dan kondisi awal ($t=0$: Januari 2017).
4. Menurunkan sistem persamaan diferensial biasa (ODE) dan persamaan pengamatan insidensi bulanan (`Negative Binomial` + $\rho_{\text{eff}}$), lalu memverifikasi hukum kekekalan dan invariansi kepositifan.
5. Menurunkan **Basic Reproduction Number ($R_0$)**, **Control Reproduction Number ($R_c$)**, dan **indeks sensitivitas maju ternormalisasi ($\Upsilon_p^{R_c}$)** secara analitik melalui metode *Next-Generation Matrix* (NGM) di bawah asumsi yang dinyatakan secara eksplisit.
6. Menyerahkan spesifikasi lengkap model ini untuk ditinjau dan disetujui peneliti (**belum dikunci/diselesaikan sebelum persetujuan peneliti**).

---

## 2. Materials and Sources

Seluruh konstruksi model Stage 4 berlandaskan secara ketat pada keluaran Stage 1B–Stage 3 (tanpa modifikasi berkas sumber asli di `00_SOURCE_DATA/`):

1. **Jangkar Literatur Biologis & Metodologis (Stage 1B — `01_LITERATURE_REVIEW/stage_1_report.md` & `literature_matrix.csv`)**:
   - Masa laten & inkubasi: `LIT-033` (Lessler et al., 2009: inkubasi median 12,5 hari, 95% CI 11,8–13,3) dan `LIT-034` (Moss, 2017: penularan dimulai ~4 hari sebelum ruam $\Rightarrow$ masa laten $1/\sigma \approx 8\text{--}10$ hari).
   - Masa infeksius: `LIT-034` (Moss, 2017: $\pm 4$ hari sekitar muncul ruam $\Rightarrow$ $1/\gamma \approx 8$ hari; pembanding konvensi diskret 14 hari pada `LIT-014`, `LIT-036`).
   - Efikasi/efektivitas vaksin MCV1 & MCV2: `LIT-035` (Uzicanin & Zimmerman, 2011) dan WHO Position Paper (2017): $\varepsilon_1 = 0{,}840$ untuk MCV1 usia 9–11 bulan (terverifikasi kartu/lab; median mentah 0,770) dan $\varepsilon_2 = 0{,}941$ untuk 2 dosis (MCV2).
   - Justifikasi model kompartemen & pembanding Indonesia: `LIT-001` (Fakhruddin et al., 2020 — SIHR Jakarta), `LIT-002` (Aldila et al., 2025), `LIT-003` (Rahmayani et al., 2021 — $SV_1V_2EIR$ Jakarta), `LIT-018` (Tilahun et al., 2020), `LIT-023` (Xue et al., 2020 — ODE bulanan China), `LIT-027` (Plans-Rubió, 2020 — ambang $p_c$), `LIT-032` (Guerra et al., 2017) & `LIT-025` (Fu et al., 2026) tentang variabilitas $R_0$.
   - Kaidah model observasi & identifiabilitas: `LIT-038` (King et al., 2015 — wajib mencocokkan insidensi per interval dengan likelihood cacahan, dilarang mencocokkan kurva kumulatif), `LIT-039` (Roosa & Chowell, 2019 — prinsip parsimoni untuk menjaga *practical identifiability*), `LIT-024` (Leung & Ferrari, 2025 — kehati-hatian jadwal MCV1 9 bulan), serta `LIT-009` & `LIT-010` tentang *under-reporting* dan kontaminasi rubela pada surveilans Indonesia.
2. **Dataset Teraudit & Temuan EDA (Stage 2–3 — `02_DATA_AUDIT/processed_data/`, `03_EDA/stage_3_report.md`)**:
   - Seri kalibrasi utama: `measles_national_monthly_2017_2021.csv` (**60 titik bulanan penuh**, total `38.665` kasus suspek; `2017-01 = 2.505` kasus).
   - Populasi nasional BPS (`population_provincial_2017_2026.csv`): `261.890.900` (2017) s.d. `272.682.500` (2021), berlanjut hingga `287.198.400` (2026).
   - Target kohort bayi (*surviving infants*) Kemenkes (`kemenkes_immunization_province_2017_2021.csv`): rata-rata 2017–2020 sebesar `0,017645 thn⁻¹` (`0,001470 bln⁻¹`; catatan: data target 2021 menyusut artifisial 6% menurut `wuenic_idn.pdf` hal. 21 sehingga dikecualikan dari rata-rata laju kelahiran).
   - Cakupan imunisasi rutin nasional (`wuenic_indonesia_mcv_2014_2025.csv`, `DEC-009`): seri pra-2017 (`2014–2016` rata-rata MCV1 `87,0%`, MCV2 `38,0%`), seri kalibrasi `2017–2021` (MCV1 `90% → 72%`, MCV2 `63% → 53%`), dan seri skenario `2022–2025` (MCV1 `92%, 82%, 85%, 85%`; MCV2 `71%, 69%, 82%, 78%`).
   - Penanda jendela empiris Stage 3 (`03_EDA/eda_summary.json`): musiman 2017–2019 signifikan ($H = 28{,}11, p = 0{,}0031$; puncak Jan `1,77x`), fase kampanye MR massal (`2017` Jawa & `2018` Luar Jawa, `DEC-012`), serta kejatuhan ekstrem masa COVID-19 `Apr 2020–Sep 2021` (Mann-Whitney $p = 1{,}47 \times 10^{-8}$, `DEC-011`).

---

## 3. Methods

Perancangan model pada Stage 4 menggunakan empat prinsip metodologis utama:
1. **Prinsip Parsimoni Maksimal (`DEC-011` & Arahan Peneliti)**:
   - Menjangkarkan seluruh parameter biologis yang sudah mapan ($1/\sigma, 1/\gamma, \varepsilon_1, \varepsilon_2$) serta laju demografi/cakupan rutin ($b, N(t), c_1(t), c_2(t)$) dari data dan literatur Stage 1B–3, sehingga jumlah parameter bebas yang diestimasi pada Stage 5 dibatasi menjadi **hanya 3 s.d. 7 parameter inti (+1 parameter dispersi cacahan)** pada **60 observasi bulanan** (rasio $\approx 8{,}6\text{--}10$ data per parameter bebas, aman bagi *practical identifiability* per `LIT-039`).
   - Membandingkan model dalam **hierarki bersarang (*nested*)**: `M1 (SIR)` vs `M2 (SEIR)` vs `M3 (SV₁V₂EIR)`, dipadukan dengan tangga kompleksitas mekanisme `B0` (dasar otonom) $\to$ `B1` (+ musiman $\beta(t)$) $\to$ `B2` (+ pulsa SIA 2017–2018) $\to$ `B3` (+ 1 pengali rezim pandemi COVID-19).
2. **Normalisasi Proporsi Berbasis Populasi BPS Terukur**:
   - Setiap kompartemen dinyatakan dalam proporsi tak berdimensi $x_j(t) = X_j(t) / N(t) \in [0, 1]$ ($\sum_j x_j = 1$) agar skala numerik seragam dan bebas kekakuan skala $10^8$, lalu dikalikan kembali dengan lintasan populasi BPS $N(t)$ pada persamaan observasi insidensi bulanan $\mathbb{E}[C_{\text{obs}}(k)]$.
3. **Verifikasi Analitik & Simbolik-Numerik Independen ([`verify_stage4_math.py`](verify_stage4_math.py))**:
   - Memverifikasi hukum kekekalan ($\sum \dot{x}_j = 0$), invariansi daerah positif ($\mathbb{R}^n_{\ge 0}$), kesesuaian analitik vs numerik *Next-Generation Matrix* (NGM) $K = FV^{-1}$ pada DFE, nilai eigen Jacobian penuh $6\times 6$, pergeseran ambang periodik (*Floquet monodromy*) akibat musiman, serta uji beda hingga untuk indeks sensitivitas ternormalisasi $\Upsilon_p^{R_c}$.
4. **Pemisahan Ketat Proses Transmisi Laten dan Model Observasi (`LIT-038`, `DEC-013`)**:
   - Tidak menyamakan kasus suspek terlapor $C_{\text{obs}}(k)$ dengan prevalensi aktif $I(t)$ dan tidak mencocokkan kurva kumulatif. Kasus bulanan dihubungkan dengan integral fluks kasus baru per bulan dikalikan satu skalar pelaporan efektif $\rho_{\text{eff}}$ dalam distribusi cacahan *Negative Binomial*.

---

## 4. Results

### 4.1 Pertanyaan Penelitian Final (`RQ-1`–`RQ-4`) dan Tujuan Model

Mengacu pada hasil audit data Stage 2 (`DEC-005`–`DEC-010`) dan pola EDA Stage 3 (`DEC-011`–`DEC-013`), kandidat pertanyaan penelitian dari Stage 1B difinalkan ke tingkat **Nasional Indonesia** sebagai berikut:

- **RQ-1 (Dinamika Empiris & Celah Kekebalan — *Terjawab pada Stage 3, Terintegrasi ke Stage 4–5*)**: Bagaimana pola temporal bulanan kasus suspek campak nasional (2017–2021), pergeseran struktur umur dan positif lab KLB, serta perkembangan celah cakupan rutin WUENIC MCV1 dan MCV2 (2014–2025) terhadap ambang eliminasi WHO ($\ge 95\%$)?
- **RQ-2 (Seleksi Struktur Model Parsimoni)**: Pada data deret waktu bulanan nasional Indonesia (2017–2021), apakah model dengan kompartemen laten (`M2: SEIR`) dan pemisahan dua dosis imunisasi (`M3: SV₁V₂EIR`) memberikan kecocokan dan daya jelaskan mekanistik yang lebih baik dibandingkan `M1: SIR` tanpa kehilangan *practical identifiability* (`AIC/BIC`, diagnostik residual, dan *parametric bootstrap*)?
- **RQ-3 (Estimasi Parameter Transmisi, $R_0$/$R_c$, & Rezim Observasi)**: Di bawah asumsi model terpilih yang menghubungkan insidensi laten ke kasus suspek bulanan melalui fraksi pelaporan efektif gabungan $\rho_{\text{eff}}$ serta pengali disrupsi pandemi $\kappa_{\text{cov}}$ (`Apr 2020–Sep 2021`), berapakah estimasi laju transmisi $\beta_0$, $R_0$ intrinsik, dan $R_c / R_t(t)$ Indonesia, serta seberapa sensitif estimasi tersebut terhadap rentang kontaminasi rubela pada data KLB (`~10%–67%` positif campak)?
- **RQ-4 (Sensitivitas & Skenario Penutupan Celah MCV1/MCV2 2022–2026)**: Parameter manakah yang paling memengaruhi $R_c$ dan insidensi kumulatif melalui analisis sensitivitas lokal ($\Upsilon_p^{R_c}$) dan global (`LHS-PRCC`), dan kombinasi cakupan MCV1–MCV2 manakah yang diperlukan pada kondisi Indonesia pasca-2021 untuk menekan $R_c < 1$ dan mencegah resurgensi?

---

### 4.2 Perbandingan Struktur Model Bertingkat (`M1` vs `M2` vs `M3`)

Ketiga model dirancang sebagai **keluarga bersarang yang sangat ramping** dengan satuan waktu **bulan** ($t \in [0, 60]$ untuk kalibrasi `2017-01` s.d. `2021-12`):

| Kode Model | Struktur Kompartemen | Jumlah Persamaan Independen | Mekanisme Vaksinasi & Efikasi | Kelebihan Utama | Keterbatasan & Peran dalam Studi |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **`M1: SIR`** | $S, I, R$ | 2 ODE ($r = 1 - s - i$) | Teragregasi saat rekrutmen via proteksi efektif kohor $p_{\text{eff}}(t) = \varepsilon_1(c_1-c_2) + \varepsilon_2 c_2$ | Paling sederhana; risiko *overfitting* terendah. | Mengabaikan masa laten $1/\sigma \approx 9$ hari yang sebanding dengan masa infeksius $1/\gamma \approx 8$ hari (`LIT-034`), sehingga mendistorsi *generation time*. **Peran**: *Baseline* pembanding biologis. |
| **`M2: SEIR`** | $S, E, I, R$ | 3 ODE ($r = 1 - s - e - i$) | Sama seperti `M1`: proteksi efektif rutin $p_{\text{eff}}(t)$ masuk langsung ke $R$; SIA menurunkan $S \to R$ | Memisahkan fase laten $E$ dan infeksius $I$ sesuai biologi campak dengan jumlah parameter bebas **sama persis** dengan `M1`. | Menggabungkan anak tanpa vaksin dan anak penerima 1 dosis ($V_1$) ke dalam rata-rata proteksi statis, sehingga efek kejar dosis ke-2 pada anak *dropout* ($V_1 \to V_2$ saat SIA atau kebijakan MCV2) tidak terisolasi. **Peran**: Pembanding laten langsung terhadap `M3`. |
| **`M3: SV₁V₂EIR`** *(Kandidat Utama)* | $S, V_1, V_2, E, I, R$ | 5 ODE ($r = 1 - s - v_1 - v_2 - e - i$) | Memisahkan **tanpa vaksin ($S$)**, **MCV1 saja ($V_1$, kerentanan sisa $1-\varepsilon_1$)**, dan **MCV1+MCV2 ($V_2$, kerentanan sisa $1-\varepsilon_2$)**; SIA memindahkan $S, V_1 \to V_2$ | Merepresentasikan langsung kebijakan 2 dosis Indonesia (MCV1 usia 9 bln $\varepsilon_1=0{,}84$ vs MCV2 $\varepsilon_2=0{,}941$), memodelkan efek *dropout* $(c_1 - c_2)$ serta target kampanye SIA secara eksplisit **tanpa menambah parameter bebas optimasi**. | Mengasumsikan pencampuran homogen non-usia dan menyederhanakan penundaan usia imunisasi 9 bln/18 bln menjadi alokasi kohor saat rekrutmen. **Peran**: Kandidat utama untuk `RQ-2` s.d. `RQ-4`. |

Diagram alur kompartemen model kandidat utama **`M3 (SV₁V₂EIR)`** ditampilkan di bawah ini:

```mermaid
flowchart LR
    B1["Rekrutmen b*(1 - c1(t))"] --> S["S (Rentan Tanpa Vaksin)"]
    B2["Rekrutmen b*(c1(t) - c2(t))"] --> V1["V1 (MCV1 Saja, sisa rentan 1 - eps1)"]
    B3["Rekrutmen b*c2(t)"] --> V2["V2 (MCV1+MCV2, sisa rentan 1 - eps2)"]

    S -- "SIA u_SIA(t)" --> V2
    V1 -- "SIA u_SIA(t)" --> V2

    S -- "Infeksi lambda(t)*s" --> E["E (Laten Terpapar)"]
    V1 -- "Infeksi terobosan (1 - eps1)*lambda(t)*v1" --> E
    V2 -- "Infeksi terobosan (1 - eps2)*lambda(t)*v2" --> E

    E -- "Progresi sigma*e" --> I["I (Infeksius)"]
    I -- "Pemulihan gamma*i" --> R["R (Kebal Alami Seumur Hidup)"]
    I -. "Observasi rho_eff * int N(t)*sigma*e dt" .-> OBS["C_obs(k) (Kasus Suspek Bulanan)"]
```

*(Catatan: Keluar demografis proporsional $-b\, x_j$ bekerja seragam pada seluruh kompartemen $S, V_1, V_2, E, I, R$ setelah normalisasi terhadap populasi total $N(t)$; lihat penjabaran aljabar pada Sub-bagian 4.4).*

---

### 4.3 Definisi Variabel Keadaan, Parameter Terjangkar, Parameter Bebas, Dimensi, dan Kondisi Awal

#### A. Variabel Keadaan (*State Variables*)
Seluruh variabel dinyatakan dalam **proporsi terhadap populasi nasional $N(t)$** pada waktu $t \in [0, 60]$ (satuan waktu: **bulan**, dengan $t=0$ berkorespondensi dengan awal Januari 2017 dan interval $[k-1, k]$ menyatakan bulan pengamatan ke-$k \in \{1, \dots, 60\}$):

| Simbol | Domain | Definisi & Interpretasi Epidemiologis | Hadir pada Model |
| :---: | :---: | :--- | :---: |
| $s(t) = S(t)/N(t)$ | $[0, 1]$ | Proporsi individu **rentan penuh** yang belum menerima imunisasi campak maupun terinfeksi alami. | `M1`, `M2`, `M3` |
| $v_1(t) = V_1(t)/N(t)$ | $[0, 1]$ | Proporsi individu penerima **1 dosis saja (MCV1 usia 9 bulan, mengalami *dropout* MCV2)** dengan proteksi parsial $\varepsilon_1$ (kerentanan relatif terobosan $\theta_1 = 1 - \varepsilon_1$). | `M3` |
| $v_2(t) = V_2(t)/N(t)$ | $[0, 1]$ | Proporsi individu penerima **2 dosis lengkap (MCV1+MCV2 atau sasaran SIA)** dengan proteksi tinggi $\varepsilon_2$ (kerentanan relatif terobosan $\theta_2 = 1 - \varepsilon_2$). | `M3` |
| $e(t) = E(t)/N(t)$ | $[0, 1]$ | Proporsi individu **terinfeksi laten** (sudah tertular, belum menular dan belum muncul gejala klinis). | `M2`, `M3` |
| $i(t) = I(t)/N(t)$ | $[0, 1]$ | Proporsi individu **infeksius aktif** ($\pm 4$ hari sekitar ruam). **Penegasan integritas**: $i(t)$ dan $N(t)\,i(t)$ adalah *prevalensi aktif*, **bukan** jumlah kasus terlapor bulanan $C_{\text{obs}}(k)$. | `M1`, `M2`, `M3` |
| $r(t) = R(t)/N(t)$ | $[0, 1]$ | Proporsi individu **kebal permanen** (akibat infeksi alami campak seumur hidup; pada `M1`/`M2` kompartemen $R$ juga menyerap kohor terproteksi efektif dari vaksinasi rutin dan SIA). | `M1`, `M2`, `M3` |

#### B. Input & Parameter Terjangkar / Tetap (*Fixed / Anchored Parameters* — `0` Parameter Bebas Tambahan)
Seluruh konversi satuan hari $\to$ bulan menggunakan panjang bulan kalender rata-rata $\Delta_{\text{bln}} = 365{,}25 / 12 = 30{,}4375\text{ hari/bulan}$:

| Simbol | Nilai Terjangkar | Satuan (Konversi) | Sumber Terverifikasi | Catatan / Sensitivitas Stage 6 |
| :---: | :---: | :---: | :--- | :--- |
| $N(t)$ | `261.890.900` (2017) s.d. `272.682.500` (2021); hingga `287.198.400` (2026) | jiwa (tak berdimensi pada skala jiwa) | BPS (`population_provincial_2017_2026.csv`) | Interpolasi kontinu linier antar titik tengah tahun (pusat di bulan ke-6 tiap tahun). |
| $b$ | $0{,}017645\text{ thn}^{-1} = \mathbf{0{,}001470\text{ bln}^{-1}}$ | $\text{bulan}^{-1}$ | Kemenkes & BPS (`surviving_infants / population`, rata-rata 2017–2020) | Tahun 2021 dikecualikan dari rata-rata karena penyebut target menyusut artifisial 6% (`wuenic_idn.pdf` hal. 21). |
| $c_1(t), c_2(t)$ | Bertahap tahunan `WUENIC Estimate`: e.g., `2017 (0,90 / 0,63)`, `2018 (0,89 / 0,67)`, `2019 (0,88 / 0,71)`, `2020 (0,76 / 0,60)`, `2021 (0,72 / 0,53)` | proporsi (tak berdimensi) | `wuenic_indonesia_mcv_2014_2025.csv` (`DEC-009`) | Diperpanjang dengan data 2022–2025 untuk simulasi skenario prospektif; sensitivitas terhadap Kemenkes Administratif di Stage 6. |
| $\sigma$ | $\mathbf{3{,}3819\text{ bln}^{-1}}$ ($1/\sigma = 9{,}0\text{ hari}$) | $\text{bulan}^{-1}$ | `LIT-033` (Lessler 2009), `LIT-034` (Moss 2017) | Rentang uji sensitivitas: $1/\sigma \in [8, 10]\text{ hari}$ ($\sigma \in [3{,}044,\, 3{,}805]\text{ bln}^{-1}$). |
| $\gamma$ | $\mathbf{3{,}8047\text{ bln}^{-1}}$ ($1/\gamma = 8{,}0\text{ hari}$) | $\text{bulan}^{-1}$ | `LIT-034` (Moss 2017: 4 hari pra-ruam s.d. 4 hari pasca-ruam) | Rentang uji sensitivitas: $1/\gamma \in [7, 14]\text{ hari}$ (mencakup konvensi 14 hari `LIT-014`). |
| $\varepsilon_1$ | $\mathbf{0{,}840}$ ($\theta_1 = 1 - \varepsilon_1 = 0{,}160$) | tak berdimensi | `LIT-035` (Uzicanin & Zimmerman 2011), WHO (2017) — MCV1 usia 9–11 bln | Rentang uji sensitivitas: IQR `0,720–0,950` & median mentah `0,770`. |
| $\varepsilon_2$ | $\mathbf{0{,}941}$ ($\theta_2 = 1 - \varepsilon_2 = 0{,}059$) | tak berdimensi | `LIT-035` (Uzicanin & Zimmerman 2011) — 2 dosis MCV2 | Rentang uji sensitivitas: IQR `0,883–0,983`. |

#### C. Parameter Bebas yang Diestimasi pada Stage 5 (Maksimal `6–7` Parameter Inti + `1` Dispersi Cacahan)
Mengacu pada `DEC-011`–`DEC-013`, jumlah parameter bebas dijaga tetap minimum agar rasio pengamatan terhadap parameter tetap tinggi ($\approx 8{,}6\text{--}10$ titik bulanan per parameter):

| Simbol | Rentang Fisik Sah | Satuan | Peran & Keterangan Parsimoni | Aktif pada Varian |
| :---: | :---: | :---: | :--- | :---: |
| $\beta_0$ | $(0, 150]$ | $\text{bulan}^{-1}$ | Laju kontak efektif dasar (*baseline effective transmission rate*); menentukan $R_0$ intrinsik. | Semua (`B0–B3`) |
| $\delta$ | $[0, 0{,}85]$ | tak berdimensi | Amplitudo musiman tahunan ($\beta(t) > 0$ terjamin karena $\delta < 1$). | `B1–B3` (`B0`: $\delta=0$) |
| $\phi$ | $[0, 12)$ | $\text{bulan}$ | Fase puncak transmisi musiman dalam siklus 12 bulan (relatif terhadap $t=0$ = Jan 2017). | `B1–B3` |
| $\eta_{\text{SIA}}$ | $[0, 1{,}0]$ | $\text{bulan}^{-1}$ | Laju efektif pemindahan kampanye MR massal (`DEC-012`) selama jendela Fase 1 Jawa (`Ags–Sep 2017`, $t \in [7,9)$) dan Fase 2 Luar Jawa (`Ags–Des 2018`, $t \in [19,24)$). | `B2–B3` (`B0–B1`: $\eta_{\text{SIA}}=0$) |
| $\kappa_{\text{cov}}$ | $(0{,}05, 1{,}0]$ | tak berdimensi | **1 pengali gabungan rezim COVID-19** selama `Apr 2020–Sep 2021` ($t \in [39, 57)$, `DEC-011`), diuji pada supresi transmisi (`R1`: $\beta$) vs supresi pelaporan (`R2`: $\rho$). | `B3` (`B0–B2`: $\kappa_{\text{cov}}=1$) |
| $\rho_{\text{eff}}$ | $(0{,}001, 1{,}0]$ | tak berdimensi | **1 fraksi pelaporan efektif gabungan** pada model observasi (`DEC-013`). | Semua (`B0–B3`) |
| $s_0$ | $(0{,}005, 0{,}30]$ | proporsi (tak berdimensi) | Fraksi rentan tidak tervaksinasi awal ($s(0)$) pada Januari 2017 ($t=0$). | Semua (`B0–B3`) |
| $k_{\text{disp}}$ | $(0{,}1, 10^4]$ | tak berdimensi | Parameter *overdispersion* (*size*) pada distribusi cacahan *Negative Binomial* (`LIT-038`). | Likelihood `NegBin` |

#### D. Kondisi Awal pada $t = 0$ (Januari 2017) tanpa Parameter Bebas Tambahan
Untuk menghindari tambahan 2–4 parameter bebas kondisi awal yang berisiko merusak identifiabilitas (`LIT-039`):
1. **Keadaan infeksius dan laten awal ($e(0), i(0)$)** ditautkan secara konsisten ke observasi bulan pertama (`2017-01`, $C_{\text{obs}}(1) = 2.505$) dan populasi BPS 2017 ($N(0) = 261.890.900$) via asumsi kesetimbangan fluks sesaat ($\sigma e(0) \approx \gamma i(0)$):
   - Untuk `M2 (SEIR)` dan `M3 (SV₁V₂EIR)`:
     $$e(0) = \frac{C_{\text{obs}}(1)}{\rho_{\text{eff}}\, \sigma\, N(0)}, \qquad i(0) = \frac{C_{\text{obs}}(1)}{\rho_{\text{eff}}\, \gamma\, N(0)}$$
   - Untuk `M1 (SIR)` (tanpa $E$): $i(0) = \dfrac{C_{\text{obs}}(1)}{\rho_{\text{eff}}\, \gamma\, N(0)}$.
2. **Keadaan vaksinasi pra-2017 awal pada `M3` ($v_1(0), v_2(0)$)** dijangkarkan langsung menggunakan rata-rata `WUENIC Estimate` 2014–2016 ($\bar{c}_{1,\text{pre}} = 0{,}870$, $\bar{c}_{2,\text{pre}} = 0{,}380$) pada rentang kohor anak target kampanye MR (`9 bln s.d. <15 thn` $\Rightarrow L_{\text{target}} = 14{,}25\text{ thn}$, sehingga $f_{0\text{--}15} = L_{\text{target}}\cdot b_{\text{thn}} = 0{,}25144$ dari populasi):
   $$v_1(0) = (\bar{c}_{1,\text{pre}} - \bar{c}_{2,\text{pre}})\, f_{0\text{--}15} = 0{,}12320, \qquad v_2(0) = \bar{c}_{2,\text{pre}}\, f_{0\text{--}15} = 0{,}09555$$
   dengan sisa kerentanan vaksin pra-2017 $(1-\varepsilon_1)v_1(0) + (1-\varepsilon_2)v_2(0) = 0{,}02535$.
3. **Keadaan rentan & kebal awal**:
   - Pada `M3`: $s(0) = s_0$, dan $r(0) = 1 - s_0 - v_1(0) - v_2(0) - e(0) - i(0)$.
   - Pada `M1` & `M2`: $s(0) = s_0 + 0{,}02535$ (ekuivalen kerentanan efektif awal $s_{\text{eff}}(0)$ agar kondisi awal ketiga model sebanding secara langsung) dan $r(0) = 1 - s(0) - (e(0)) - i(0)$.

---

### 4.4 Penurunan Persamaan Pengatur (*Governing Equations*) & Verifikasi Properti Matematis

#### Langkah 1 — Transformasi dari Skala Jumlah Jiwa ke Proporsi Populasi Terukur
Misalkan $X_j(t)$ adalah jumlah penduduk di kompartemen ke-$j$ dan $N(t) = \sum_j X_j(t)$ adalah total populasi dengan laju rekrutmen *surviving infants* $b$ dan laju keluar alami seragam $\mu(t)$ (kematian akibat campak diabaikan dalam neraca demografi makro karena pada dataset 2017–2021 hanya tercatat total 14 kematian KLB di antara >261 juta penduduk, yaitu $<6 \times 10^{-8}$), sehingga:
$$\frac{dN}{dt} = (b - \mu(t)) N(t)$$
Untuk sembarang proporsi $x_j(t) = X_j(t) / N(t)$, turunan terhadap waktu memenuhi aturan hasil bagi:
$$\frac{dx_j}{dt} = \frac{1}{N}\frac{dX_j}{dt} - \frac{X_j}{N}\cdot\frac{1}{N}\frac{dN}{dt} = \frac{1}{N}\frac{dX_j}{dt} - (b - \mu(t))\,x_j(t)$$
Perhatikan bahwa suku mortalitas alami $-\mu(t)\,x_j(t)$ yang berasal dari $\frac{1}{N}\frac{dX_j}{dt}$ **saling meniadakan tepat** dengan $+\mu(t)\,x_j(t)$ dari suku normalisasi pertumbuhan populasi! Akibatnya, seluruh laju keluar demografis pada skala proporsi disederhanakan secara eksak menjadi $-b\, x_j(t)$ tanpa memerlukan parameter mortalitas terpisah $\mu(t)$.

#### Langkah 2 — Fungsi Penentu Waktu (*Time-Varying Forcing Functions*)
Dengan indikator jendela kampanye MR massal $\mathbb{I}_{\text{SIA}}(t) = 1$ untuk $t \in [7, 9) \cup [19, 24)$ (`Ags–Sep 2017` dan `Ags–Des 2018`, nol di luarnya) dan indikator disrupsi pandemi COVID-19 $\mathbb{I}_{\text{cov}}(t) = 1$ untuk $t \in [39, 57)$ (`Apr 2020–Sep 2021`, nol di luarnya):
- **Laju transmisi musiman adaptif**:
  $$\beta(t) = \beta_0 \cdot \kappa_\beta(t) \cdot \left[1 + \delta \cos\!\left(\frac{2\pi (t - \phi)}{12}\right)\right], \qquad \kappa_\beta(t) = \begin{cases} \kappa_{\text{cov}}, & \text{jika Varian R1 \& } \mathbb{I}_{\text{cov}}(t)=1 \\ 1, & \text{lainnya} \end{cases}$$
- **Laju kampanye SIA parsimoni (`DEC-012`)**:
  $$u_{\text{SIA}}(t) = \eta_{\text{SIA}}\, \mathbb{I}_{\text{SIA}}(t)$$
- **Proteksi kohor efektif rutin (untuk `M1` & `M2`)**:
  $$p_{\text{eff}}(t) = \varepsilon_1\big(c_1(t) - c_2(t)\big) + \varepsilon_2\, c_2(t)$$

#### Langkah 3 — Sistem ODE Lengkap untuk Ketiga Model Kandidat

**1. Model `M1: SIR` (Pembanding Minimal tanpa Fase Laten)**:
$$\begin{aligned}
\frac{ds}{dt} &= b\big(1 - p_{\text{eff}}(t)\big) - \beta(t)\, s\, i - \big(b + u_{\text{SIA}}(t)\big) s \\
\frac{di}{dt} &= \beta(t)\, s\, i - (\gamma + b)\, i \\
\frac{dr}{dt} &= b\, p_{\text{eff}}(t) + \gamma\, i + u_{\text{SIA}}(t)\, s - b\, r
\end{aligned}$$

**2. Model `M2: SEIR` (Pembanding Biologis dengan Fase Laten, Imunisasi Teragregasi)**:
$$\begin{aligned}
\frac{ds}{dt} &= b\big(1 - p_{\text{eff}}(t)\big) - \beta(t)\, s\, i - \big(b + u_{\text{SIA}}(t)\big) s \\
\frac{de}{dt} &= \beta(t)\, s\, i - (\sigma + b)\, e \\
\frac{di}{dt} &= \sigma\, e - (\gamma + b)\, i \\
\frac{dr}{dt} &= b\, p_{\text{eff}}(t) + \gamma\, i + u_{\text{SIA}}(t)\, s - b\, r
\end{aligned}$$

**3. Model `M3: SV₁V₂EIR` (Kandidat Utama Dua-Dosis Parsimoni untuk Indonesia)**:
Dengan kerentanan terobosan relatif $\theta_1 = 1 - \varepsilon_1$ dan $\theta_2 = 1 - \varepsilon_2$, serta gaya infeksi (*force of infection*) $\lambda(t) = \beta(t)\, i(t)$:
$$\begin{aligned}
\frac{ds}{dt} &= b\big(1 - c_1(t)\big) - \lambda(t)\, s - \big(b + u_{\text{SIA}}(t)\big) s \\
\frac{dv_1}{dt} &= b\big(c_1(t) - c_2(t)\big) - \theta_1 \lambda(t)\, v_1 - \big(b + u_{\text{SIA}}(t)\big) v_1 \\
\frac{dv_2}{dt} &= b\, c_2(t) + u_{\text{SIA}}(t)(s + v_1) - \theta_2 \lambda(t)\, v_2 - b\, v_2 \\
\frac{de}{dt} &= \lambda(t)\big(s + \theta_1 v_1 + \theta_2 v_2\big) - (\sigma + b)\, e \\
\frac{di}{dt} &= \sigma\, e - (\gamma + b)\, i \\
\frac{dr}{dt} &= \gamma\, i - b\, r
\end{aligned}$$

#### Langkah 4 — Verifikasi Hukum Kekekalan, Kepositifan, dan Konsistensi Dimensi
1. **Konsistensi dimensi**: Setiap kompartemen $x_j$ tak berdimensi; $c_1, c_2, \varepsilon_1, \varepsilon_2, \theta_1, \theta_2, \delta, \kappa_{\text{cov}}$ tak berdimensi; sedangkan seluruh laju ($\beta_0, b, \sigma, \gamma, u_{\text{SIA}}$) bersatuan $\text{bulan}^{-1}$, sehingga ruas kiri dan ruas kanan seluruh ODE bersatuan konsisten $\text{bulan}^{-1}$.
2. **Hukum kekekalan total massa**: Menjumlahkan seluruh persamaan ODE pada masing-masing model memberikan:
   $$\sum_j \frac{dx_j}{dt} = b\big[(1 - c_1) + (c_1 - c_2) + c_2\big] - b\sum_j x_j = b\left(1 - \sum_j x_j\right) = 0$$
   Uji numerik pada [`verify_stage4_math.py`](verify_stage4_math.py) melintasi 500 vektor acak di simpleks menghasilkan $|\sum \dot{x}_j|_{\max} = 2{,}22\times 10^{-15}$ (`M1`), $3{,}33\times 10^{-15}$ (`M2`), dan $2{,}66\times 10^{-15}$ (`M3`).
3. **Invariansi wilayah positif (*Positively Invariant Region*)**: Pada batas simpleks $\Omega = \{x \in \mathbb{R}_{\ge 0}^n : \sum_j x_j = 1\}$, mengevaluasi setiap kompartemen saat $x_j = 0$ (dengan $c_2 \le c_1 \le 1$, berlaku di seluruh seri WUENIC 2014–2025) memberikan:
   - $\dot{s}|_{s=0} = b(1-c_1) \ge 0$, $\dot{v}_1|_{v_1=0} = b(c_1 - c_2) \ge 0$, $\dot{v}_2|_{v_2=0} = b c_2 + u_{\text{SIA}}(s+v_1) \ge 0$,
   - $\dot{e}|_{e=0} = \beta(t)i(s + \theta_1 v_1 + \theta_2 v_2) \ge 0$, $\dot{i}|_{i=0} = \sigma e \ge 0$, $\dot{r}|_{r=0} = \gamma i \ge 0$.
   Dengan demikian, seluruh lintasan dari $\Omega$ tetap berada di $\Omega$ untuk semua $t \ge 0$ (terverifikasi `boundary_positivity_m3_passed = true`).

---

### 4.5 Persamaan Observasi Insidensi Bulanan & Model Galat Statistik (`DEC-013`, `LIT-038`)

Sesuai kaidah `LIT-038` (King et al., 2015) dan `DEC-013`, model tidak pernah dicocokkan ke jumlah kasus kumulatif maupun disamakan langsung dengan $I(t)$. Nilai ekspektasi jumlah kasus suspek bulanan pada bulan kalender ke-$k \in \{1, \dots, 60\}$ ($t \in [k-1, k]$) adalah integral fluks kasus baru dikalikan populasi BPS $N(t)$ dan faktor pelaporan efektif $\rho(t)$:
$$\mu_k = \mathbb{E}[C_{\text{obs}}(k)] = \rho(t_k) \int_{k-1}^{k} N(t)\, \Phi_{\text{baru}}(t)\, dt, \qquad \Phi_{\text{baru}}(t) = \begin{cases} \beta(t)\, s(t)\, i(t), & \text{untuk M1 (SIR)} \\ \sigma\, e(t), & \text{untuk M2 (SEIR) \& M3 (SV}_1\text{V}_2\text{EIR)} \end{cases}$$
dengan $\rho(t_k) = \rho_{\text{eff}} \cdot \kappa_{\rho}(t_k)$ di mana:
$$\kappa_\rho(t_k) = \begin{cases} \kappa_{\text{cov}}, & \text{jika Varian R2 \& } \mathbb{I}_{\text{cov}}(t_k)=1 \\ 1, & \text{lainnya} \end{cases}$$
*(Di Stage 5, **Varian R0** [$\kappa_{\text{cov}}=1$], **Varian R1** [$\kappa_{\text{cov}}$ menekan transmisi $\beta$], dan **Varian R2** [$\kappa_{\text{cov}}$ menekan pelaporan $\rho$] dibandingkan langsung melalui AIC/BIC tanpa menambah jumlah parameter bebas!)*

Untuk data cacahan surveilans bulanan yang bervarians jauh lebih besar daripada rata-ratanya (*overdispersion*), digunakan model galat **Negative Binomial**:
$$C_{\text{obs}}(k) \sim \text{NegBin}(\mu_k,\, k_{\text{disp}}), \qquad \text{Var}[C_{\text{obs}}(k)] = \mu_k + \frac{\mu_k^2}{k_{\text{disp}}}$$
dengan fungsi *log-likelihood* yang akan dimaksimalkan pada Stage 5:
$$\ell(\theta) = \sum_{k=1}^{60} \left[ \ln\Gamma(C_k + k_{\text{disp}}) - \ln\Gamma(k_{\text{disp}}) - \ln(C_k!) + k_{\text{disp}}\ln\!\left(\frac{k_{\text{disp}}}{k_{\text{disp}} + \mu_k}\right) + C_k\ln\!\left(\frac{\mu_k}{k_{\text{disp}} + \mu_k}\right) \right]$$

---

### 4.6 Penurunan Analitik $R_0$, $R_c$, dan Indeks Sensitivitas di Bawah Asumsi Eksplisit

#### Asumsi Eksplisit untuk Penurunan Bentuk Tertutup (*Closed-Form Threshold*)
Rumus $R_0$ dan $R_c$ berikut diturunkan dan **berlaku sah hanya di bawah lima asumsi eksplisit berikut**:
1. Sistem berada pada rezim **otonom konstan** ($\beta(t) \equiv \bar{\beta} = \beta_0$, i.e., $\delta = 0$ atau rata-rata siklus tahunan $\frac{1}{12}\int_0^{12}\beta(t)\,dt$; di luar jendela pandemi $\kappa_{\text{cov}} = 1$ dan di luar pulsa SIA $u_{\text{SIA}} = 0$).
2. Cakupan imunisasi rutin konstan pada tingkat kebijakan $(c_1, c_2)$ dengan $0 \le c_2 \le c_1 \le 1$.
3. Pencampuran homogen nasional (*homogeneous mixing*) tanpa heterogenitas spasial antar-provinsi ataupun matriks kontak antar-usia.
4. Efikasi vaksin bersifat *leaky* konstan sepanjang waktu ($\theta_1 = 1 - \varepsilon_1$, $\theta_2 = 1 - \varepsilon_2$) tanpa *waning immunity*.
5. Rekrutmen populasi dan laju keluar demografis setara pada rasio proporsi dengan laju konstan $b > 0$.

#### Langkah 1 — Titik Ekuilibrium Bebas Penyakit (*Disease-Free Equilibrium / DFE*)
Menetapkan $e^* = 0, i^* = 0$ dan menyamakan semua ruas kanan ODE pada `M3` ke nol:
$$b(1-c_1) - b s^* = 0 \implies s^* = 1 - c_1$$
$$b(c_1 - c_2) - b v_1^* = 0 \implies v_1^* = c_1 - c_2$$
$$b c_2 - b v_2^* = 0 \implies v_2^* = c_2, \qquad r^* = 0$$
Sehingga vektor DFE eksak adalah $E_0 = (1-c_1,\; c_1-c_2,\; c_2,\; 0,\; 0,\; 0)$. Kerentanan efektif total pada DFE adalah:
$$s_{\text{eff}}^* = s^* + \theta_1 v_1^* + \theta_2 v_2^* = (1 - c_1) + (1 - \varepsilon_1)(c_1 - c_2) + (1 - \varepsilon_2)c_2 = 1 - \varepsilon_1(c_1 - c_2) - \varepsilon_2 c_2$$

#### Langkah 2 — Konstruksi Matriks Generasi Berikutnya (*Next-Generation Matrix*, $K = FV^{-1}$)
Untuk subsistem kompartemen terinfeksi $\mathbf{z} = (e, i)^\top$ pada `M3` (dan `M2`, di mana $s^*$ pada `M2` sama dengan $1 - p_{\text{eff}} = s_{\text{eff}}^*$):
$$\frac{d\mathbf{z}}{dt} = \mathcal{F}(\mathbf{z}) - \mathcal{V}(\mathbf{z}) = \begin{pmatrix} \beta_0(s + \theta_1 v_1 + \theta_2 v_2) i \\ 0 \end{pmatrix} - \begin{pmatrix} (\sigma + b) e \\ -\sigma e + (\gamma + b) i \end{pmatrix}$$
Mengevaluasi matriks Jacobian pada DFE $E_0$:
$$F = \left.\frac{\partial \mathcal{F}}{\partial \mathbf{z}}\right|_{E_0} = \begin{pmatrix} 0 & \beta_0\, s_{\text{eff}}^* \\ 0 & 0 \end{pmatrix}, \qquad V = \left.\frac{\partial \mathcal{V}}{\partial \mathbf{z}}\right|_{E_0} = \begin{pmatrix} \sigma + b & 0 \\ -\sigma & \gamma + b \end{pmatrix}$$
Karena $V$ adalah matriks segitiga bawah berdiagonal positif, inversnya adalah:
$$V^{-1} = \begin{pmatrix} \dfrac{1}{\sigma + b} & 0 \\[8pt] \dfrac{\sigma}{(\sigma + b)(\gamma + b)} & \dfrac{1}{\gamma + b} \end{pmatrix}$$
Maka Matriks Generasi Berikutnya $K = F V^{-1}$ adalah:
$$K = F V^{-1} = \begin{pmatrix} \dfrac{\beta_0\, \sigma\, s_{\text{eff}}^*}{(\sigma + b)(\gamma + b)} & \dfrac{\beta_0\, s_{\text{eff}}^*}{\gamma + b} \\[8pt] 0 & 0 \end{pmatrix}$$

#### Langkah 3 — Rumus Eksak $R_c$, $R_0$, $R_t(t)$, dan Ambang Kestabilan Lokal DFE
1. **Control Reproduction Number ($R_c$)** untuk `M3` dan `M2`:
   $$R_c = \rho(K) = \frac{\beta_0\, \sigma}{(\sigma + b)(\gamma + b)} \Big[ 1 - \varepsilon_1(c_1 - c_2) - \varepsilon_2\, c_2 \Big]$$
   *(Untuk model pembanding **`M1: SIR`**, karena $F = [\beta_0 s_{\text{eff}}^*]$ dan $V = [\gamma + b]$, diperoleh $R_c^{\text{SIR}} = \dfrac{\beta_0}{\gamma + b}\big[1 - \varepsilon_1(c_1 - c_2) - \varepsilon_2 c_2\big]$.)*
2. **Intrinsic Basic Reproduction Number ($R_0$)** (populasi rentan penuh, $c_1 = c_2 = 0 \implies s_{\text{eff}}^* = 1$):
   $$R_0 = \frac{\beta_0\, \sigma}{(\sigma + b)(\gamma + b)}, \qquad R_0^{\text{SIR}} = \frac{\beta_0}{\gamma + b}$$
   Dengan demikian, $R_c = R_0 \cdot s_{\text{eff}}^*$, di mana probabilitas individu terpapar berhasil menjadi infeksius sebelum meninggal alami adalah $\frac{\sigma}{\sigma + b} = \frac{3{,}3819}{3{,}3834} = 0{,}99957$, dan lama tinggal rata-rata di kelas infeksius adalah $\frac{1}{\gamma + b}$.
3. **Instantaneous Effective Reproduction Number ($R_t(t)$)** sepanjang trajektori 2017–2021:
   $$R_t(t) = \frac{\beta(t)\, \sigma}{(\sigma + b)(\gamma + b)} \Big[ s(t) + (1-\varepsilon_1)v_1(t) + (1-\varepsilon_2)v_2(t) \Big]$$
   *(Untuk `M1` dan `M2`, kurung siku pada $R_t(t)$ cukup diganti oleh $s(t)$).*
4. **Verifikasi Kestabilan & Pengaruh Periodisitas Musiman (`Floquet`)**:
   - Uji pada 100 himpunan parameter acak di [`verify_stage4_math.py`](verify_stage4_math.py) membuktikan kesesuaian $R_c$ analitik vs NGM numerik hingga **`4,44 × 10⁻¹⁶`** serta kecocokan **100%** bahwa seluruh bagian real nilai eigen Jacobian $6\times 6$ di $E_0$ bernilai negatif jika $R_c < 1$ (*locally asymptotically stable*) dan muncul nilai eigen positif jika $R_c > 1$.
   - Analisis tambahan matriks monodromi **Floquet** untuk menguji pelonggaran Asumsi 1 ($\delta > 0$) menunjukkan bahwa pergeseran ambang periodik terhadap $R_c$ rata-rata otonom sangat kecil pada musiman moderat (**`+1,15%`** pada $\delta = 0{,}3$ dan **`+5,09%`** pada $\delta = 0{,}6$), membenarkan kegunaan $R_c$ otonom sebagai metrik kebijakan utama sambil tetap mengevaluasi ambang periodik di Stage 5–6.

#### Langkah 4 — Indeks Sensitivitas Maju Ternormalisasi Terhadap $R_c$ ($\Upsilon_p^{R_c} = \frac{\partial R_c}{\partial p}\frac{p}{R_c}$)
Penurunan diferensial langsung atas $R_c$ menghasilkan ekspresi tertutup berikut (diverifikasi terhadap beda hingga pusat dengan galat maksimal `< 2,3 × 10⁻¹⁰`):

| Parameter ($p$) | Rumus Analitik $\Upsilon_p^{R_c}$ | Nilai pada Profil `2019` ($c_1=0{,}88,\, c_2=0{,}71$) | Nilai pada `2021` ($c_1=0{,}72,\, c_2=0{,}53$) | Nilai pada `2025` ($c_1=0{,}85,\, c_2=0{,}78$) | Interpretasi Kebijakan |
| :---: | :--- | :---: | :---: | :---: | :--- |
| $\beta_0$ | $+1$ | $+1{,}000$ | $+1{,}000$ | $+1{,}000$ | Kenaikan 1% laju transmisi menaikkan $R_c$ tepat 1%. |
| $\gamma$ | $-\dfrac{\gamma}{\gamma + b}$ | $-0{,}9996$ | $-0{,}9996$ | $-0{,}9996$ | Pemulihan/isolasi lebih cepat menurunkan $R_c$ hampir proporsional 1:1. |
| $\sigma$ | $+\dfrac{b}{\sigma + b}$ | $+0{,}0004$ | $+0{,}0004$ | $+0{,}0004$ | $R_c$ sangat kebal terhadap ketidakpastian kecil $1/\sigma \in [8,10]$ hari. |
| $b$ | $-\left(\dfrac{b}{\sigma+b}+\dfrac{b}{\gamma+b}\right)$ | $-0{,}0008$ | $-0{,}0008$ | $-0{,}0008$ | Efek keluar demografis langsung pada generasi infeksi tunggal dapat diabaikan. |
| **$c_1$ (MCV1)** | $-\dfrac{\varepsilon_1 c_1}{s_{\text{eff}}^*}$ | **$-3{,}909$** | **$-1{,}770$** | **$-3{,}446$** | Tuas paling sensitif: penurunan/peningkatan relatif 1% MCV1 menggeser $R_c$ sebesar **3,4%–3,9%** saat cakupan tinggi. |
| **$c_2$ (MCV2)** | $-\dfrac{(\varepsilon_2 - \varepsilon_1) c_2}{s_{\text{eff}}^*}$ | **$-0{,}379$** | **$-0{,}157$** | **$-0{,}380$** | Elastisitas MCV2 lebih kecil per-persen daripada MCV1 karena efikasi inkremental ($\varepsilon_2-\varepsilon_1=0{,}101$), **namun tetap vital**: jika $c_1=95\%$ dan $c_2=78\%$, $s_{\text{eff}}^*=12{,}3\%$ (tetap di atas $1/R_0$ untuk $R_0 \ge 9$). |
| $\varepsilon_1$ | $-\dfrac{\varepsilon_1 (c_1 - c_2)}{s_{\text{eff}}^*}$ | $-0{,}755$ | $-0{,}467$ | $-0{,}284$ | Menjadi lebih penting bila kesenjangan *dropout* $(c_1 - c_2)$ besar. |
| $\varepsilon_2$ | $-\dfrac{\varepsilon_2 c_2}{s_{\text{eff}}^*}$ | $-3{,}533$ | $-1{,}460$ | $-3{,}542$ | Mencerminkan ketergantungan perlindungan kohor pada proteksi dua dosis penuh. |

---

## 5. Interpretation

1. **Kesederhanaan yang Tetap Menangkap Esensi Masalah Campak Indonesia**:
   - Struktur bersarang `M1 (SIR)` $\to$ `M2 (SEIR)` $\to$ `M3 (SV₁V₂EIR)` menggunakan **parameter bebas estimasi yang sama persis** (`6–7` parameter pada 60 titik bulanan), karena pembedaan biologis ($\sigma$) dan dua dosis vaksinasi ($c_1, c_2, \varepsilon_1, \varepsilon_2$) dijangkarkan langsung ke bukti klinis dan WUENIC.
   - Setiap keputusan desain Stage 3 diterjemahkan langsung tanpa *over-parameterization*: 1 pengali pandemi $\kappa_{\text{cov}}$ (`DEC-011`, menguji mekanisme transmisi vs pelaporan), 1 laju kampanye SIA $\eta_{\text{SIA}}$ (`DEC-012`), dan 1 skalar pelaporan efektif $\rho_{\text{eff}}$ dalam likelihood *Negative Binomial* (`DEC-013`).
2. **Makna Epidemiologis Hasil Sensitivitas Analitik**:
   - Bahkan sebelum menjalankan optimasi Stage 5, analisis NGM sudah membuktikan hal penting: pada cakupan WUENIC 2025 ($c_1 = 0{,}85, c_2 = 0{,}78$), kerentanan efektif kesetimbangan adalah $s_{\text{eff}}^* = 0{,}20722$. Artinya, selama $R_0 > 1 / 0{,}20722 \approx \mathbf{4{,}83}$ — yang pasti terlampaui untuk campak — Indonesia secara struktural masih berada pada rezim $R_c > 1$, dan bahkan $c_1=95\%$ tanpa menaikkan $c_2$ tetap menghasilkan $s_{\text{eff}}^* > 1/R_0$ bagi nilai $R_0$ campak umum.
3. **Kepatuhan Penuh pada Kaidah Integritas Matematis (`AGENTS.md` Bagian 3)**:
   - Persamaan observasi memisahkan secara tegas keadaan infeksius laten $I(t)$ dari kasus suspek bulanan terlapor $C_{\text{obs}}(k)$, serta seluruh dimensi telah diperiksa secara eksak.

---

## 6. Limitations

1. **Asumsi Pencampuran Homogen Nasional (`DEC-005`)**: Model agregat nasional mengabaikan disparitas antar-provinsi (seperti kantong cakupan rendah Aceh 43,8% MCV1 vs Jawa/Bali dalam temuan Stage 3) maupun heterogenitas matriks kontak antar-kelompok umur (`LIT-014`, `LIT-026`). Penurunan $R_c < 1$ di model agregat nasional merupakan syarat perlu, namun belum menjamin eliminasi merata di setiap provinsi (`LIT-027`).
2. **Aproksimasi Waktu Pemberian MCV1 (9 Bulan) & MCV2 (18–24 Bulan) pada Rekrutmen (`LIT-024`)**: Karena model menjaga kesederhanaan tanpa kompartemen sub-umur (`<9 bln`, `9–18 bln`), anak yang akhirnya menerima MCV1/MCV2 diatribusikan ke $V_1, V_2$ sejak rekrutmen kohor. Konsekuensinya, risiko infeksi pada jendela rentan antara hilangnya antibodi maternal ($\sim 6$ bln) hingga usia 9 bulan diserap ke dalam struktur agregat tanpa model eksplisit bayi.
3. **Keterbatasan Identifiabilitas Parsial selama Pandemi (`R1` vs `R2`)**: Karena data bulanan hanya mengukur $C_{\text{obs}}(k) \propto \rho(t) \int \sigma E(t)dt$, penurunan kontak ($\beta$) dan penurunan pelaporan surveilans ($\rho$) pada `Apr 2020–Sep 2021` bersifat *partially confounded* secara teoretis. Mitigasi dilakukan dengan membandingkan Varian `R1` dan `R2` secara terpisah menggunakan **hanya 1 parameter $\kappa_{\text{cov}}$** (`DEC-011`) dan menilai ketidakpastiannya di Stage 6.
4. **Serapan Kontaminasi Rubela pada $\rho_{\text{eff}}$ (`DEC-013`)**: Selama Stage 4–5, $\rho_{\text{eff}}$ menyerap kombinasi *under-reporting* faskes dan kasus suspek non-campak (rubela/negatif). Koreksi rasio positif campak (`~10%–67%` pada KLB tahunan) **sengaja tidak dimasukkan sebagai koefisien deterministik** di ODE agar tidak mendistorsi 60 titik data dari sampel KLB yang kecil ($n=51$ & $n=73$ di 2020–2021), melainkan dievaluasi melalui uji sensitivitas pada Stage 6.
5. **Ketiadaan Data Kasus Aktual 2022–2026**: Oleh karena dataset kasus berhenti pada `2021-12`, simulasi pasca-2021 yang menggunakan WUENIC 2022–2025 dan BPS 2022–2026 merupakan **proyeksi skenario kebijakan**, bukan validasi ramalan terhadap data surveilans aktual 2022–2025.

---

## 7. Research Decisions Required

Sesuai ketentuan `AGENTS.md` Bagian 4 (*"Do not finalize the model before researcher approval"*), formulasi Stage 4 ini **belum difinalisasi** dan menunggu persetujuan (`APPROVE`) atau arahan revisi/diskusi (`REVISE` / `DISCUSS`) peneliti atas 3 keputusan berikut:

1. **Persetujuan Struktur Hierarki Model Parsimoni (`M1: SIR`, `M2: SEIR`, `M3: SV₁V₂EIR` + Tangga `B0–B3`)**:
   - Apakah rancangan ketiga model bersarang dengan jumlah parameter bebas maksimal `6–7` parameter ODE/observasi (+`1` dispersi *Negative Binomial*) ini sudah cukup sederhana dan sesuai untuk menguji `RQ-2` s.d. `RQ-4` pada Stage 5?
2. **Persetujuan Penjangkaran Parameter Biologis, Demografi, dan Kondisi Awal**:
   - Apakah penjangkaran $1/\sigma = 9\text{ hari}$, $1/\gamma = 8\text{ hari}$, $\varepsilon_1 = 0{,}840$, $\varepsilon_2 = 0{,}941$, $b = 0{,}017645\text{ thn}^{-1}$, serta kondisi awal $e(0), i(0)$ tertaut pada $C_{\text{obs}}(1) = 2.505$ dan $v_1(0), v_2(0)$ pra-2017 disetujui sebagai spesifikasi dasar Stage 5 (dengan variasi rentang literatur diuji pada analisis sensitivitas Stage 6)?
3. **Persetujuan Model Observasi *Negative Binomial* & Pengujian Rezim Pandemi `R1` vs `R2`**:
   - Apakah penggunaan persamaan insidensi integral bulanan $\mu_k = \rho(t_k)\int_{k-1}^k N(t)\Phi_{\text{baru}}(t)\,dt$ dengan likelihood *Negative Binomial* serta perbandingan 1-parameter `R1` (supresi $\beta$) vs `R2` (supresi $\rho$) disetujui sebagai protokol implementasi komputasional **Stage 5**?

---

## 8. Files Created or Modified

| Status | Jalur Berkas | Keterangan |
| :--- | :--- | :--- |
| **Dibuat** | `04_MATHEMATICAL_MODEL/verify_stage4_math.py` | Skrip verifikasi analitik-numerik independen (penghitungan jangkar demografi/WUENIC, hukum kekekalan, kepositifan batas, NGM $R_0/R_c$, kestabilan Jacobian $6\times 6$, ambang periodik Floquet, dan indeks sensitivitas). |
| **Dibuat** | `04_MATHEMATICAL_MODEL/math_verification_summary.json` | Ringkasan kuantitatif hasil verifikasi matematis Stage 4. |
| **Dibuat** | `04_MATHEMATICAL_MODEL/stage_4_report.md` | Laporan lengkap Stage 4 dalam format baku 10 bagian (`AGENTS.md` Bagian 6). |
| **Dimodifikasi** | `research_config.yaml` | Memperbarui `workflow.current_stage` ke `"STAGE_4_MATHEMATICAL_MODEL"`, `current_approval_status` ke `"PENDING APPROVAL"`, `next_unlocked_stage` ke `null`, dan `stage_4_mathematical_model.status` ke `"PENDING APPROVAL"`. Stage 5–8 tetap `LOCKED`. |
| **Dimodifikasi** | `09_RESEARCH_LOG/progress.md` | Memperbarui pelacak tahap dan log aktivitas Stage 4 (`PENDING APPROVAL`). |
| **Tidak Dimodifikasi** | `00_SOURCE_DATA/*` & `requirements.txt` | Seluruh 188 berkas sumber asli tetap utuh 100% (*read-only*); tidak ada instalasi paket baru pada Stage 4. |

---

## 9. Recommendation for Next Stage

Apabila **Stage 4 — Mathematical Model Development** ini disetujui (`APPROVE`), tahap berikutnya yang direkomendasikan dan akan dibuka adalah **STAGE 5 — COMPUTATIONAL IMPLEMENTATION (`05_COMPUTATIONAL/`)** untuk:
1. Mengimplementasikan solver ODE terintegrasi dan fungsi likelihood *Negative Binomial* secara modular, teruji unit, dan *reproducible* di `05_COMPUTATIONAL/src/` (memisahkan simulasi ODE dari modul estimasi parameter sesuai `AGENTS.md` Bagian 4).
2. Menjalankan kalibrasi sistematis bertingkat melintasi **`M1`, `M2`, dan `M3`** serta tangga ablasi **`B0–B3`** (`R0`, `R1`, `R2`) terhadap 60 titik data bulanan `2017–2021`, lalu membandingkan *log-likelihood*, **AIC/AICc/BIC**, RMSE/MAE insidensi bulanan, dan estimasi $R_0, R_c, R_t(t)$.
3. Menghasilkan figur kecocokan deret waktu, profil dinamika kompartemen laten ($S, V_1, V_2, E, I, R$), serta proyeksi skenario kebijakan MCV1/MCV2 2022–2026 (`05_COMPUTATIONAL/results/`) sebelum memasuki validasi ketat dan analisis sensitivitas di **Stage 6** (setelah Stage 5 disetujui kelak).

---

## 10. Approval Status

**APPROVED** *(Disetujui secara eksplisit oleh peneliti melalui Opsi A pada 2026-12-02)*

### Keputusan Peneliti yang Ditetapkan (`DEC-014` – `DEC-016`)
1. **Hierarki Model Parsimoni (`DEC-014` — Opsi A)**: **Disetujui** — Menggunakan struktur bersarang tiga model pembanding (`M1: SIR`, `M2: SEIR`, `M3: SV₁V₂EIR`) beserta tangga ablasi (`B0–B3`) dengan maksimal `6–7` parameter bebas ODE/observasi (+`1` dispersi *Negative Binomial*) di Stage 5, guna menentukan satu model terbaik secara kuantitatif.
2. **Penjangkaran Biologis & Kondisi Awal (`DEC-015`)**: **Disetujui** — Menetapkan jangkar literatur/data ($1/\sigma = 9\text{ hari}$, $1/\gamma = 8\text{ hari}$, $\varepsilon_1 = 0{,}840$, $\varepsilon_2 = 0{,}941$, $b = 0{,}017645\text{ thn}^{-1}$, $e(0), i(0)$ tertaut pada `2017-01`, dan $v_1(0), v_2(0)$ pra-2017) untuk menjaga *practical identifiability*, dengan sensitivitas rentang diuji di Stage 6.
3. **Protokol Observasi & Rezim Pandemi (`DEC-016`)**: **Disetujui** — Menggunakan model observasi insidensi integral bulanan berdistribusi *Negative Binomial* dengan 1 skalar pelaporan efektif $\rho_{\text{eff}}$ dan uji 1-parameter rezim pandemi `R1` (supresi $\beta$) vs `R2` (supresi $\rho$) untuk implementasi Stage 5.

*(Persetujuan Stage 4 ini **hanya** membuka izin **Stage 5 — Computational Implementation**. Stage 6–8 tetap berstatus `LOCKED`.)*
