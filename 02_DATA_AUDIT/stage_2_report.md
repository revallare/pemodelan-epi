# Stage Report

**Tahap**: `STAGE 2 — DATA AUDIT`  
**Proyek**: `MEASLES-MATHEMATICAL-MODELLING` — *Mathematical Modelling of Measles Transmission in Indonesia*  
**Fokus Wilayah**: Nasional Indonesia (`DEC-005`)  
**Tanggal**: 2026-12-02  
**Berkas Laporan**: `02_DATA_AUDIT/stage_2_report.md`  
**Lampiran Terstruktur**:
- `02_DATA_AUDIT/dataset_inventory.csv` (inventaris 188 berkas sumber)
- `02_DATA_AUDIT/data_dictionary.csv` & `02_DATA_AUDIT/data_dictionary.md` (132 definisi variabel)
- `02_DATA_AUDIT/sdg360_indonesia_audit.csv` (audit 36 indikator `360_Indonesia/`)
- `02_DATA_AUDIT/audit_checks_summary.json` (log hasil verifikasi kuantitatif)
- `02_DATA_AUDIT/processed_data/*.csv` (9 berkas ekstraksi setia tanpa imputasi/penghapusan diam-diam)

---

## 1. Objective

Melaksanakan audit menyeluruh terhadap seluruh dataset sumber di `00_SOURCE_DATA/` (secara *read-only*) guna memenuhi mandat `AGENTS.md` Bagian 4 Tahap 2 dan `DEC-005`/`DEC-006`, dengan sasaran spesifik:
1. Menginventarisasi seluruh berkas sumber (format, ukuran, variabel, cakupan waktu, dan cakupan geografis).
2. Memeriksa definisi kasus, satuan pelaporan, pembilang/penyebut (*numerator/denominator*), serta perubahan metodologi pencatatan antar-tahun.
3. Mengidentifikasi nilai hilang (*missing values*), duplikat, inkonsistensi internal maupun lintas-sumber, outlier, serta patahan seri waktu (*structural breaks*).
4. Mengevaluasi relevansi direktori suplementer `00_SOURCE_DATA/360_Indonesia/` (yang berstatus `PENDING DATA AUDIT` sejak tahap persiapan).
5. Menyusun kamus data (*data dictionary*) dan laporan kualitas data, mengekstrak tabel terstruktur secara setia (*faithful extraction*) ke `02_DATA_AUDIT/processed_data/`, serta menilai kelayakan penggabungan dataset untuk pemodelan transmisi campak **nasional Indonesia** pada Stage 3–6.

---

## 2. Materials and Sources

Seluruh 188 berkas di `00_SOURCE_DATA/` diaudit tanpa modifikasi, penggantian nama, ataupun penghapusan satu byte pun (`read-only`):

1. **Data Surveilans Kasus & Imunisasi Rutin Kemenkes RI (`00_SOURCE_DATA/measles_cases/`, 5 PDF)**:
   - `Profil-Kesehatan-Indonesia-2017.pdf` (496 halaman; Bab Imunisasi, Bab Pengendalian Penyakit Campak, dan Lampiran 5.13–5.18 serta 6.22–6.26).
   - `profil-kesehatan-indonesia-2018.pdf` (556 halaman; Lampiran 5.12–5.17 dan 6.23–6.27).
   - `Profil-Kesehatan-Indonesia-2019.pdf` (487 halaman; Lampiran 39.a–40.b dan 62.a, 62.c–62.f).
   - `Profil-Kesehatan-Indonesia-2020.pdf` (480 halaman; Lampiran 39.a–40.b dan 62.a, 62.c–62.f).
   - `Profil-Kesehatan-Indonesia-2021.pdf` (538 halaman; Lampiran 39.a–40.b dan 62.a, 62.c–62.f).
2. **Data Imunisasi Global & WUENIC (`00_SOURCE_DATA/immunization/`, 2 berkas)**:
   - `BB4567B_ALL_LATEST.csv` (5.106 baris data global WHO/Data360 indikator MCV2 untuk 205 negara/entitas, tahun 2000–2024).
   - `wuenic_idn.pdf` (30 halaman laporan *WHO and UNICEF Estimates of National Immunization Coverage: 2025 revision*, rilis 7 Juli 2026; memuat seri MCV1, RCV1, MCV2 Indonesia tahun 2014–2025 beserta rincian survei).
3. **Data Demografi BPS (`00_SOURCE_DATA/population/`, 10 CSV)**:
   - 10 berkas tahunan penduduk, laju pertumbuhan, distribusi persentase, kepadatan, dan rasio jenis kelamin menurut provinsi dan nasional Indonesia untuk tahun **2017–2026** (catatan variasi penamaan berkas pada tahun 2020–2021: *Sex Ratio* vs *Population Sex Ratio*).
4. **Arsip Suplementer (`00_SOURCE_DATA/360_Indonesia/`, 36 subfolder, 168 berkas)**:
   - Terdiri atas 36 indikator kesehatan/SDG dari WHO/Data360 (masing-masing memuat file *Dataset*, *Metadata*, *Code list*, *License*, dan *Data Dictionary*), termasuk 3 subfolder yang hanya berkode UUID (`608DE39`, `BEFA58B`, `EF93DDB`).
5. **Korpus Literatur (`00_SOURCE_DATA/literature/`, 3 berkas `.bibtex`)**:
   - Sudah disaring pada Stage 1A–1B; dicatat dalam inventaris sebagai *Reviewed in Stage 1*.

---

## 3. Methods

