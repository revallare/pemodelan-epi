# Kamus Data Proyek (*Data Dictionary*)

**Proyek**: `MEASLES-MATHEMATICAL-MODELLING` — *Mathematical Modelling of Measles Transmission in Indonesia*  
**Tahap**: `STAGE 2 — DATA AUDIT`  
**Tanggal**: 2026-12-02  
**Prinsip Integritas**: Seluruh variabel di bawah ini mendokumentasikan struktur, satuan asli, resolusi waktu, dan resolusi geografis berkas sumber pada `00_SOURCE_DATA/` secara *read-only* tanpa mengubah berkas asli.

---

## 1. Dataset Kasus Campak & Imunisasi Provinsi (`00_SOURCE_DATA/measles_cases/`)

**Berkas Sumber**:
- `Profil-Kesehatan-Indonesia-2017.pdf` (496 hlm., data per 15 Maret 2018)
- `profil-kesehatan-indonesia-2018.pdf` (556 hlm., data per 10 Januari 2019)
- `Profil-Kesehatan-Indonesia-2019.pdf` (487 hlm., terbit 4 April 2020)
- `Profil-Kesehatan-Indonesia-2020.pdf` (480 hlm., terbit 31 Maret 2021)
- `Profil-Kesehatan-Indonesia-2021.pdf` (538 hlm., terbit 16 April 2022)

**Sumber Resmi**: Direktorat Jenderal Pencegahan dan Pengendalian Penyakit (Ditjen P2P), Kementerian Kesehatan RI.  
**Resolusi Geografis**: Nasional + 34 Provinsi (seluruh tahun 2017–2021 menggunakan struktur 34 provinsi).  
**Resolusi Waktu**: Bulanan (`Jan`–`Des`, total 60 bulan berturut-turut Jan 2017–Des 2021) dan Tahunan.

### 1.1 Tabel Lampiran Kasus Suspek Campak Bulanan per Provinsi
*(2017: Lampiran 6.23 hlm. PDF 457; 2018: Lampiran 6.24 hlm. PDF 510; 2019: Lampiran 62.c hlm. PDF 445; 2020: Lampiran 62.c hlm. PDF 445; 2021: Lampiran 62.c hlm. PDF 495)*

| Nama Variabel (Asli) | Tipe Data | Satuan Asli | Definisi Operasional & Catatan Audit |
| :--- | :--- | :--- | :--- |
| `No` | Integer | — | Nomor urut provinsi (`1`–`34`). |
| `Provinsi` | String | Nama provinsi | 34 provinsi + baris agregat `Indonesia`. Terdapat inkonsistensi ejaan minor antar-tahun/tabel (`DKI Jakarta` vs `Jakarta`; `DI Yogyakarta` vs `D.I. Yogyakarta`; `Kep. Bangka Belitung` vs `Kepulauan Bangka Belitung`). |
| `Jan` s.d. `Des` | Integer | Kasus suspek / bulan | Jumlah **kasus suspek campak** (*suspected measles cases* berbasis klinis demam + ruam) yang dilaporkan per bulan kalender. **Bukan** kasus terkonfirmasi laboratorium dan **bukan** prevalensi infeksius aktif $I(t)$. |
| `Total` | Integer | Kasus suspek / tahun | Jumlah kumulatif 12 bulan per provinsi dan nasional (`2017: 15.104`, `2018: 8.429`, `2019: 8.819`, `2020: 3.382`, `2021: 2.931`). Pada 2021 terdapat selisih 1 kasus DKI Jakarta antara Lampiran 62.a (`489`) dan Lampiran 62.c (`488`). |

### 1.2 Tabel Lampiran Ringkasan Tahunan, Umur, Status Vaksinasi, dan KLB Lab
*(Ringkasan PD3I/IR: 2017 Lamp. 6.22; 2018 Lamp. 6.23; 2019–2021 Lamp. 62.a. Umur & Vaksinasi: 2017 Lamp. 6.24; 2018 Lamp. 6.25; 2019–2021 Lamp. 62.d. KLB & Lab: 2017 Lamp. 6.25–6.26; 2018 Lamp. 6.26–6.27; 2019–2021 Lamp. 62.e–62.f)*

