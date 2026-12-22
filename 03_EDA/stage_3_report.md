# Stage Report

**Tahap**: `STAGE 3 — EXPLORATORY DATA ANALYSIS`  
**Proyek**: `MEASLES-MATHEMATICAL-MODELLING` — *Mathematical Modelling of Measles Transmission in Indonesia*  
**Tanggal**: 2026-12-22  
**Berkas Laporan**: `03_EDA/stage_3_report.md`  
**Skrip Reprodusibel**: `03_EDA/extract_processed_data.py` dan `03_EDA/run_eda.py`  
**Ringkasan Numerik**: `03_EDA/eda_summary.json`

---

## 1. Objective

Melaksanakan **Exploratory Data Analysis (EDA)** secara reprodusibel terhadap korpus data teraudit (2017–2021 untuk kasus campak & imunisasi provinsi; 2017–2026 untuk populasi BPS; 2014–2025 untuk WUENIC nasional) guna:
1. Mengekstrak dan memverifikasi silang dataset terproses ke `02_DATA_AUDIT/processed_data/` sesuai keputusan `DEC-006` s.d. `DEC-009` tanpa memodifikasi `00_SOURCE_DATA/`.
2. Menganalisis pola temporal bulanan nasional (60 bulan: Jan 2017 – Des 2021), memisahkan rezim **Pra-COVID-19** (Jan 2017 – Mar 2020) dan **Disrupsi Surveilans COVID-19** (Apr 2020 – Des 2021), serta mengukur profil musiman.
3. Menganalisis distribusi spasial 34 provinsi dan menghitung **laju insidensi (IR) terstandar populasi** per 100.000 penduduk menggunakan denominator BPS (sekaligus mengoreksi ketidaksesuaian IR 2021).
4. Mengevaluasi kesenjangan cakupan imunisasi MCV1 dan MCV2 (WUENIC nasional vs administratif provinsi) terhadap ambang kekebalan kelompok WHO 95% serta menguji asosiasi deskriptif awal terhadap IR suspek campak tanpa mengklaim kausalitas.

---

## 2. Materials and Sources

Seluruh analisis Stage 3 membaca secara eksklusif dataset terproses di `02_DATA_AUDIT/processed_data/` yang diekstrak *read-only* dari `00_SOURCE_DATA/` (sesuai `DEC-006` & `DEC-008`):
1. `measles_monthly_province_2017_2021.csv` (2.040 baris = 60 bulan × 34 provinsi; terverifikasi 100% cocok terhadap total baris dan kolom Lampiran *Profil Kesehatan Indonesia 2017–2021*).
2. `measles_annual_summary_2017_2021.csv` (5 baris ringkasan tahunan nasional, IR hitung ulang BPS, jumlah provinsi nol-lapor, dan proporsi IgM lab KLB campak/rubela).
3. `population_province_2017_2026.csv` (366 baris: 34 provinsi + `Indonesia` untuk 2017–2022, 34 valid + 4 `'...'` + `Indonesia` untuk 2023, dan 38 provinsi + `Indonesia` untuk 2024–2026).
4. `immunization_wuenic_national_2014_2025.csv` (12 baris cakupan MCV1 & MCV2 nasional dari `wuenic_idn.pdf` revisi 2025, diverifikasi 100% cocok terhadap `BB4567B_ALL_LATEST.csv` untuk MCV2 2014–2024).
5. `immunization_admin_province_2017_2021.csv` (175 baris = 5 tahun × [34 provinsi + `Indonesia`] cakupan administratif MCV1 bayi & MCV2 baduta).
6. `measles_province_annual_panel_2017_2021.csv` (170 baris panel tahunan 34 provinsi × 5 tahun yang menggabungkan kasus, populasi BPS, IR per 100.000, serta MCV1/MCV2 administratif).

---

## 3. Methods