1. **Inspeksi Programatik *Read-Only* & Ekstraksi Terstruktur**:
   - Seluruh alur audit dikodekan dalam [`02_DATA_AUDIT/audit_pipeline.py`](audit_pipeline.py) menggunakan Python `3.12.16` (`pandas 3.1.2`, `numpy 2.5.5`, `pdfplumber 0.11.11`, `pymupdf 2.2`, `pypdf 7.2.0`).
   - Pemisahan format angka dilakukan secara ketat: titik sebagai pemisah ribuan dan koma sebagai desimal untuk PDF Kemenkes (`parse_id_number`), sedangkan titik sebagai desimal untuk CSV BPS dan data WHO/WUENIC (`parse_en_number`).
   - Seluruh tabel hasil pembacaan disimpan sebagai salinan mentah terstruktur (*faithful extraction*) di `02_DATA_AUDIT/processed_data/` dengan mempertahankan satuan asli, resolusi waktu asli, ejaan provinsi mentah (`province_raw`) beserta pemetaan baku (`province_standard`), dan tanpa mengisi/mengimputasi sel yang hilang (`NaN`).
2. **Pemeriksaan Kualitas Data (6 Dimensi)**:
   - **Kelengkapan & Nilai Hilang (*Missingness*)**: Pemeriksaan placeholder seperti `-`, `N/A`, `...`, serta baris catatan kaki HTML (`<sup>...</sup>`) pada CSV BPS.
   - **Duplikasi & Konsistensi Skema**: Uji duplikat kunci waktu-geografi dan deteksi pergeseran struktur kolom antar-tahun (misalnya pergeseran urutan kolom `Total Divaksinasi` dan `Total Kasus` pada tabel umur/vaksinasi 2017 vs 2018–2021).
   - **Rekonsiliasi Penjumlahan Internal**: Uji kesesuaian antara penjumlahan 12 bulan dengan kolom `Total`, penjumlahan 34 provinsi dengan baris `Indonesia`, penjumlahan strata umur dengan total kasus, serta penjumlahan kategori konfirmasi lab KLB.
   - **Rekonsiliasi Lintas-Tabel & Lintas-Sumber**: Pembandingan `Total Kasus` antara tabel tahunan PD3I vs bulanan vs umur/vaksinasi; penghitungan ulang *Incidence Rate* (IR) menggunakan populasi BPS; serta pembandingan cakupan MCV1/MCV2 Kemenkes vs seri `Administrative`, `Official`, dan `Estimate` pada WUENIC (`wuenic_idn.pdf` & `BB4567B_ALL_LATEST.csv`).
   - **Deteksi Outlier & Patahan Seri Waktu**: Pemeriksaan cakupan >100%, *drop-out rate* negatif, serta perubahan basis proyeksi populasi BPS 2019 $\to$ 2020 dan pemekaran provinsi 2023.
3. **Audit Relevansi `360_Indonesia/` dan Uji Kompatibilitas Penggabungan**:
   - Pembacaan metadata dan dataset seluruh 36 subfolder untuk menentukan apakah tersedia indikator campak, cakupan imunisasi pembanding, atau variabel konteks yang selaras untuk fokus nasional Indonesia.
   - Pembuatan kamus data lengkap via [`02_DATA_AUDIT/generate_data_dictionary.py`](generate_data_dictionary.py).

---

## 4. Results

### 4.1 Inventarisasi Sumber Data & Kamus Data (`dataset_inventory.csv` & `data_dictionary.md`)

Total **188 berkas** terinventarisasi di `00_SOURCE_DATA/`: `360_Indonesia` (168 berkas), `population` (10 berkas), `measles_cases` (5 berkas), `literature` (3 berkas), dan `immunization` (2 berkas). Dari proses ekstraksi teraudit, disusun **9 berkas terstruktur** di `02_DATA_AUDIT/processed_data/` dan **132 definisi variabel** pada [`data_dictionary.csv`](data_dictionary.csv):

| Domain | Berkas Terstruktur (`processed_data/`) | Baris | Kolom | Sel Kosong (`NaN`) | Resolusi Waktu | Resolusi Geografis | Temuan Kunci Ketersediaan |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- | :--- |
| **Kasus Bulanan Nasional** | `measles_national_monthly_2017_2021.csv` | 60 | 6 | 0 | **Bulanan** (Jan 2017–Des 2021) | Nasional Indonesia | **Penemuan penting**: Tersedia 60 titik bulanan penuh tanpa missing! |
| **Kasus Bulanan Provinsi** | `measles_monthly_cases_province_2017_2021.csv` | 175 | 22 | 5 | Bulanan (kolom Jan–Des) | 34 Provinsi + Nasional | Penjumlahan 12 bulan & 34 provinsi cocok 100% (5 NaN hanya `province_no` untuk baris `Indonesia`). |
| **Ringkasan Tahunan / PD3I** | `measles_annual_summary_province_2017_2021.csv` | 175 | 12 | 453 | Tahunan (2017–2021) | 34 Provinsi + Nasional | Perubahan format pada 2019 (gabung PD3I: tambah L/P, hapus populasi & meninggal; IR 2021 kosong di tabel). |
| **Umur & Status Vaksinasi** | `measles_age_vaccination_province_2017_2021.csv` | 175 | 21 | 76 | Tahunan (2017–2021) | 34 Provinsi + Nasional | Kolom `Tidak Diketahui` baru ada mulai 2018; urutan kolom Total Kasus vs Divaksinasi terbalik 2017 vs 2018+. |
| **KLB & Konfirmasi Lab** | `measles_outbreak_lab_province_2017_2021.csv` | 175 | 23 | 0 | Tahunan (2017–2021) | 34 Provinsi + Nasional | Memuat jumlah KLB, kasus KLB, sampel serum, dan hasil lab Campak vs Rubela. |
| **Imunisasi Kemenkes** | `kemenkes_immunization_province_2017_2021.csv` | 175 | 14 | 32 | Tahunan (2017–2021) | 34 Provinsi + Nasional | Memuat MCV1 (bayi), DO DPT1–MCV1, MCV2 (baduta), dan BIAS Kelas 1 (16 NaN BIAS pada 2018). |
| **Imunisasi WUENIC (PDF)** | `wuenic_indonesia_mcv_2014_2025.csv` | 36 | 10 | 41 | Tahunan (2014–2025) | Nasional Indonesia | Memuat MCV1, RCV1, MCV2 (`Estimate`, `Official`, `Administrative`, `Survey`, dan `GoC`). |
| **Imunisasi Global (CSV)** | `immunization_bb4567b_indonesia_2000_2024.csv` | 25 | 12 | 0 | Tahunan (2000–2024) | Nasional Indonesia | Hanya memuat MCV2; nilai 2014–2024 **identik 100%** dengan `WUENIC Estimate` MCV2. |
| **Demografi BPS** | `population_provincial_2017_2026.csv` | 366 | 12 | 25 | Tahunan (2017–2026) | 34/38 Provinsi + Nasional | 2017–2022 (34 prov), 2023–2026 (38 prov); 2023 ada 4 provinsi Papua `'...'` (NaN). |