| Nama Variabel | Tipe Data | Satuan Asli | Definisi Operasional & Catatan Audit |
| :--- | :--- | :--- | :--- |
| `Incidence Rate (IR) Suspek Campak` | Float | Kasus per 100.000 penduduk | Angka insidensi suspek campak tahunan. **Catatan Audit Kritis**: IR narasi 2021 tercatat `0,48/100.000`, namun perhitungan ulang `2.931 / 272.682.500 × 100.000` menghasilkan **`1,075/100.000`**; wajib dihitung ulang secara transparan dari denominator BPS pada Tahap 3. |
| `Suspek Menurut Kelompok Umur` | Integer | Kasus | Stratifikasi `<1 Tahun`, `1–4 Tahun`, `5–9 Tahun`, `10–14 Tahun`, `>14 Tahun`, dan `Tidak Diketahui` (2018–2021) beserta subkolom `Divaksinasi` (minimal 1 dosis) dan `Total`. |
| `Frekuensi KLB Suspek Campak` | Integer | Kejadian KLB | Definisi Kemenkes: $\ge 5$ kasus suspek campak dalam 4 minggu berturut-turut yang mengelompok dan memiliki hubungan epidemiologis. |
| `Konfirmasi Laboratorium KLB` | Integer | Sampel serum & kejadian | Jumlah sampel darah (serum) yang diperiksa, terbagi atas `Campak` (IgM+), `Rubella` (IgM+), `Gabungan (Campak dan Rubella)`, `Negatif`, `Pending Lab`, dan `Tanpa Spesimen`. |

### 1.3 Tabel Lampiran Cakupan Imunisasi Campak/MR Administratif per Provinsi
*(MCV1 Bayi 0–11 bln: 2017 Lamp. 5.13; 2018 Lamp. 5.12; 2019–2021 Lamp. 39.a. MCV2 Baduta 18–24 bln: 2017 Lamp. 5.17; 2018 Lamp. 5.17; 2019–2021 Lamp. 40.a. BIAS Kelas 1 SD: 2017–2018 Lamp. 5.18; 2019–2021 Lamp. 40.b)*

| Nama Variabel | Tipe Data | Satuan Asli | Definisi Operasional & Catatan Audit |
| :--- | :--- | :--- | :--- |
| `Cakupan Campak/MR Bayi (MCV1 Admin)` | Integer & Float | Jumlah bayi & `%` sasaran | Persentase bayi (0–11 bulan) yang menerima 1 dosis imunisasi Campak/MR menurut laporan administratif Kemenkes. Dapat melampaui `100%` akibat bias proyeksi sasaran (mis. Jambi `108,5%` pada 2017). |
| `Cakupan Campak/MR2 Baduta (MCV2 Admin)` | Integer & Float | Jumlah anak & `%` sasaran | Persentase anak baduta (18–24 bulan) yang menerima dosis lanjutan Campak/MR2 menurut provinsi (mulai rutin nasional sejak 2014). |
| `Drop Out Rate DPT/HB/HiB(1) – Campak` | Float | `%` | Selisih persentase cakupan DPT1 terhadap Campak/MR1 pada bayi (`<5%` dianggap baik oleh Kemenkes; dapat bernilai negatif pada beberapa provinsi karena selisih pelaporan). |

---

## 2. Dataset Populasi Provinsi BPS (`00_SOURCE_DATA/population/`)