1. **Ekstraksi & Verifikasi Integritas (`03_EDA/extract_processed_data.py`)**:
   - Standardisasi nama 34/38 provinsi melalui tabel pemetaan kanonik (`DKI Jakarta`/`Jakarta` $\to$ `DKI Jakarta`, `DI Yogyakarta`/`D.I. Yogyakarta` $\to$ `DI Yogyakarta`, dll.).
   - Validasi otomatis *assert* bahwa jumlah 12 bulan setiap provinsi sama persis dengan kolom `Total`, dan jumlah 34 provinsi setiap bulan sama persis dengan baris `Indonesia`.
   - Pemberian kolom `quality_flag` tanpa menghapus atau mengimputasi nilai asli (`DEC_2018_RIGHT_TRUNCATION`, `PROV_ZERO_REPORT_2017`, `COVID_SURVEILLANCE_DISRUPTION`, `JAKARTA_2021_DISCREPANCY_488_VS_489`, `ADMIN_OVER_100`).
2. **Analisis Temporal & Musiman (`03_EDA/run_eda.py`)**:
   - Agregasi nasional bulanan, rata-rata bergerak 3 bulan (*3-month rolling mean*), serta perbandingan statistik deskriptif rezim `PRE_COVID` (39 bulan: Jan 2017 – Mar 2020) vs `COVID_DISRUPTION` (21 bulan: Apr 2020 – Des 2021).
   - Penghitungan indeks musiman (*seasonal index*) pada rezim pra-COVID dengan uji sensitivitas mengeluarkan artefak pemotongan kanan Desember 2018 ($n = 16$).
3. **Analisis Spasial & Standardisasi Populasi**:
   - Perhitungan laju insidensi tahunan $\text{IR}_{i,t} = (\text{Kasus}_{i,t} / \text{Populasi}_{i,t}) \times 100.000$ untuk seluruh 34 provinsi (2017–2021).
   - Identifikasi subkelompok provinsi berkonsistensi pelaporan tinggi (`0` tahun nol-lapor dan $\ge 40/60$ bulan positif) sebagai kandidat kalibrasi sub-nasional pada Stage 4–5.
4. **Analisis Cakupan Imunisasi & Asosiasi Ekologis**:
   - Evaluasi tren WUENIC vs Administratif (2014–2025) terhadap ambang kekebalan kelompok WHO 95% serta kesenjangan dosis MCV1–MCV2.
   - Uji korelasi non-parametrik Spearman ($\rho$) antar-provinsi (khusus 21 provinsi tanpa nol-lapor) antara rata-rata cakupan MCV1/MCV2 administratif dan rata-rata IR pra-COVID 2017–2019.

---

## 4. Results

### 4.1 Pola Temporal Nasional & Profil Musiman (2017–2021)

Sepanjang 60 bulan (Januari 2017 – Desember 2021), tercatat total **38.665 kasus suspek campak** secara nasional (`2017: 15.104`, `2018: 8.429`, `2019: 8.819`, `2020: 3.382`, `2021: 2.931`).

| Rezim / Periode | Jumlah Bulan | Rata-rata (kasus/bln) | Median (kasus/bln) | Catatan Kualitas Data |
| :--- | :---: | :---: | :---: | :--- |
| **Pra-COVID-19 (dengan Des 2018)** | 39 | 892,15 | 802,0 | Mencakup artefak pemotongan Des 2018 ($n = 16$) |
| **Pra-COVID-19 (tanpa Des 2018)** | 38 | **915,21** | **836,5** | Basis bersih profil musiman pra-pandemi |
| **Disrupsi COVID-19 (Apr 2020–Des 2021)** | 21 | **184,33** | **118,0** | Penurunan **-79,86%** akibat pengalihan surveilans; mulai *rebound* Okt–Des 2021 (`450 -> 610 -> 695`) |

Pada rezim pra-COVID (tanpa Des 2018), **indeks musiman** menunjukkan pola unimodal dengan bahu sekunder:
- **Puncak utama (Januari–April)**: Januari (`indeks = 1,586`; rata-rata `1.451,3` kasus), Februari (`1,335`), Maret (`1,248`), dan April (`1,237`).
- **Lembah pertengahan tahun**: Juni (`0,630`; rata-rata `576,3` kasus) dan Juli (`0,756`).
- **Kenaikan sekunder**: Agustus (`0,924`) dan September (`0,940`), sebelum menurun kembali pada November (`0,531`) dan Desember (`0,410`).