---

### 4.2 Audit Data Surveilans Kasus Campak (2017–2021)

#### A. Penemuan Resolusi Bulanan dan Ringkasan Nasional
Berbeda dari kekhawatiran awal Stage 1 bahwa *Profil Kesehatan Indonesia* mungkin hanya memuat angka tahunan, lampiran PDF ternyata menyediakan **60 observasi bulanan berturut-turut** (`2017-01` s.d. `2021-12`) secara lengkap (`0` nilai hilang):

| Tahun | Total Kasus Suspek | Jan | Feb | Mar | Apr | Mei | Jun | Jul | Ags | Sep | Okt | Nov | Des | IR Tabel PDF (`/100rb`) | IR Hitung Ulang BPS (`/100rb`) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2017** | **15.104** | 2.505 | 2.046 | 1.898 | 1.601 | 1.522 | 991 | 899 | 1.122 | 1.030 | 706 | 507 | 277 | 5,77 | 5,767 |
| **2018** | **8.429** | 1.432 | 1.061 | 1.149 | 1.009 | 713 | 321 | 555 | 706 | 802 | 502 | 163 | 16 | 3,18 | 3,181 |
| **2019** | **8.819** | 948 | 907 | 871 | 787 | 645 | 417 | 621 | 709 | 748 | 904 | 788 | 474 | 3,29 | 3,290 |
| **2020** | **3.382** | 920 | 872 | 650 | **168** | **94** | 118 | 112 | 90 | 78 | 83 | 132 | 65 | 1,25 | 1,252 |
| **2021** | **2.931** | 91 | 104 | 153 | 189 | 163 | 149 | 71 | 100 | 156 | **450** | **610** | **695** | *(kosong)* | **1,075** |

#### B. Audit Definisi Kasus, Status Vaksinasi, & Kontaminasi Rubela
1. **Definisi Kasus = Suspek Campak (*Suspected Measles*), Bukan Terkonfirmasi Lab**:
   - Seluruh angka bulanan dan tahunan pada Lampiran 6.22–6.24 / 62.a–62.d adalah **kasus suspek campak** (gejala klinis demam + ruam), bukan kasus positif IgM campak terkonfirmasi laboratorium.
   - Uji konfirmasi laboratorium hanya dilaporkan secara agregat tahunan pada **kasus KLB** (`Lampiran 6.26/6.27/62.f`):

| Tahun | Frekuensi KLB | Kasus KLB Tercatat | Kematian KLB | Sampel Serum | Positif Campak | Positif Rubela | Gabungan (Campak+Rubela) | Negatif | Pending Lab | Catatan Audit Lab |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **2017** | 349 | 3.056 | 14 | 2.106 | 1.173 | 555 | 173 | 113 | 1.036 | Total klasifikasi = 3.050 (selisih 6 vs 3.056). |
| **2018** | 85 | **8.429*** | 0 | 704 | 296 | 350 | 73 | 51 | 82 | *8.429 di tabel KLB adalah total suspek nasional, bukan kasus KLB; jumlah kategori lab = 852 vs 704 serum. |
| **2019** | 32 | 260 | 0 | 184 | 54 | 27 | 19 | 82 | 48 | Total klasifikasi = 255 (termasuk 25 tanpa spesimen; selisih 5 vs 260). |
| **2020** | 6 | 51 | 0 | 51 | **5** | **11** | 0 | 35 | 0 | Hanya 5/51 (9,8%) positif campak; 68,6% negatif. |
| **2021** | 8 | 75 | 0 | 73 | **4** | **58** | 6 | 7 | 0 | **79,5% sampel KLB (58/73) ternyata Rubela**, bukan Campak! |

2. **Proporsi Suspek yang Divaksinasi ($\ge 1$ dosis)**:
   - Nasional: `45,01%` (2017: 6.799/15.104) $\to$ `18,97%` (2018: 1.599/8.429) $\to$ `44,93%` (2019: 3.962/8.819) $\to$ `48,31%` (2020: 1.634/3.382) $\to$ `22,42%` (2021: 657/2.931). Fluktuasi tajam ini menunjukkan ketidakpastian pencatatan riwayat imunisasi di lapangan, bukan perubahan efikasi biologis vaksin.