**Berkas Sumber**: 10 berkas CSV tahunan (`2017.csv` s.d. `2026.csv`).  
**Sumber Resmi**: Badan Pusat Statistik (BPS) RI (*Statistik Indonesia*).  
**Resolusi Geografis**: 34 Provinsi (2017–2022), 34 valid + 4 `'...'` (2023), dan 38 Provinsi (2024–2026) + baris total `Indonesia`.  
**Resolusi Waktu**: Tahunan (2017–2026).

| Nama Kolom (Asli) | Tipe Data | Satuan Asli | Nilai Hilang / Anomali | Definisi & Catatan Metodologis |
| :--- | :--- | :--- | :--- | :--- |
| `Provinsi` | String | Nama provinsi | Baris kosong & catatan kaki HTML (`Keterangan`, `<sup>`, `<i>`) pada 2019–2026 | 34 provinsi (2017–2022); 4 provinsi pemekaran Papua (`Papua Barat Daya`, `Papua Selatan`, `Papua Tengah`, `Papua Pegunungan`) muncul sebagai `'...'` pada 2023 dan bernilai numerik pada 2024–2026. |
| `Population (Thousand)` | Float | **Ribu jiwa** ($\times 10^3$) | `'...'` untuk 4 provinsi baru pada 2023 | Jumlah penduduk provinsi. **Patahan struktural (*structural break*)**: 2017–2019 memakai Proyeksi SP2010–2035 (Juni); 2020 memakai **SP2020 (September)**; 2021–2022 Proyeksi Interim 2020–2023; 2023–2026 Proyeksi SP2020–2050. |
| `Population Growth Rate` | Float | `%` per tahun | `'...'` pada 4 provinsi baru 2023 | Laju pertumbuhan penduduk tahunan. Periode basis pembanding berubah-ubah antar-file (2010–2020 vs 2020–2021/2022/2023/2024/2025). |
| `Percentage of Total Population` | Float | `%` | `'...'` pada 4 provinsi baru 2023 | Persentase distribusi penduduk provinsi terhadap total Indonesia. |
| `Population Density per sq.km (Km2)` | Integer/Float | Jiwa per $\text{km}^2$ | `'...'` pada 4 provinsi baru 2023 | Kepadatan penduduk berdasarkan luas wilayah Permendagri yang diperbarui berkala (Permendagri 137/2017, 72/2019, Kepmendagri 100.1.1-6117/2022, 300.2.2-2430/2025). |
| `Population Sex Ratio` | Float | Laki-laki per 100 perempuan | `'...'` pada 4 provinsi baru 2023 | Rasio jenis kelamin penduduk. |

---

## 3. Dataset Imunisasi Nasional WHO/UNICEF (`00_SOURCE_DATA/immunization/`)

### 3.1 `BB4567B_ALL_LATEST.csv` (WHO Data — MCV2 Global/Nasional)
- **Dimensi**: 5.106 baris data (seluruh negara, wilayah WHO, kelompok pendapatan Bank Dunia, dan global); **25 baris untuk Indonesia (`DIM_GEO_CODE_M49 = 360`)** tahun **2000–2024**.
- **Indikator Tunggal**: **Hanya `MCV2`** (*Measles (MCV2) immunization coverage*). Tidak memuat `MCV1` dan tidak memiliki rincian provinsi.