![Deret Waktu Nasional Kasus Suspek Campak Bulanan](file:///home/antigravity/revallare/pemodelan-epi/03_EDA/figures/fig1_national_monthly_timeseries.png)
![Profil Musiman Kasus Suspek Campak Pra-COVID-19](file:///home/antigravity/revallare/pemodelan-epi/03_EDA/figures/fig2_pre_covid_seasonality.png)

### 4.2 Pola Spasial 34 Provinsi & Laju Insidensi Terstandar Populasi (BPS)

Standardisasi populasi mengubah peringkat beban epidemiologis secara substansial dibandingkan jumlah kasus absolut:

| Peringkat | Top 6 Total Kasus Absolut (2017–2021) | Kasus | Top 6 Rata-rata IR (/100.000 pddk, 2017–2021) | Mean IR (2017–2021) | Mean IR Pra-COVID (2017–2019) | Bulan Positif (/60) |
| :---: | :--- | :---: | :--- | :---: | :---: | :---: |
| **1** | Jawa Timur | 5.253 | **DI Yogyakarta** | **21,34** | **30,44** | 58 |
| **2** | DKI Jakarta | 4.232 | **Aceh** | **13,23** | **20,08** | 52 |
| **3** | DI Yogyakarta | 4.022 | **Kalimantan Utara** | **10,03** | **16,20** | 32 |
| **4** | Aceh | 3.499 | **Papua** | **8,81** | **14,20** | 44 |
| **5** | Jawa Tengah *(nol di 2017)* | 3.208 | **DKI Jakarta** | **8,06** | **10,02** | 56 |
| **6** | Jawa Barat | 2.533 | **Jambi** | **7,60** | **11,88** | 45 |

- **Koreksi IR Nasional 2021**: Menggunakan denominator BPS 2021 (`272.682.500` jiwa), IR suspek campak nasional 2021 adalah **`1,075` per 100.000 penduduk**, bukan `0,48/100.000` seperti yang tercetak pada narasi *Profil Kesehatan Indonesia 2021*.
- **Konsistensi Pelaporan**: Sebanyak **13 provinsi** memiliki `0` tahun nol-lapor dan $\ge 40/60$ bulan positif (termasuk Jawa Barat `60/60` bln, Jawa Timur `59/60` bln, DI Yogyakarta `58/60` bln, DKI Jakarta `56/60` bln, Lampung `55/60` bln, Aceh `52/60` bln, dan Sulawesi Selatan `52/60` bln).

![Peta Panas IR Suspek Campak 34 Provinsi](file:///home/antigravity/revallare/pemodelan-epi/03_EDA/figures/fig3_provincial_ir_heatmap.png)

### 4.3 Cakupan Imunisasi MCV1 & MCV2 serta Asosiasi Deskriptif

- **Nasional (WUENIC Revisi 2025, 2017–2025)**:
  - **MCV1** berada di rentang **72% (2021) – 92% (2022)**; **MCV2** berada di rentang **53% (2021) – 82% (2024)**. Kedua dosis **tidak pernah mencapai target kekebalan kelompok WHO 95%**.
  - Rata-rata kesenjangan (*dropout gap*) MCV1–MCV2 nasional selama 2017–2021 adalah **20,2 poin persentase** (`90% vs 63%` di 2017; `72% vs 53%` di 2021).
  - Cakupan **administratif** secara sistematis melebihi estimasi WUENIC (bahkan mencapai **103%** untuk MCV1 dan **98%** untuk MCV2 pada tahun 2022 akibat bias sasaran dan kampanye SIA MR).
- **Provinsi & Korelasi Ekologis**:
  - Pada 21 provinsi tanpa tahun nol-lapor, korelasi Spearman antara rata-rata cakupan administratif dan IR suspek campak pra-COVID (2017–2019) tidak signifikan: $\rho_{\text{MCV1}} = -0,1623$ ($p = 0,482$) dan $\rho_{\text{MCV2}} = +0,0169$ ($p = 0,942$).
  - Pola ini mencerminkan **heterogenitas kapasitas surveilans**: provinsi berkapasitas surveilans kuat (DI Yogyakarta, DKI Jakarta) melaporkan MCV2 tinggi (81%–92%) sekaligus menangkap banyak kasus suspek (IR 21,3 & 8,1/100k), sedangkan provinsi dengan cakupan sangat rendah (Aceh: MCV1 53,6% / MCV2 18,5%, IR 13,2/100k; Papua: MCV1 70,0% / MCV2 35,1%, IR 8,8/100k) mengalami beban tinggi akibat celah imunitas nyata.

![Cakupan Imunisasi Nasional MCV1 dan MCV2 WUENIC vs Administratif](file:///home/antigravity/revallare/pemodelan-epi/03_EDA/figures/fig4_mcv1_mcv2_national_wuenic.png)
![MCV1 vs MCV2 dan MCV2 vs IR Pra-COVID Provinsi](file:///home/antigravity/revallare/pemodelan-epi/03_EDA/figures/fig5_provincial_mcv_vs_ir.png)

---

## 5. Interpretation

1. **Bukti Empiris Perlunya Pemodelan Musiman (*Seasonal Forcing*) atau Jendela Kalibrasi Pra-COVID**: Penurunan kasus hampir 80% pada April 2020–Desember 2021 disebabkan kolapsnya surveilans PD3I akibat COVID-19, bukan hilangnya transmisi. Oleh karena itu, kalibrasi parameter transmisi dasar ($\beta$, $R_0$) pada Stage 4–5 **harus dipisahkan secara tegas** dari periode disrupsi COVID-19 dan berfokus pada **39 bulan pra-COVID (Jan 2017 – Mar 2020)** dengan mempertimbangkan variasi musiman ($\text{indeks } 0,41\text{–}1,59$) serta sensor/penanganan eksplisit terhadap artefak Des 2018 ($n=16$).
2. **Urgensi Model Observasi ($\rho$) dan Pembedaan *Suspek* vs *Terkonfirmasi***: Fakta bahwa proporsi positif IgM campak pada sampel KLB turun dari `55,7%` (2017) menjadi `29,3%` (2019) dan `5,5%` (2021, saat 79,5% positif rubela), ditambah bias deteksi surveilans antar-provinsi ($\rho_{\text{Spearman}} \approx 0$), membuktikan bahwa **kasus suspek terlapor tidak boleh disamakan langsung dengan prevalensi infeksius aktif $I(t)$** pada Stage 4.
3. **Kandidat Studi Kasus Sub-Nasional**: Sebanyak 13 provinsi yang konsisten melapor (khususnya DI Yogyakarta, DKI Jakarta, Jawa Timur, Jawa Barat, dan Aceh yang merepresentasikan spektrum cakupan MCV2 tinggi hingga sangat rendah) memberikan basis kuat apabila Stage 4 membandingkan kalibrasi nasional dengan studi sensitivitas sub-nasional.

---

## 6. Limitations

1. **Ketiadaan Data Kasus 2022–2025 dalam Korpus Terproses**: Sesuai `DEC-008`, EDA kasus dibatasi pada korpus teraudit 2017–2021. Keempat PDF tambahan (2022–2025) di `00_SOURCE_DATA/measles_cases/` belum diekstrak/diaudit.
2. **Definisi Kasus Klinis (*Suspek*) & Tidak Tersedianya Seri Bulanan Terkonfirmasi Lab**: Data bulanan mencampur campak, rubela, dan penyakit ruam-demam lainnya.
3. **Bias Denominator Administratif & Korelasi Ekologis**: Cakupan MCV1/MCV2 administratif tingkat provinsi sering melebihi 100% (mis. Papua Barat 2018 = `266,00%` untuk MCV2 baduta) akibat ketidaksesuaian proyeksi sasaran, sehingga analisis asosiasi tingkat provinsi tidak dapat ditafsirkan sebagai efek kausal.
4. **Patahan Struktural BPS 2019 $\to$ 2020**: Peralihan proyeksi SP2010 ke Sensus 2020 menyebabkan pergeseran denominator pada beberapa provinsi (mis. Papua +27,4% pada 2020).

---

## 7. Research Decisions Required

Sebelum menyetujui Stage 3 dan melangkah ke **Stage 4 — Mathematical Model Development**, peneliti dimohon memutuskan 2 hal berikut:

1. **Penetapan Jendela Kalibrasi Utama untuk Stage 4–5**: Apakah peneliti menyetujui penetapan **Januari 2017 – Maret 2020 (39 bulan pra-COVID)** sebagai jendela kalibrasi utama parameter transmisi (dengan Desember 2018 `n=16` ditangani sebagai titik tersensor/artefak pelaporan), sementara periode **April 2020 – Desember 2021** dan **WUENIC 2022–2025** digunakan untuk analisis skenario disrupsi & kerentanan?
2. **Cakupan Geografis Model Dinamik (Stage 4)**: Apakah model dinamik SIR / SEIR / $SV_1V_2EIR$ pada Stage 4 akan dibangun pada **tingkat Nasional** terlebih dahulu (memanfaatkan WUENIC MCV1/MCV2 yang terkalibrasi penuh) dengan **uji sensitivitas/ilustrasi pada 2–3 provinsi kontras yang konsisten melapor** (mis. Aceh vs DKI Jakarta/DI Yogyakarta), atau murni Nasional saja?

---

## 8. Files Created or Modified

| Status | Jalur Berkas | Keterangan |
| :--- | :--- | :--- |
| **Dibuat** | `03_EDA/extract_processed_data.py` | Skrip reprodusibel ekstraksi & verifikasi 100% penjumlahan baris/kolom dari `00_SOURCE_DATA/` ke `02_DATA_AUDIT/processed_data/`. |
| **Dibuat** | `03_EDA/run_eda.py` | Skrip EDA reprodusibel untuk statistik temporal, spasial, musiman, MCV1/MCV2, dan pembuatan 5 figur resolusi tinggi. |
| **Dibuat** | `02_DATA_AUDIT/processed_data/*.csv` (6 berkas) | `measles_monthly_province_2017_2021.csv`, `measles_annual_summary_2017_2021.csv`, `population_province_2017_2026.csv`, `immunization_wuenic_national_2014_2025.csv`, `immunization_admin_province_2017_2021.csv`, dan `measles_province_annual_panel_2017_2021.csv`. |
| **Dibuat** | `03_EDA/eda_summary.json` | Ringkasan numerik terstruktur seluruh hasil EDA Stage 3. |
| **Dibuat** | `03_EDA/figures/fig1_...png` s.d. `fig5_...png` | 5 figur EDA reprodusibel (300 dpi). |
| **Dibuat** | `03_EDA/stage_3_report.md` | Laporan Stage 3 lengkap (format 10 bagian baku). |
| **Dimodifikasi** | `research_config.yaml` & `09_RESEARCH_LOG/progress.md` | Memperbarui Stage 3 $\to$ `PENDING APPROVAL`; Stage 4–8 tetap `LOCKED`. |
| **Tidak Dimodifikasi** | `00_SOURCE_DATA/*` | Seluruh berkas asli tetap utuh 100% (*read-only*). |

---

## 9. Recommendation for Next Stage

Apabila laporan Stage 3 beserta 2 keputusan pada Bagian 7 disetujui (`APPROVE`), tahap berikutnya yang direkomendasikan adalah **STAGE 4 — MATHEMATICAL MODEL DEVELOPMENT (`04_MATHEMATICAL_MODEL/`)** untuk:
1. Merumuskan pertanyaan penelitian final (`RQ-1` s.d. `RQ-4`) berdasarkan bukti literatur (Stage 1B) dan fakta empiris data (Stage 2–3).
2. Membandingkan kesesuaian struktur **SIR**, **SEIR**, dan **SEIR berstruktur vaksinasi 2-dosis ($SV_1V_2EIR$)** dengan *seasonal forcing* serta **model observasi** ($\rho \cdot \text{insidensi model}$ untuk kasus suspek terlapor).
3. Mendefinisikan seluruh kompartemen, variabel, parameter, konsistensi dimensi, kondisi awal, persamaan diferensial, dan penurunan analitik $R_0$ / $R_{\text{eff}}$ menggunakan *Next-Generation Matrix* (NGM) sebelum implementasi komputasi pada Stage 5.

---

## 10. Approval Status

**APPROVED**

*(Disetujui oleh peneliti pada 2026-12-22 beserta keputusan `DEC-010` dan `DEC-011`. **Stage 4 — Mathematical Model Development** kini berstatus `NOT STARTED (Unlocked)`; Stage 5–8 tetap `LOCKED`.)*