#### C. Inkonsistensi Internal & Anomali PDF yang Terdeteksi
1. **Revisi Retrospektif Kasus 2020 antar-edisi PDF**: *Profil 2020* melaporkan `3.382` kasus (`IR = 1,25`; 4 provinsi nol kasus), namun narasi *Profil 2021* (hal. 244) mengutip ulang tahun 2020 menjadi **`3.434` kasus** (`+52` kasus; 3 provinsi nol kasus) dan **`IR = 1,14`**.
2. **Kesalahan Angka IR pada Narasi Profil 2021**: Teks narasi *Profil 2021* (hal. 244) menyebut IR tahun 2021 sebesar **`0,48 per 100.000`** sementara sel tabel Lampiran 62.a dibiarkan kosong. Perhitungan ulang dengan populasi BPS 2021 (`272.682.500` jiwa) menghasilkan **`1,075 per 100.000`** (angka `0,48` tidak konsisten secara matematis dengan `2.931` kasus).
3. **Pertukaran Baris Provinsi Tahun 2018 (`Bali` vs `Kalimantan Selatan`)**: Pada `Lampiran 6.23` (tahunan), `Bali = 480` (`IR = 11,18`) dan `Kalimantan Selatan = 251` (`IR = 6,00`), yang terverifikasi benar terhadap rasio populasi serta narasi KLB Kalsel (`251`). Namun pada `Lampiran 6.24` (bulanan) dan `Lampiran 6.25` (umur/vaksinasi), angka `251` dan `480` **tertukar antar kedua provinsi**. Total nasional (`8.429`) tidak terdampak.
4. **Selisih $\pm 1$ Kasus Tahun 2021 antar-Lampiran**: `Lampiran 62.a` mencatat `DKI Jakarta = 489` dan `Papua Barat = 20`, sedangkan `Lampiran 62.c` & `62.d` mencatat `DKI Jakarta = 488` dan `Papua Barat = 21` (saling mengkompensasi sehingga total nasional tetap `2.931`).
5. **Patahan Struktural Pandemi COVID-19 (April 2020 – September 2021)**: Kasus bulanan jatuh dari `650` (Mar 2020) menjadi `168` (Apr 2020) dan `94` (Mei 2020), dan narasi Kemenkes secara eksplisit mengonfirmasi pengalihan tenaga surveilans ke COVID-19 sebelum kembali melonjak di Q4 2021 (`450`, `610`, `695`).
6. **Kesalahan Terminologi Narasi KLB**: Narasi Profil 2018–2020 menyebut `"85 kasus KLB"`, `"32 kasus KLB"`, `"6 kasus KLB"` padahal `85`, `32`, `6` adalah **frekuensi kejadian KLB** (`Lampiran 6.26/62.e`), bukan jumlah penderita.

---

### 4.3 Audit Data Cakupan Imunisasi (Kemenkes PDF vs WUENIC & Data360)

#### A. Perbandingan Lintas-Sumber Nasional (2017–2025)

| Tahun | MCV1 Kemenkes Adm (%) | MCV1 WUENIC Adm (%) | MCV1 WUENIC Official (%) | **MCV1 WUENIC Estimate (%)** | GoC MCV1 | MCV2 Kemenkes Adm (%) | MCV2 WUENIC Adm (%) | MCV2 WUENIC Official (%) | **MCV2 WUENIC Estimate (%)** | GoC MCV2 | BIAS Kelas 1 Kemenkes (%) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2017** | 91,8 | 92 | 90 | **90** | `•` | 62,6 | 63 | — | **63** | `•` | 96,19 *(luar Jawa)* |
| **2018** | 92,0 | 92 | 85 | **89** | `•••` | 67,14 | 67 | 52 | **67** | `•` | 44,99 *(16 prov NaN)* |
| **2019** | 95,1 | 95 | 88 | **88** | `•` | 72,7 | 73 | 71 | **71** | `••` | 89,40 |
| **2020** | 86,2 | 86 | 76 | **76** | `•` | 64,7 | 65 | 49 | **60** | `•` | 46,40 |
| **2021** | 87,0 | 87 | 76 | **72** | `•` | 58,5 | 61 | 58 | **53** | `•` | 58,40 |
| **2022** | — | 103 *(>100%)* | 92 | **92** | `••` | — | 98 | 87 | **71** | `•` | — |
| **2023** | — | 95 | 82 | **82** | `•` | — | 78 | 69 | **69** | `••` | — |
| **2024** | — | 92 | 85 | **85** | `••` | — | 82 | 82 | **82** | `••` | — |
| **2025** | — | 85 | 86 | **85** | `••` | — | 78 | 70 | **78** | `••` | — |

#### B. Temuan Kualitas Data Imunisasi
1. **Bias Sistematis Cakupan Administratif Kemenkes vs Estimasi Terkalibrasi WUENIC**:
   - Data `Profil Kesehatan` mencerminkan **cakupan administratif** (`MCV1 Kemenkes Adm` hampir identik dengan baris `Administrative` WUENIC), yang pada tahun 2019–2021 lebih tinggi **7–15 poin persentase** daripada `WUENIC Estimate` (mis. MCV1 2021: `87,0%` vs `72%`; MCV2 2021: `58,5%` vs `53%`).
   - Catatan WUENIC (hal. 21 & 24) menjelaskan penyebabnya: ketidakakuratan penyebut sasaran bayi/baduta (*denominator bias*, termasuk penurunan target sasaran 6–16% pada 2021–2022), *under-reporting* sektor swasta, dan tercampurnya dosis kampanye intensifikasi (2022 MCV1 administratif mencapai **`103%`**).
   - Sebagian besar estimasi WUENIC 2017–2022 memiliki *Grade of Confidence* rendah (`•`) karena ditantang isu penyebut (`D-`) atau pelaporan (`R-`), tanpa interval kepercayaan statistik formal.
2. **Keselarasan Sempurna `BB4567B_ALL_LATEST.csv` vs `wuenic_idn.pdf` (MCV2)**:
   - Subset Indonesia pada `BB4567B_ALL_LATEST.csv` (25 baris, 2000–2024) memiliki **0 nilai hilang**, **0 duplikat**, dan untuk periode 2014–2024 nilainya **identik 100%** dengan `WUENIC Estimate` MCV2 (`selisih = 0,0`). Namun `BB4567B_ALL_LATEST.csv` hanya memuat MCV2 (tanpa MCV1) dan berhenti di 2024 (sedangkan `wuenic_idn.pdf` mencakup hingga 2025 untuk MCV1, MCV2, dan RCV1).
   - Catatan penting seri panjang `BB4567B`: MCV2 2000–2002 bernilai `0,0%` (belum masuk program rutin), mulai 2003 (`21%`) hingga 2013 (`76%`) menggunakan pelaporan berbasis sekolah (kelas 1 SD), lalu turun artifisial menjadi `28%` (2014) dan `31%` (2015) akibat **perubahan definisi pelaporan usia sasaran (<3 tahun / baduta 18–24 bulan)** yang terkonfirmasi di catatan `wuenic_idn.pdf` hal. 25!