| Nama Kolom (Asli) | Tipe Data | Satuan Asli | Keterangan |
| :--- | :--- | :--- | :--- |
| `IND_ID` / `IND_CODE` / `IND_UUID` / `IND_PER_CODE` | String | Kode WHO | Seluruh 5.106 baris bernilai `BB4567BMCV2` / `MCV2` / `BB4567B` / `MCV2`. |
| `DIM_TIME` | Integer | Tahun | Tahun kalender (`2000`–`2024`). |
| `DIM_TIME_TYPE` | String | — | Seluruhnya `YEAR`. |
| `DIM_GEO_CODE_M49` | Integer | Kode UN M49 | Indonesia = `360`. |
| `DIM_GEO_CODE_TYPE` | String | — | `COUNTRY`, `WHOREGION`, `WORLDBANKINCOMEGROUP`, `GLOBAL`, `NATIONAL LIBERATION MOVEMENT`. |
| `DIM_PUBLISH_STATE_CODE` | String | — | Seluruh baris Indonesia berstatus `PUBLISHED`. |
| `IND_NAME` | String | — | `Measles (MCV2) immunization coverage`. |
| `GEO_NAME_SHORT` | String | — | Indonesia = `Indonesia`. |
| `RATE_PER_100_N` | Float | `%` (`0.0`–`100.0`) | Estimasi WUENIC cakupan MCV2 nasional (0 nilai hilang). **Patahan struktural 2014**: `76.0%` (2013) $\to$ `28.0%` (2014) karena peralihan pelaporan dari dosis sekolah BIAS (usia 6–7 thn) ke dosis baduta (<3 thn). |

### 3.2 `wuenic_idn.pdf` (WHO/UNICEF Estimates of National Immunization Coverage — 2025 Revision, Terbit 7 Juli 2026)
- **Dimensi**: 30 halaman PDF khusus Indonesia; data tahunan **2014–2025** untuk 10 antigen termasuk **MCV1 (hlm. 21–22)**, **RCV1 (hlm. 23)**, dan **MCV2 (hlm. 24–25)**, serta rincian survei rumah tangga (SDKI/DHS, Riskesdas, Susenas, Survei 2025) pada hlm. 26–30.
- **Resolusi Geografis**: Nasional (tidak ada data provinsi).

| Variabel pada Tabel MCV1 & MCV2 | Tipe Data | Satuan Asli | Definisi |
| :--- | :--- | :--- | :--- |
| `Estimate` | Integer | `%` | Estimasi resmi terkalibrasi WHO/UNICEF (**WUENIC 2025 revision**). Nilai MCV2 2014–2024 cocok **100% identik** dengan `BB4567B_ALL_LATEST.csv`. |
| `Estimate GoC` | Ordinal (`•`, `••`, `•••`) | Tingkat keyakinan | *Grade of Confidence* (`•••`: didukung data terlapor R+, denominator UN WPP 2024 D+, dan survei S+; `•`: ditantang minimal satu sumber `R-`/`D-`/`S-`). Bukan interval kepercayaan probabilistik. |
| `Official` | Integer | `%` | Estimasi resmi yang dilaporkan pemerintah RI ke WHO/UNICEF. |
| `Administrative` | Integer | `%` | Cakupan administratif mentah (dosis dibagi sasaran nasional; dapat >100%, mis. MCV1 `103%` pada 2022). |
| `Survey` | Integer | `%` | Cakupan dari survei rumah tangga terverifikasi (`-` jika tidak ada survei yang diterima pada tahun tersebut). |

---

## 4. Direktori Tambahan `00_SOURCE_DATA/360_Indonesia/` (Status Audit: Di Luar Inti Pemodelan)

- **Struktur**: 36 subdirektori indikator WHO Data360/SDG Indonesia (total 168 berkas CSV: `Dataset`, `Metadata`, `Code list`, `DDS - Data Dictionary`).
- **Hasil Audit**: **Nol (0) berkas memuat kata kunci `measles`, `MCV1`, atau `MCV2`**. Folder `F8E084C_3.B.1` hanya berisi `DTP3` (*Diphtheria-tetanus-pertussis*), sedangkan tiga folder tanpa label deskriptif (`608DE39`, `BEFA58B`, `EF93DDB`) masing-masing berisi prevalensi hipertensi dewasa, obesitas dewasa, dan obesitas anak/remaja.
- **Klasifikasi Final**: **Dieksklusi dari inti pemodelan transmisi campak** (*Excluded from Core Modelling — Supplementary Context Only*). Indikator seperti `DTP3` atau `Under-five mortality rate` hanya boleh dirujuk sebagai konteks sistem kesehatan bila diperlukan pada Tahap 7 (Diskusi).