3. **Outlier Administratif Provinsi & Efek Kampanye MR Massal (2017–2018)**:
   - Banyak provinsi melampaui 100% cakupan MCV1 (mis. Jambi `108,5%` 2017; Kepri `108,4%` 2018; Bali `104,8%` 2019) dan `dropout rate` negatif (hingga `-12,8%` Kalteng 2018).
   - Outlier ekstrem MCV2 terdapat pada **Papua Barat 2018 = `266,00%**`** dan DKI Jakarta 2018 = `112,86%`.
   - **Kampanye MR Massal (SIA)** di Pulau Jawa (Okt 2017, sasaran 9 bln – <15 thn) dan luar Jawa (2018) menyebabkan BIAS Kelas 1 di 6 provinsi Jawa dicatat `0` pada 2017 dan 16 provinsi bernilai `NaN` (`-`) pada 2018, serta anomali salah ketik sasaran kelas 1 Maluku Utara 2019 (`111.067` vs ~27 ribu siswa, membuat cakupan turun semu menjadi `19,54%`). Penting bagi pemodelan Stage 4: **SIA 2017–2018 tidak tercatat dalam angka rutin WUENIC** (sesuai pernyataan eksplisit halaman 2 `wuenic_idn.pdf`), padahal secara epidemiologis berdampak langsung memotong kasus pada akhir 2017–2018!
4. **Selisih Penjumlahan 1 Dosis pada PDF Imunisasi**: Pada MCV1 2018 (`4.341.862` vs `4.341.863`) dan MCV2 2019 (`3.416.772` vs `3.416.773`, akibat baris Aceh `17.986 L + 11.259 P = 29.244`), selisihnya hanya 1 dosis (~0,00002%) dan tidak memengaruhi rasio nasional.

---

### 4.4 Audit Data Demografi BPS (2017–2026)

| Tahun | Jumlah Provinsi | Penduduk Nasional BPS (Ribu Jiwa) | Jumlah Provinsi Terhitung (Ribu) | Selisih (Ribu) | Laju Pertumbuhan Nasional (%/thn) | Basis Proyeksi & Catatan Kualitas |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **2017** | 34 | 261.890,9 | 261.890,9 | 0,0 | 1,34 | Proyeksi SUPAS 2015 / SP 2010; bersih tanpa catatan kaki di CSV. |
| **2018** | 34 | 265.015,3 | 265.015,3 | 0,0 | 1,33 | Proyeksi SUPAS 2015 / SP 2010; bersih. |
| **2019** | 34 | 268.074,6 | 268.074,3 | +0,3 | 1,31 | Proyeksi 2010–2035; mulai memuat 3 baris catatan kaki HTML (`<sup>`). |
| **2020** | 34 | 270.203,9 | 270.204,0 | -0,1 | 1,25 | **Patahan basis Sensus Penduduk 2020 (Sept)**; Kalimantan Utara *missing* growth rate (`...`). |
| **2021** | 34 | 272.682,5 | 272.682,4 | +0,1 | 1,22 | Proyeksi Interim 2020–2023 (Juni); variasi nama kolom `Sex Ratio`. |
| **2022** | 34 | 275.773,8 | 275.774,0 | -0,2 | 1,17 | Proyeksi Interim 2020–2023; 3 provinsi baru Papua masih digabung ke Papua. |
| **2023** | **38** | 278.696,2 | 278.696,1 | +0,1 | 1,13 | Proyeksi SP 2020–2050; **4 provinsi baru Papua bernilai `'...'` (`NaN`)** (tergabung di Papua/Papua Barat). |
| **2024** | 38 | 281.603,8 | 281.603,9 | -0,1 | 1,11 | Proyeksi SP 2020–2050; seluruh 38 provinsi terisi lengkap. |
| **2025** | 38 | 284.438,8 | 284.438,6 | +0,2 | 1,09 | Proyeksi SP 2020–2050; seluruh 38 provinsi terisi lengkap. |
| **2026** | 38 | 287.198,4 | 287.198,4 | 0,0 | 1,07 | Proyeksi SP 2020–2050; seluruh 38 provinsi terisi lengkap. |

**Temuan kritis demografi**:
- **Keselarasan Nasional Tinggi, Namun Patahan Provinsi Tajam pada 2019 $\to$ 2020**: Total nasional BPS meningkat mulus sebesar `+0,79%` pada 2019–2020 (`268,07` juta $\to$ `270,20` juta), tetapi pada level provinsi terjadi pergeseran tajam akibat transisi SUPAS 2015 ke SP 2020 (mis. Papua `+27,35%`, Papua Barat `+18,18%`, Riau `-8,28%`, Banten `-7,91%`). Ini semakin menguatkan keputusan **`DEC-005`** agar model utama dijalankan pada tingkat **Nasional Indonesia**.
- **Pembersihan Struktural Wajib Saat Parsing**: Berkas BPS 2019–2026 memuat 2–6 baris catatan kaki HTML (`<sup>...</sup>`, `Keterangan`) di bagian bawah tabel dan nilai `'...'` yang tidak boleh dibiarkan masuk sebagai baris provinsi atau merusak tipe numerik.

---

### 4.5 Audit Relevansi `00_SOURCE_DATA/360_Indonesia/` (36 Subfolder, 168 Berkas)

Audit lengkap terhadap seluruh 36 indikator (`02_DATA_AUDIT/sdg360_indonesia_audit.csv`) menemukan:
1. **Seluruh 36 dataset hanya beresolusi Nasional Indonesia dan Tahunan (`0` indikator campak/rubela)**: Tidak ada satu pun indikator kasus campak maupun cakupan imunisasi MCV1/MCV2 di dalam folder `360_Indonesia/`.
2. **Identifikasi 3 folder berkode tanpa deskripsi nama**: `608DE39` (*hypertension prevalence adults 30–79*), `BEFA58B` (*adult obesity 18+*), dan `EF93DDB` (*child/adolescent obesity 5–19*) — ketiganya di luar cakupan riset campak.
3. **Klasifikasi Final 36 Indikator**:
   - **28 indikator (77,8%) — *Exclude from Measles Modelling***: NCD (hipertensi, obesitas, CVD/diabetes, tembakau, alkohol), kekerasan/cedera/bunuh diri, lingkungan/polusi/WASH, serta penyakit menular lain (malaria, TB, HIV, NTDs, Hepatitis B).
   - **7 indikator (19,4%) — *Background Context Only (Non-Measles)***: kepadatan dokter (`217795A`), perawat/bidan (`5C8435F`), apoteker (`45CA7C8`), belanja kesehatan pemerintah (`B9C6C79`), kematian balita (`2322814`), *stunting* (`5F8A486`), dan *wasting* (`FC5231F`) — hanya layak sebagai narasi latar belakang determinan kesehatan anak/sistem kesehatan (bukan variabel masukan model ODE).
   - **1 indikator (2,8%) — *Secondary Contextual Benchmark (Non-Measles Vaccine)***: `F8E084C_3.B.1` (*DTP3 immunization coverage among 1-year-olds*, 2000–2024: `85%` [2017–2019], `77%` [2020], `67%` [2021], `91%` [2022], `83%` [2023], `78%` [2024]). Dapat digunakan secara opsional di EDA sebagai **pembanding disrupsi layanan imunisasi rutin** (non-campak) selama pandemi COVID-19.

---

### 4.6 Penilaian Kompatibilitas Penggabungan Dataset untuk Fokus Nasional Indonesia

| Aspek Penyelarasan | Kasus Campak (`measles_cases/`) | Imunisasi (`immunization/` + PDF) | Demografi (`population/`) | Status Kompatibilitas |
| :--- | :--- | :--- | :--- | :--- |
| **Cakupan Geografis** | Nasional + 34 Prov | Nasional (WUENIC/BB4567B) + 34 Prov (PDF) | Nasional + 34 Prov (2017–22) / 38 Prov (2023–26) | **Kompatibel Penuh di Level Nasional (`Indonesia`)** |
| **Rentang Waktu** | **2017–2021** | 2000–2024 (`BB4567B`), 2014–2025 (`wuenic_idn`), 2017–2021 (PDF) | **2017–2026** | **Irisan penuh (kalibrasi): 2017–2021**; data 2022–2026 hanya untuk proyeksi/skenario |
| **Resolusi Waktu** | **Bulanan (60 titik)** & Tahunan | **Tahunan** | **Tahunan** (pertengahan tahun) | Dapat digabung di level nasional dengan interpolasi/fungsi bertahap (*stepwise*) tahunan pada $N(t)$ dan $v_1(t), v_2(t)$ |
| **Definisi / Satuan** | **Suspek campak** (tercampur rubela & negatif) | Persentase cakupan rutin (% *surviving infants* / *baduta*) | Ribu jiwa (dikonversi ke jiwa) & % laju pertumbuhan/thn | **Perlu Model Observasi Eksplisit**: Kasus suspek $\neq$ terkonfirmasi campak $\neq$ prevalensi aktif $I(t)$ |

---

## 5. Interpretation

Hasil Stage 2 ini menghasilkan **empat implikasi metodologis yang menentukan** arah Stage 3 (EDA) dan Stage 4 (Pengembangan Model Matematis):

1. **Peningkatan Signifikan Daya Informasi untuk Estimasi Parameter (60 Titik Bulanan)**:
   - Ditemukannya **60 titik observasi bulanan nasional (Januari 2017 – Desember 2021)** di lampiran *Profil Kesehatan Indonesia* jauh melampaui asumsi awal Stage 1B (yang mengira data mungkin hanya tahunan 5 titik).
   - Dengan 60 titik bulanan, perbandingan terkuantifikasi antara **SIR vs SEIR vs model dua-dosis ($SV_1V_2EIR$)** (`GAP-3` & `RQ-2`) serta estimasi laju transmisi $\beta$, $R_c$, dan sensitivitas model observasi (`RQ-3`) menjadi **layak secara matematis dan komputasional** apabila parameter biologis ($1/\sigma, 1/\gamma, \varepsilon_1, \varepsilon_2$) dijangkarkan dari literatur Stage 1B (`LIT-033`, `LIT-034`, `LIT-035`).
2. **Wajib Menangani Masalah Definisi Kasus & Disrupsi Surveilans 2020–2021 pada Model Observasi**:
   - Karena data bulanan adalah **suspek campak** (yang pada sampel KLB 2018–2021 mengandung proporsi rubela signifikan, hingga 79,5% di KLB 2021) dan mengalami kejatuhan pelaporan drastis sejak April 2020 akibat COVID-19, **model observasi tidak boleh mengasumsikan $\rho$ konstan tanpa uji sensitivitas atau pembedaan rezim pra-pandemi (2017–Mar 2020) vs pandemi (Apr 2020–2021)**.
   - Hal ini juga berdampak pada **strategi validasi (Stage 6)**: membagi data secara naif ke *training* 2017–2019 dan *testing* 2020–2021 akan membandingkan rezim pra-COVID dengan rezim disrupsi surveilans COVID-19; perlu desain validasi yang sadar rezim (*regime-aware validation*) atau evaluasi khusus periode 2017–awal 2020 dan 2020–2021 secara terpisah/terparameterisasi.
3. **Pemilihan Seri Cakupan Imunisasi (`WUENIC Estimate` vs `Kemenkes Administrative`) & Peran SIA 2017–2018**:
   - Karena cakupan administratif Kemenkes sering melampaui 100% di level provinsi dan lebih tinggi 7–15 poin dari WUENIC pada 2019–2021, **estimasi utama cakupan rutin untuk kalibrasi nasional sebaiknya menggunakan `WUENIC Estimate`** (`MCV1` dan `MCV2`), sementara angka administratif Kemenkes dipakai untuk **analisis sensitivitas** dan konteks lokal (`Gap` pelaporan). Selain itu, efek **Kampanye MR 2017–2018** perlu dipertimbangkan secara eksplisit sebagai guncangan (*pulse*) pengurang rentan di Stage 4 karena tidak tercakup dalam seri rutin WUENIC.
4. **Penyempurnaan Kandidat Pertanyaan Penelitian (`RQ-1` – `RQ-4`)**:
   - Keempat kandidat RQ dari Stage 1B **tetap valid dan justru menguat** pada fokus **Nasional Indonesia**, dengan dua penyesuaian ruang lingkup yang jujur terhadap data:
     - Pada `RQ-1`: analisis temporal dapat mengeksplorasi **deret waktu bulanan 2017–2021**, distribusi umur/vaksinasi suspek tahunan, serta perbandingan spasial antar-provinsi sebagai konteks deskriptif (dengan catatan anomali Bali/Kalsel 2018 dan patahan populasi 2020).
     - Pada `RQ-3` & `RQ-4`: kalibrasi difokuskan pada jendela **2017–2021**, sedangkan angka cakupan WUENIC **2022–2025** dan demografi BPS **2022–2026** digunakan sebagai dasar **simulasi skenario prospektif** risiko resurgensi dan target penutupan kesenjangan MCV1/MCV2 (bukan uji prediksi observasi aktual pasca-2021 karena data kasus 2022–2026 tidak tersedia di repositori).

---

## 6. Limitations

1. **Ketiadaan Data Kasus Surveilans Pasca-2021 (2022–2026)**: Di `00_SOURCE_DATA/measles_cases/` hanya tersedia *Profil Kesehatan Indonesia* 2017–2021. Oleh sebab itu, lonjakan campak Indonesia tahun 2022–2023 yang tercatat di literatur (`LIT-007`) belum dapat dipakai untuk validasi *out-of-sample* kecuali peneliti menyediakan berkas data kasus tahun 2022–2025 di tahap selanjutnya.
2. **Tidak Ada Deret Bulanan Terkonfirmasi Laboratorium**: Pemisahan kasus positif campak vs rubela vs negatif hanya tersedia di tingkat tahunan untuk sampel KLB (`Lampiran 6.26/62.f`), sedangkan deret 60 bulan (`Lampiran 6.23/62.c`) hanya berupa agregat **suspek campak** tanpa stratifikasi lab maupun stratifikasi umur per bulan.
3. **Ketiadaan Angka Kematian & Kasus Berdasarkan Jenis Kelamin pada Seluruh Tahun**: Kolom kematian campak rutin dihapus dari Lampiran PD3I mulai 2019 (hanya tersisa kematian KLB), sementara stratifikasi L/P baru muncul mulai 2019.
4. **Ketidakpastian Kualitas Denominator & *Grade of Confidence* WUENIC**: Seri WUENIC 2017–2022 banyak berstatus kepercayaan rendah (`•`) dan tidak menyediakan interval ketidakpastian probabilistik baku; selain itu BPS mengalami transisi metodologis SUPAS 2015 $\to$ SP 2020 pada tahun 2020.
5. **Keterbatasan Ekstraksi Gambar PDF**: Grafik batang/peta pada bab narasi PDF bukan merupakan sumber tabel utama; seluruh ekstraksi kuantitatif hanya diambil dari tabel lampiran resmi PDF yang dapat diverifikasi karakter-per-karakter.

---

## 7. Research Decisions Required

Sebelum Stage 2 disetujui (`APPROVE`) dan Stage 3 (EDA) dijalankan, peneliti dimohon memutuskan 4 poin berikut:

1. **Persetujuan Kelengkapan Audit & Dataset Ekstraksi Awal (`02_DATA_AUDIT/processed_data/`)**: Apakah 9 berkas hasil ekstraksi setia (*faithful extraction*) dan kamus data (`02_DATA_AUDIT/data_dictionary.csv`) sudah dapat diterima sebagai landasan resmi Stage 3 (EDA)?
2. **Penanganan 4 Inkonsistensi PDF Kasus (2018 & 2021) pada Stage 3**:
   - Untuk **fokus utama Nasional Indonesia**, total kasus nasional tetap konsisten (`8.429` pada 2018; `2.931` pada 2021).
   - Namun jika Stage 3 menyajikan grafik konteks antar-provinsi: apakah pada 2018 kasus `Bali`/`Kalimantan Selatan` akan memakai angka tabel tahunan + narasi KLB + IR (`Bali = 480`, `Kalsel = 251`, sambil memberi catatan bahwa tabel bulanan PDF sumber tertukar), atau membiarkan tabel bulanan apa adanya dengan penandaan (*flag*)?
   - Demikian pula untuk revisi 2020 (`3.382` di *Profil 2020* vs `3.434` di *Profil 2021*): disarankan mempertahankan `3.382` (karena rincian bulanan dan 34 provinsi hanya tersedia untuk `3.382`) sambil mencatat revisi `3.434` secara eksplisit di keterbatasan.
3. **Pilihan Seri Cakupan Vaksinasi Utama untuk EDA & Model (`WUENIC Estimate` vs `Kemenkes Administrative`)**: Apakah peneliti menyetujui penggunaan **`WUENIC Estimate` (MCV1 & MCV2)** sebagai seri cakupan utama tingkat nasional (karena sudah terkoreksi bias denominator dan menyambung hingga 2025), sementara cakupan administratif Kemenkes digunakan sebagai pembanding dan analisis sensitivitas?
4. **Klasifikasi `00_SOURCE_DATA/360_Indonesia/`**: Apakah peneliti menyetujui penutupan status `360_Indonesia` sebagai *out of scope* untuk 28 indikator, *background context only* untuk 7 indikator sistem kesehatan/gizi/mortalitas, dan *optional secondary benchmark* hanya untuk `F8E084C_3.B.1` (DTP3)?

---

## 8. Files Created or Modified

| Status | Jalur Berkas | Keterangan |
| :--- | :--- | :--- |
| **Dibuat** | `02_DATA_AUDIT/audit_pipeline.py` | Skrip Python terstruktur dan *reproducible* untuk inventarisasi, ekstraksi setia 5 PDF + 10 CSV + WUENIC + 360_Indonesia, serta 6 jenis uji validasi kualitas. |
| **Dibuat** | `02_DATA_AUDIT/generate_data_dictionary.py` | Skrip pembuat kamus data otomatis dari seluruh tabel teraudit. |
| **Dibuat** | `02_DATA_AUDIT/dataset_inventory.csv` | Inventaris lengkap 188 berkas di `00_SOURCE_DATA/`. |
| **Dibuat** | `02_DATA_AUDIT/data_dictionary.csv` & `02_DATA_AUDIT/data_dictionary.md` | Kamus data lengkap (132 kolom lintas 9 tabel terstruktur). |
| **Dibuat** | `02_DATA_AUDIT/sdg360_indonesia_audit.csv` | Audit relevansi 36 indikator pada `00_SOURCE_DATA/360_Indonesia/`. |
| **Dibuat** | `02_DATA_AUDIT/audit_checks_summary.json` | Ringkasan kuantitatif terverifikasi seluruh uji validasi silang. |
| **Dibuat** | `02_DATA_AUDIT/processed_data/*.csv` (9 berkas) | Dataset hasil ekstraksi mentah terstruktur (kasus bulanan nasional 60 bulan, bulanan provinsi, tahunan PD3I, umur & vaksinasi, KLB & lab, imunisasi Kemenkes, populasi BPS 2017–2026, WUENIC 2014–2025, Data360 MCV2 2000–2024). |
| **Dibuat** | `02_DATA_AUDIT/stage_2_report.md` | Laporan Stage 2 dalam format baku 10 bagian (`AGENTS.md` Bagian 6). |
| **Dimodifikasi** | `requirements.txt` | Mencatat versi paket terpasang (`pandas==3.1.2`, `numpy==2.5.5`, `PyYAML==6.0.4`, `pypdf==7.2.0`, `pdfplumber==0.11.11`, `pymupdf==2.2`). |
| **Dimodifikasi** | `research_config.yaml` | Memperbarui `supplementary_360_indonesia` (`review_status: "audited"`) serta status Stage 2 menjadi `PENDING APPROVAL` (`Stage 3–8` tetap `LOCKED`). |
| **Dimodifikasi** | `09_RESEARCH_LOG/progress.md` | Memperbarui pelacak tahap dan log aktivitas Stage 2 (`PENDING APPROVAL`). |
| **Tidak Dimodifikasi** | `00_SOURCE_DATA/*` | Seluruh 188 berkas sumber asli tetap utuh 100% (*read-only*). |

*(Catatan: Sesuai permintaan peneliti untuk laporan kemajuan eksternal kepada dosen pembimbing/pengampu, disiapkan pula berkas terpisah di `09_RESEARCH_LOG/laporan_progres_kelompok.md`.)*

---

## 9. Recommendation for Next Stage

Apabila **Stage 2 — Data Audit** ini disetujui (`APPROVE`), tahap berikutnya yang direkomendasikan adalah **STAGE 3 — EXPLORATORY DATA ANALYSIS (`03_EDA/`)** untuk:
1. Memvisualisasikan dan menganalisis secara deskriptif **deret waktu bulanan nasional 60 bulan (2017–2021)**, mengidentifikasi pola musiman pra-pandemi (2017–Mar 2020), patahan disrupsi COVID-19 (Apr 2020–Sep 2021), dan sinyal lonjakan Q4 2021.
2. Menghitung laju insidensi terstandar populasi nasional (menguji konsistensi denominator BPS 2017–2021) serta mengevaluasi distribusi umur, proporsi suspek tervaksinasi, dan rasio konfirmasi lab Campak vs Rubela pada KLB.
3. Menganalisis kesenjangan cakupan rutin **MCV1 dan MCV2 (`WUENIC Estimate` 2014–2025 vs Kemenkes 2017–2021 vs DTP3 pembanding)** terhadap ambang eliminasi WHO ($\ge 95\%$) sebagai landasan empiris untuk merancang struktur kompartemen dan skenario model di Stage 4.
4. Menyimpan seluruh skrip/notebook EDA di `03_EDA/notebooks/` dan gambar resolusi publikasi di `03_EDA/figures/`.

---

## 10. Approval Status

**APPROVED** *(Disetujui secara eksplisit oleh peneliti pada 2026-12-02)*

### Keputusan Peneliti yang Ditetapkan (`DEC-007` – `DEC-010`)
1. **Kelengkapan Audit & Dataset Ekstraksi (`DEC-007`)**: **Disetujui** — 9 berkas ekstraksi setia pada `02_DATA_AUDIT/processed_data/` dan kamus data (`02_DATA_AUDIT/data_dictionary.csv`) ditetapkan sebagai landasan resmi Stage 3 (EDA).
2. **Penanganan Inkonsistensi PDF 2018/2020/2021 (`DEC-008`)**: **Disetujui** — Fokus utama tetap pada seri nasional konsisten (`3.382` pada 2020; `2.931` pada 2021 dengan IR terhitung ulang BPS `1,075/100rb`), sementara catatan anomali provinsi (Bali/Kalsel 2018) dan revisi narasi (`3.434`) didokumentasikan secara eksplisit bila konteks subnasional ditampilkan.
3. **Seri Cakupan Vaksinasi Utama (`DEC-009`)**: **Disetujui** — **`WUENIC Estimate` (MCV1 & MCV2)** ditetapkan sebagai seri cakupan imunisasi rutin nasional utama, dengan data administratif Kemenkes sebagai pembanding dan analisis sensitivitas.
4. **Klasifikasi `360_Indonesia/` (`DEC-010`)**: **Disetujui** — 28 indikator *out of scope* dieksklusi, 7 indikator sebagai konteks latar belakang non-masukan model, dan `F8E084C_3.B.1` (DTP3) sebagai pembanding sekunder opsional disrupsi imunisasi.

*(Persetujuan Stage 2 ini **hanya** membuka izin **Stage 3 — Exploratory Data Analysis**. Stage 4–8 tetap berstatus `LOCKED`.)*
