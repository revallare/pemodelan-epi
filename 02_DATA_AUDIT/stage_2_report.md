# Stage Report

**Tahap**: `STAGE 2 — DATA AUDIT`  
**Proyek**: `MEASLES-MATHEMATICAL-MODELLING` — *Mathematical Modelling of Measles Transmission in Indonesia*  
**Tanggal**: 2026-12-02  
**Berkas Laporan**: `02_DATA_AUDIT/stage_2_report.md`  
**Lampiran Terstruktur**: `02_DATA_AUDIT/dataset_inventory.csv` dan `02_DATA_AUDIT/data_dictionary.md`

---

## 1. Objective

Melaksanakan audit menyeluruh (*read-only*) terhadap seluruh dataset yang tersedia pada `00_SOURCE_DATA/` guna:
1. Menginventarisasi format berkas, variabel, rentang waktu, resolusi temporal, dan cakupan geografis.
2. Mendeteksi nilai hilang (*missing values*), duplikat, inkonsistensi internal/lintas-sumber, *outlier*, artefak pelaporan (*reporting artifacts*), dan patahan struktural (*structural breaks*).
3. Memverifikasi definisi kasus (*case definitions*) dan satuan pelaporan (*reporting units*).
4. Menilai secara definitif relevansi `00_SOURCE_DATA/360_Indonesia/` (yang sebelumnya berstatus `PENDING DATA AUDIT`).
5. Mengevaluasi kompatibilitas penggabungan antar-dataset (kasus campak, populasi, dan imunisasi MCV1/MCV2) serta menguji ulang kelayakan kandidat pertanyaan penelitian (`RQ-1` s.d. `RQ-4`) dari Stage 1B sebelum memasuki **Stage 3 — Exploratory Data Analysis**.

> **Batas Ruang Lingkup Stage 2**: Seluruh berkas pada `00_SOURCE_DATA/` diakses secara **hanya-baca (*read-only*)** dan **tidak dimodifikasi sedikit pun**. Belum ada dataset terproses yang ditulis ke `02_DATA_AUDIT/processed_data/` sebelum peneliti menyetujui aturan ekstraksi dan harmonisasi yang diusulkan pada Bagian 7.

---

## 2. Materials and Sources

Seluruh isi `00_SOURCE_DATA/` (188 berkas total pada 5 subdirektori) telah diaudit secara *read-only*:

1. **`00_SOURCE_DATA/measles_cases/` (5 berkas PDF, 50,6 MB total)**:
   - `Profil-Kesehatan-Indonesia-2017.pdf` (496 hlm.)
   - `profil-kesehatan-indonesia-2018.pdf` (556 hlm.)
   - `Profil-Kesehatan-Indonesia-2019.pdf` (487 hlm.)
   - `Profil-Kesehatan-Indonesia-2020.pdf` (480 hlm.)
   - `Profil-Kesehatan-Indonesia-2021.pdf` (538 hlm.)
2. **`00_SOURCE_DATA/population/` (10 berkas CSV BPS, 2017–2026)**:
   - `Population, Population Growth Rate, Percentage Distribution of Population, Population Density, and [Population] Sex Ratio by Province, 2017.csv` s.d. `2026.csv`.
3. **`00_SOURCE_DATA/immunization/` (2 berkas WHO/UNICEF)**:
   - `BB4567B_ALL_LATEST.csv` (WHO Data MCV2 global/nasional, 5.106 baris data, 2000–2024).
   - `wuenic_idn.pdf` (WHO & UNICEF WUENIC **2025 revision**, terbit 7 Juli 2026, 30 hlm., cakupan nasional 2014–2025 & survei 2001–2023).
4. **`00_SOURCE_DATA/360_Indonesia/` (36 subdirektori, 168 berkas CSV)**:
   - Paket indikator WHO Data360/SDG Indonesia (diaudit untuk menentukan status relevansi penelitian).
5. **`00_SOURCE_DATA/literature/` (3 berkas `.bibtex`)**:
   - Sudah diaudit penuh pada Stage 1A/1B (dicatat sebagai referensi silang dalam `dataset_inventory.csv`).

---

## 3. Methods

1. **Audit Skema & Kualitas CSV (*Read-Only*)**: Menggunakan skrip inspeksi PowerShell non-mutatif untuk memverifikasi jumlah baris, nama kolom, tipe nilai, duplikasi kunci (provinsi/tahun), nilai hilang eksplisit (`''`, `'-'`, `'...'`, `'NA'`), baris catatan kaki non-data, konsistensi penjumlahan provinsi terhadap baris total `Indonesia`, serta konsistensi lintas-tahun.
2. **Audit Teks & Tabel PDF (*Read-Only*)**:
   - Membaca penuh 30 halaman `wuenic_idn.pdf` secara visual & OCR untuk memverifikasi angka `Estimate`, `Official`, `Administrative`, `Survey`, `Grade of Confidence`, dan catatan metodologis WHO/UNICEF untuk MCV1 dan MCV2.
   - Menggunakan dekoder PDF *FlateDecode + ObjStm + ToUnicode CMap* (Node.js murni di dalam sandbox, *read-only*) untuk mengindeks dan memverifikasi seluruh halaman narasi Bab V (Imunisasi), Bab VI (Campak), dan tabel Lampiran pada kelima PDF *Profil Kesehatan Indonesia* (2017–2021), termasuk mencocokkan penjumlahan 12 bulan terhadap total tahunan dan membandingkan angka antar-tabel serta antar-edisi laporan.
3. **Pemindaian Relevansi `360_Indonesia/`**: Memeriksa metadata indikator seluruh 36 subdirektori dan melakukan pencarian kata kunci `measles|MCV1|MCV2` pada seluruh 168 berkas CSV.
4. **Evaluasi Kompatibilitas Penggabungan**: Memetakan irisan temporal, kesesuaian geografis (34 vs 38 provinsi), kesesuaian definisi kasus/vaksin, dan keterbatasan identifiabilitas model untuk menguji kelayakan `RQ-1`–`RQ-4`.

---

## 4. Results

### 4.1 Temuan Kritis pada `00_SOURCE_DATA/measles_cases/` (Profil Kesehatan Indonesia 2017–2021)

**Temuan Struktural Utama (Positif)**: Berbeda dari kekhawatiran awal pada Stage 1 bahwa data mungkin hanya berupa 5 angka tahunan, kelima PDF *Profil Kesehatan Indonesia* ternyata memuat **tabel Lampiran lengkap kasus suspek campak BULANAN × 34 PROVINSI untuk seluruh 5 tahun (60 bulan berturut-turut: Januari 2017 – Desember 2021)**, ditambah tabel stratifikasi umur & status vaksinasi suspek, frekuensi & konfirmasi laboratorium KLB, serta cakupan administratif MCV1 bayi dan MCV2 baduta per provinsi!

#### Tabel 1. Verifikasi Deret Waktu Nasional Kasus Suspek Campak Bulanan & Konfirmasi Lab KLB (2017–2021)

| Tahun | Tanggal Tarik / Terbit Data | Jan | Feb | Mar | Apr | Mei | Jun | Jul | Ags | Sep | Okt | Nov | Des | Total Tahunan (Lampiran) | IR Dilaporkan (/100k) | IR Hitung Ulang (/100k, BPS) | Prov. Lapor `0` Kasus | Lab KLB (Campak / Rubela / Total Serum) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **2017** | Per 15 Mar 2018 | 2.505 | 2.046 | 1.898 | 1.601 | 1.522 | 991 | 899 | 1.122 | 1.030 | 706 | 507 | 277 | **15.104** | 5,77 | 5,77 | **10** | 1.173 / 555 / 2.106 (55,7% Campak) |
| **2018** | Per 10 Jan 2019 | 1.432 | 1.061 | 1.149 | 1.009 | 713 | 321 | 555 | 706 | 802 | 502 | 163 | **16** | **8.429** | 3,18 | 3,18 | **2** | 296 / 350 / 704 (42,0% Campak; 49,7% Rubela) |
| **2019** | Terbit 4 Apr 2020 | 948 | 907 | 871 | 787 | 645 | 417 | 621 | 709 | 748 | 904 | 788 | 474 | **8.819** | 3,29 | 3,29 | **1** | 54 / 27 / 184 (29,3% Campak; 44,6% Negatif) |
| **2020** | Terbit 31 Mar 2021 | 920 | 872 | 650 | **168** | **94** | 118 | 112 | 90 | 78 | 83 | 132 | 65 | **3.382*** | 1,25* | 1,25 | **4** | 5 / 11 / 51 (**9,8% Campak**; 68,6% Negatif) |
| **2021** | Terbit 16 Apr 2022 | 91 | 104 | 153 | 189 | 163 | 149 | 71 | 100 | 156 | 450 | 610 | 695 | **2.931** | **0,48!!** | **1,075** | **3** | 4 / 58 / 73 (**5,5% Campak; 79,5% Rubela!**) |

*\*Pada narasi `Profil-Kesehatan-Indonesia-2021.pdf` (hlm. PDF 244), angka 2020 direvisi retrospektif menjadi **3.434 kasus** dengan IR tercatat `1,14/100.000` (meski 3.434 / 270,20 juta × 100.000 = `1,27/100.000`).*

#### Enam Isu Kualitas Data Kritis pada Dataset Kasus Campak (2017–2021)
1. **Definisi Kasus adalah *Suspek Campak* (Klinis), BUKAN Campak Terkonfirmasi Lab**: Seluruh tabel bulanan/provinsial merekam *suspek campak* (demam + ruam). Bukti konfirmasi laboratorium KLB pada berkas yang sama menunjukkan proporsi positif IgM campak merosot tajam dari **55,7% (2017)** dan **42,0% (2018)** menjadi **29,3% (2019)**, **9,8% (2020)**, dan hanya **5,5% (4/73 sampel pada 2021)** — sementara **79,5% (58/73) sampel KLB 2021 justru positif rubela**! Ini konsisten dengan `LIT-009` (Setiawaty et al., 2024) dan `LIT-007` (Chacko et al., 2023: campak terkonfirmasi 2021 hanya 1,4/juta).
2. **Artefak Pemotongan Pelaporan Desember 2018 (*Right-Truncation Artifact*)**: Data 2018 ditarik per **10 Januari 2019** (hanya 10 hari setelah akhir tahun), sehingga Desember 2018 tercatat anjlok drastis ke **16 kasus** (dari 502 di Okt dan 163 di Nov), lalu langsung melonjak kembali ke **948 kasus pada Januari 2019**. Ini adalah **artefak keterlambatan pelaporan (*reporting delay*)**, bukan penurunan epidemiologis!
3. **Disrupsi Surveilans COVID-19 Mulai April 2020**: Narasi resmi Kemenkes 2020 (`hlm. PDF 209`) dan 2021 (`hlm. PDF 245`) secara eksplisit menyatakan bahwa kejatuhan kasus sejak April 2020 (`Mar 650` $\to$ `Apr 168` $\to$ `Mei 94`) disebabkan pengalihan tenaga surveilans di seluruh jenjang ke penanganan COVID-19 sehingga surveilans PD3I tidak berjalan sesuai standar.
4. **Pelaporan Nol Semu (*Zero-Reporting Gaps*) Antar-Provinsi & Antar-Bulan**: Pada 2017, **10 provinsi** melaporkan tepat `0` kasus sepanjang tahun — termasuk **Jawa Tengah** (34,3 juta penduduk!), Bali, NTB, NTT, Kalsel, Kaltim, Sulteng, Maluku, Maluku Utara, dan Papua Barat — padahal pada 2019–2021 Jawa Tengah justru menjadi provinsi pelapor kasus terbanyak (1.562 kasus pada 2019; 680 pada 2020; 493 pada 2021). Di tingkat bulanan 2017, Sumatera Selatan berhenti melapor sejak April (`90, 80, 33, 0, 0, ... 0`) dan Aceh berhenti sejak Oktober (`... 23, 0, 0, 0`).
5. **Inkonsistensi Internal & Kesalahan Hitung IR pada Laporan 2021**:
   - **Discrepancy IR 2021**: Narasi 2021 melaporkan IR suspek campak `0,48/100.000`, namun `2.931 / 272.682.500 × 100.000 = 1,075/100.000` (selisih >2,2 kali lipat!).
   - **Discrepancy DKI Jakarta 2021**: Lampiran 62.a (hlm. PDF 493) mencatat `DKI Jakarta = 489` (`248 L + 241 P`), sedangkan Lampiran 62.c (hlm. PDF 495) mencatat `Jakarta = 488` (selisih 1 kasus dan perbedaan nama provinsi di dokumen yang sama).
6. **Variasi Penamaan Provinsi & Pengkodean Font PDF**: Terdapat variasi penamaan provinsi (`DKI Jakarta` vs `Jakarta`, `DI Yogyakarta` vs `D.I. Yogyakarta`, `Kep. Bangka Belitung` vs `Kepulauan Bangka Belitung`), serta *custom 1-byte CMap encoding* pada PDF 2021 sehingga ekstraksi numerik wajib diverifikasi silang 100% terhadap total baris dan kolom.

---

### 4.2 Temuan Audit pada `00_SOURCE_DATA/population/` (10 Berkas CSV BPS, 2017–2026)

| Tahun | Prov. Valid | Baris Ekstra / Non-Data | Total Prov. (Ribu) | Baris `Indonesia` (Ribu) | Selisih Pembulatan | Sumber Proyeksi / Sensus BPS |
| :---: | :---: | :--- | :---: | :---: | :---: | :--- |
| **2017** | 34 | 0 | 261.890,9 | 261.890,9 | 0,0 | Proyeksi Penduduk 2010–2035 (Juni) |
| **2018** | 34 | 0 | 265.015,3 | 265.015,3 | 0,0 | Proyeksi Penduduk 2010–2035 (Juni) |
| **2019** | 34 | 4 (kosong + HTML) | 268.074,3 | 268.074,6 | -0,3 | Proyeksi Penduduk 2010–2035 (Juni) |
| **2020** | 34 | 6 (kosong + HTML) | 270.204,0 | 270.203,9 | +0,1 | **Sensus Penduduk (SP) 2020 (September)** |
| **2021** | 34 | 7 (kosong + HTML) | 272.682,4 | 272.682,5 | -0,1 | Proyeksi Penduduk Interim 2020–2023 (Juni) |
| **2022** | 34 | 7 (kosong + HTML) | 275.774,0 | 275.773,8 | +0,2 | Proyeksi Penduduk Interim 2020–2023 (Juni) |
| **2023** | 34 (+4 `'...'`) | 7 (4 prov. `'...'` + HTML) | 278.696,1 | 278.696,2 | -0,1 | Proyeksi Penduduk 2020–2050 Hasil SP2020 (Juni) |
| **2024** | **38** | 4 (kosong + HTML) | 281.603,9 | 281.603,8 | +0,1 | Proyeksi Penduduk 2020–2050 Hasil SP2020 (Juni) |
| **2025** | **38** | 6 (kosong + catatan) | 284.438,6 | 284.438,8 | -0,2 | Proyeksi Penduduk 2020–2050 Hasil SP2020 (Juni) |
| **2026** | **38** | 3 (kosong + catatan) | 287.198,4 | 287.198,4 | 0,0 | Proyeksi Penduduk 2020–2050 Hasil SP2020 (Juni) |

**Temuan Kualitas Kunci**:
1. **Nol duplikat & nol nilai hilang pada 34 provinsi di jendela 2017–2021** (namun terdapat 4 baris `'...'` pada tahun 2023 untuk 4 provinsi pemekaran Papua sebelum terdisagregasi menjadi 38 provinsi pada 2024–2026).
2. **Patahan Metodologis SP2010 $\to$ SP2020 pada Tahun 2020**: Peralihan dari Proyeksi SP2010 (2017–2019) ke hasil riil SP2020 (2020) memicu lonjakan/penurunan mendadak pada beberapa provinsi (mis. **Papua melonjak +27,4%** dari 3.379,3 ribu di 2019 menjadi 4.303,7 ribu di 2020; **Riau turun -8,3%** dari 6.971,7 ribu menjadi 6.394,1 ribu; **Aceh turun -1,8%** dari 5.371,5 ribu menjadi 5.274,9 ribu).
3. **Pemekaran 34 $\to$ 38 Provinsi (2024–2026)**: Populasi `Papua` turun **-76,3%** dari 4.482,7 ribu (2023) menjadi 1.060,6 ribu (2024) akibat pemisahan Papua Selatan, Papua Tengah, Papua Pegunungan, dan Papua Barat Daya. Untuk jendela **2017–2021**, seluruh 34 provinsi **100% selaras** dengan 34 provinsi pada *Profil Kesehatan Indonesia*.
4. **Baris Catatan Kaki HTML (2019–2026)**: Pembacaan CSV otomatis wajib membuang baris catatan kaki (`Keterangan`, tag `<sup>`/`<i>`, baris kosong) secara terdokumentasi tanpa memodifikasi berkas asli.

---

### 4.3 Temuan Audit pada `00_SOURCE_DATA/immunization/` (`BB4567B_ALL_LATEST.csv` & `wuenic_idn.pdf`)

#### Tabel 2. Perbandingan Lintas-Sumber Cakupan MCV1 & MCV2 Indonesia (%) Tahun 2014–2025

| Tahun | MCV1 WUENIC (`wuenic_idn.pdf`) | MCV1 Admin (`wuenic_idn.pdf`) | MCV1 Admin Kemenkes (Profil Kes.) | MCV2 WUENIC (`wuenic_idn.pdf`) | MCV2 (`BB4567B_ALL_LATEST.csv`) | MCV2 Admin (`wuenic_idn.pdf`) | MCV2 Admin Kemenkes (Profil Kes.) | Catatan Audit WUENIC |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **2014** | 86 | 92 | — | 28 | 28,0 | 28 | — | **Patahan jadwal MCV2**: 2013=76% (BIAS 6–7 thn) $\to$ 2014=28% (baduta <3 thn) |
| **2015** | 87 | 92 | — | 31 | 31,0 | 31 | — | MCV1 GoC `•••`; MCV2 GoC `•` (denominator multi-kohort) |
| **2016** | 88 | 93 | — | 55 | 55,0 | 56 | — | Riskesdas 2018 diabaikan oleh WHO working group (inkonsistensi internal) |
| **2017** | 90 | 92 | 91,8 | 63 | 63,0 | 63 | Lamp. 5.17 | RCV1 mulai diperkenalkan parsial (15%) |
| **2018** | 89 | 92 | Lamp. 5.12 | 67 | 67,0 | 67 | Lamp. 5.17 | Data resmi 2018 diinterpolasi WHO karena perubahan metode estimasi pemerintah |
| **2019** | 88 | 95 | 95,14 | 71 | 71,0 | 73 | Lamp. 40.a | Admin MCV1 >7 poin di atas WUENIC |
| **2020** | 76 | 86 | Lamp. 39.a | 60 | 60,0 | 65 | 64,7 | Penurunan drastis akibat disrupsi COVID-19 (dosis MCV2 turun 11%) |
| **2021** | 72 | 87 | Lamp. 39.a | 53 | 53,0 | 61 | 58,5 | Pelaporan tak lengkap & target populasi turun 6–7%; MCV1 & MCV2 titik terendah |
| **2022** | 92 | **103** | *(tiada PDF)* | 71 | 71,0 | 98 | *(tiada PDF)* | **Admin MCV1 >100% (103%)** akibat intensifikasi 12–59 bln & SIA MR; **Revisi WUENIC 2025 lebih tinggi dari Chacko 2023 (84%/67%)** |
| **2023** | 82 | 95 | *(tiada PDF)* | 69 | 69,0 | 78 | *(tiada PDF)* | Survei Cakupan 2025 diabaikan WHO working group (inkonsistensi *record vs recall*) |
| **2024** | 85 | 92 | *(tiada PDF)* | 82 | 82,0 | 82 | *(tiada PDF)* | Under-reporting sektor swasta & keterlambatan entri EIR dicatat |
| **2025** | 85 | 85 | *(tiada PDF)* | 78 | *(tidak ada)* | 78 | *(tiada PDF)* | Hanya tersedia di `wuenic_idn.pdf` (revisi 2025 terbit Jul 2026) |

**Temuan Kualitas Kunci**:
1. **Kecocokan Sempurna MCV2 (2014–2024)**: Nilai `BB4567B_ALL_LATEST.csv` untuk Indonesia 100% identik dengan baris `Estimate` MCV2 pada `wuenic_idn.pdf`. Namun `BB4567B_ALL_LATEST.csv` **tidak memiliki data MCV1 sama sekali** dan memiliki nilai `0,0%` pada 2000–2002 (sebelum pelaporan MCV2).
2. **Penjelasan Definitif Patahan MCV2 Tahun 2014 (`76%` $\to$ `28%`)**: Catatan `wuenic_idn.pdf` (hlm. 25) mengonfirmasi bahwa penurunan tersebut disebabkan perubahan definisi pelaporan dari imunisasi sekolah (BIAS usia 6–7 tahun, 92% di 2014) menjadi dosis kedua rutin anak <3 tahun. Deret MCV2 pra-2014 dan pasca-2014 **tidak boleh digabung mentah sebagai satu indikator homogen**!
3. **Bias Denominator Administratif & Perbedaan Revisi WUENIC**: Cakupan administratif Kemenkes secara sistematis lebih tinggi dari WUENIC (bahkan >100% pada beberapa provinsi dan 103% nasional di 2022). Selain itu, `wuenic_idn.pdf` (Revisi 2025) merevisi angka 2022 menjadi 92% (MCV1) / 71% (MCV2), berbeda dari revisi lama yang dikutip Chacko et al. (2023: 84% / 67%) — sumber revisi wajib dicatat eksplisit dalam setiap analisis.

---

### 4.4 Keputusan Audit atas `00_SOURCE_DATA/360_Indonesia/`

Pemindaian menyeluruh atas 36 subdirektori dan 168 berkas CSV membuktikan:
- **0 berkas** memuat indikator `measles`, `campak`, `MCV1`, atau `MCV2`.
- Folder `F8E084C_3.B.1 - Access to affordable medicines and vaccines` hanya memuat cakupan **DTP3** (*Diphtheria-tetanus-pertussis*).
- Tiga folder berkode tanpa judul (`608DE39`, `BEFA58B`, `EF93DDB`) memuat prevalensi hipertensi dewasa, obesitas dewasa, dan obesitas anak/remaja.
- **Status Relevansi Final**: Diubah dari `PENDING DATA AUDIT` menjadi **`EXCLUDED FROM CORE MODELLING (CONTEXTUAL ONLY)`**. Seluruh berkas tetap dibiarkan utuh di `00_SOURCE_DATA/360_Indonesia/`.

---

### 4.5 Matriks Kompatibilitas Penggabungan Antar-Dataset

| Dimensi Penggabungan | Kasus Campak (`Profil Kesehatan 2017–2021`) | Populasi (`BPS 2017–2026`) | Imunisasi Nasional (`wuenic_idn.pdf` & `BB4567B`) | Imunisasi Provinsi (`Profil Kesehatan 2017–2021`) | Status Kompatibilitas |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Irisan Temporal Utama** | **2017–2021** (60 bulan & 5 tahun) | **2017–2021** (bagian dari 2017–2026) | **2017–2021** (bagian dari 2014–2025 / 2000–2024) | **2017–2021** (5 tahun) | **DAPAT DIGABUNG pada jendela 2017–2021** (tidak ada data kasus 2022–2026 lokal) |
| **Resolusi Waktu** | **Bulanan (60 titik)** & Tahunan | Tahunan (mid-year/Sept) | Tahunan | Tahunan | Populasi & imunisasi tahunan dapat disejajarkan ke seri bulanan kasus via interpolasi/langkah tahunan yang terdokumentasi |
| **Resolusi Geografis** | Nasional + **34 Provinsi** | Nasional + **34 Provinsi** (2017–2022); 38 (2024–2026) | **Nasional saja** | Nasional + **34 Provinsi** | **100% cocok pada 34 provinsi (2017–2021)** setelah standardisasi kunci nama provinsi; WUENIC hanya bisa di level nasional |
| **Keselarasan Definisi** | *Suspek campak* (klinis, tercampur rubela/negatif & gangguan COVID-19 2020–2021) | Proyeksi SP2010 (2017–2019) vs SP2020 (2020–2021) | Estimasi WUENIC terkalibrasi (bukan admin mentah) | Cakupan administratif Kemenkes (dapat >100%) | **Dapat digabung dengan syarat keras**: wajib pisahkan analisis rezim pra-COVID (Jan 2017–Mar 2020) vs periode disrupsi COVID (Apr 2020–Des 2021) dan dokumentasikan bias administratif vs WUENIC |

---

## 5. Interpretation

1. **Kabar sangat baik sekaligus tantangan metodologis utama**:
   - Ditemukannya deret waktu **bulanan × 34 provinsi selama 60 bulan (Jan 2017 – Des 2021)** pada Lampiran *Profil Kesehatan Indonesia* jauh lebih kaya dari perkiraan awal 5 titik tahunan! Ini membuka peluang nyata untuk menganalisis pola musiman, klasterisasi spasial antar-provinsi, serta mengkalibrasi model dinamik **SIR / SEIR / $SV_1V_2EIR$** pada deret waktu bulanan (khususnya **39 bulan pra-COVID: Januari 2017 – Maret 2020**, sebelum surveilans lumpuh oleh pandemi!).
2. **Mengapa kita TIDAK boleh melatih model dinamik secara naif di seluruh 60 bulan tanpa penanganan kualitas data**:
   - Terdapat **tiga distorsi surveilans berat** yang terbukti secara empiris di dalam data kita sendiri:
     1. **Artefak Desember 2018 (`n=16`)** akibat tanggal tarik data 10 Januari 2019.
     2. **Kolaps surveilans COVID-19 mulai April 2020** (kasus turun artifisial karena pengalihan petugas, bukan semata penurunan transmisi).
     3. **Misklasifikasi *suspek campak* vs rubela/negatif** (pada 2021, 79,5% sampel KLB justru rubela dan hanya 5,5% campak!).
   - Selain itu, **tidak tersedia data kasus lokal tahun 2022–2025** di `00_SOURCE_DATA/measles_cases/`, sehingga lonjakan campak 2022 (`LIT-007`) tidak tercakup oleh berkas PDF lokal (meskipun data populasi 2022–2026 dan WUENIC 2022–2025 tersedia).
3. **Implikasi terhadap Kandidat Pertanyaan Penelitian (`RQ-1` – `RQ-4` dari Stage 1B)**:
   - **`RQ-1` (Pola Temporal, Spasial, & Kesenjangan MCV1/MCV2)**: **LAYAK PENUH** pada jendela **2017–2021** (60 bulan × 34 provinsi, laju insidensi terstandar BPS 34 provinsi, cakupan MCV1/MCV2 nasional WUENIC 2014–2025 dan administratif provinsi 2017–2021).
   - **`RQ-2` & `RQ-3` (Perbandingan SIR vs SEIR vs 2-Dosis & Estimasi Parameter/Model Observasi)**: **LAYAK DENGAN SYARAT KETAT** — kalibrasi model dinamik sangat tepat difokuskan pada **jendela pra-disrupsi COVID-19 (Jan 2017 – Mar 2020, 39 bulan)** — atau pada provinsi-provinsi dengan konsistensi pelaporan tinggi (mis. DKI Jakarta, Jawa Timur, DI Yogyakarta, Aceh, Sumatera Barat, Riau) — sambil memperlakukan Desember 2018 sebagai titik *censoring/outlier* pelaporan terdokumentasi dan memasukkan parameter fraksi pelaporan/observasi ($\rho$) serta peringatan eksplisit bahwa data adalah *suspek campak* (bukan prevalensi aktif $I(t)$ maupun kasus terkonfirmasi lab murni).
   - **`RQ-4` (Sensitivitas & Skenario MCV1/MCV2)**: **LAYAK PENUH** menggunakan parameter biologis terjangkar literatur (`Stage 1B`), cakupan WUENIC MCV1/MCV2 aktual Indonesia (hingga 2025), serta analisis sensitivitas lokal & global (LHS-PRCC).

---

## 6. Limitations

1. **Rentang Data Kasus Terbatas pada 2017–2021**: Belum terdapat *Profil Kesehatan Indonesia 2022, 2023, atau 2024* di `00_SOURCE_DATA/measles_cases/`, sehingga dinamika resurgensi pasca-pandemi 2022–2024 tidak dapat dikalibrasi secara langsung dari data lokal saat ini (hanya dapat disimulasikan sebagai proyeksi skenario menggunakan WUENIC 2022–2025 atau dibandingkan secara kualitatif terhadap literatur `LIT-007`).
2. **Definisi Kasus Klinis (*Suspek*) & Tidak Tersedianya Kasus Terkonfirmasi Lab Bulanan**: Tabel bulanan per provinsi hanya menyajikan *suspek campak* (bukan terkonfirmasi IgM). Hal ini wajib menjadi batasan eksplisit dalam interpretasi parameter transmisi dan model observasi pada Tahap 4–7.
3. **Ketiadaan Data Kelahiran Bulanan/Provinsial Eksplisit di CSV Populasi**: CSV BPS menyediakan jumlah penduduk dan laju pertumbuhan total per provinsi, bukan angka kelahiran kasar (*crude birth rate*) terpisah; angka kelahiran/kematian demografis untuk model terbuka harus dirujuk dari statistik demografi BPS/UN WPP atau tabel kelahiran pada *Profil Kesehatan* (terdokumentasi).
4. **Hambatan Teknis Lingkungan Python Lokal**: Seperti ditemukan pada verifikasi konfigurasi, alias `python`/`py` pada WindowsApps tidak dapat diakses dari sandbox (sedangkan Node.js v24 dan R 4.5.3 berjalan lancar di sandbox). Sebelum Stage 3 (EDA Python/Jupyter), peneliti perlu menyiapkan atau mengonfirmasi jalur virtual environment Python lokal (`.venv`) agar skrip Python pada `03_EDA/` dan `05_COMPUTATIONAL/` berjalan mulus.

---

## 7. Research Decisions Required

Sebelum menyetujui Stage 2 dan melangkah ke **Stage 3 — Exploratory Data Analysis**, peneliti dimohon memutuskan 4 hal berikut:

1. **Otorisasi Ekstraksi Dataset Terproses ke `02_DATA_AUDIT/processed_data/`**: Apakah peneliti menyetujui pembuatan dataset terproses bersih (terpisah total dari `00_SOURCE_DATA/`) pada awal Stage 3, meliputi:
   - `measles_monthly_province_2017_2021.csv` (60 bulan × 34 provinsi, dengan standardisasi nama 34 provinsi + kolom *quality flag* untuk Desember 2018, nol-pelaporan 2017, dan periode COVID-19 Apr 2020–Des 2021 — **tanpa menghapus atau mengimputasi nilai asli secara diam-diam**);
   - `measles_annual_summary_2017_2021.csv` (kasus, IR hitung ulang BPS, KLB, proporsi lab campak/rubela);
   - `population_province_2017_2026.csv` (bersih dari baris HTML, mempertahankan 34/38 provinsi + penanda `SP2010` vs `SP2020`);
   - `immunization_wuenic_national_2014_2025.csv` (MCV1 & MCV2 dari `wuenic_idn.pdf` + `BB4567B_ALL_LATEST.csv`) serta `immunization_admin_province_2017_2021.csv` (MCV1 bayi & MCV2 baduta provinsi dari Lampiran *Profil Kesehatan*).
2. **Konfirmasi Eksklusi `00_SOURCE_DATA/360_Indonesia/` dari Inti Pemodelan**: Apakah peneliti menyetujui keputusan untuk mengeksklusi `360_Indonesia/` dari pemodelan inti (karena 0 berkas campak/MCV) dan hanya memakainya sebagai referensi kontekstual opsional bila diperlukan?
3. **Konfirmasi Cakupan Waktu Data Kasus**: Apakah studi akan berjalan dengan korpus lokal **2017–2021** (60 bulan, dengan fokus kalibrasi utama pada pra-disrupsi COVID-19 Jan 2017–Mar 2020 + analisis disrupsi Apr 2020–Des 2021), atau apakah peneliti berencana menambahkan PDF *Profil Kesehatan Indonesia 2022–2024* ke `00_SOURCE_DATA/measles_cases/` terlebih dahulu?
4. **Konfirmasi Penanganan Anomali**: Setuju untuk **tidak menghapus maupun mengimputasi diam-diam** artefak Desember 2018 (`n=16`), 10 provinsi nol-lapor 2017, maupun selisih 1 kasus Jakarta 2021 (489 vs 488), melainkan memberi kolom bendera kualitas (*flag*) dan menguji sensitivitas terhadapnya pada Tahap 3–6?

---

## 8. Files Created or Modified

| Status | Jalur Berkas | Keterangan |
| :--- | :--- | :--- |
| **Dibuat** | `02_DATA_AUDIT/dataset_inventory.csv` | Inventaris lengkap 19 kelompok/berkas sumber pada `00_SOURCE_DATA/` beserta temuan kualitas utama. |
| **Dibuat** | `02_DATA_AUDIT/data_dictionary.md` | Kamus data lengkap seluruh variabel, satuan asli, resolusi waktu/geografis, dan definisi operasional. |
| **Dibuat** | `02_DATA_AUDIT/stage_2_report.md` | Laporan Audit Data & Kualitas Data Stage 2 (format 10 bagian baku). |
| **Dimodifikasi** | `01_LITERATURE_REVIEW/stage_1_report.md` | Status persetujuan Stage 1B diperbarui menjadi `APPROVED`. |
| **Dimodifikasi** | `09_RESEARCH_LOG/approval_history.md` | Mencatat keputusan `APPROVE` Stage 1B dan pembukaan Stage 2. |
| **Dimodifikasi** | `09_RESEARCH_LOG/decisions.md` | Mencatat `DEC-005` (kerangka sementara `RQ-1`–`RQ-4`). |
| **Dimodifikasi** | `research_config.yaml` | Memperbarui Stage 1B $\to$ `APPROVED`, Stage 2 $\to$ `PENDING APPROVAL`, status `360_Indonesia` $\to$ `EXCLUDED FROM CORE MODELLING (CONTEXTUAL ONLY)`. Stage 3–8 tetap `LOCKED`. |
| **Dimodifikasi** | `09_RESEARCH_LOG/progress.md` | Memperbarui pelacak tahap (Stage 1B `APPROVED`, Stage 2 `PENDING APPROVAL`, Stage 3–8 `LOCKED`). |
| **Tidak Dimodifikasi** | `00_SOURCE_DATA/*` | Seluruh 188 berkas asli tetap utuh 100% (*read-only*). |

---

## 9. Recommendation for Next Stage

Apabila laporan audit data ini beserta 4 keputusan pada Bagian 7 disetujui (`APPROVE`), tahap berikutnya yang direkomendasikan adalah **STAGE 3 — EXPLORATORY DATA ANALYSIS (`03_EDA/`)** untuk:
1. Mengekstrak dan memverifikasi silang dataset terproses ke `02_DATA_AUDIT/processed_data/` sesuai aturan terdokumentasi (memverifikasi jumlah baris/kolom 100% cocok dengan Lampiran asli).
2. Menganalisis pola temporal bulanan (60 bulan, musiman pra-COVID vs kolaps COVID-19) dan pola spasial 34 provinsi dengan **laju insidensi terstandar populasi** (per 100.000 penduduk menggunakan BPS, sekaligus mengoreksi inkonsistensi IR 2021).
3. Memvisualisasikan kesenjangan cakupan MCV1 vs MCV2 (nasional WUENIC 2014–2025 vs administratif provinsi 2017–2021) dan korelasi deskriptif awal terhadap beban suspek campak tanpa mengeklaim kausalitas.
4. Menyusun seluruh figur reprodusibel di `03_EDA/figures/` serta laporan EDA 10 bagian.

---

## 10. Approval Status

**PENDING APPROVAL**

*(Menunggu perintah eksplisit peneliti: `APPROVE`, `REVISE`, `DISCUSS`, `REANALYZE`, atau `REJECT` beserta keputusan atas 4 poin di Bagian 7. Agen berhenti di sini; **Stage 3 — Exploratory Data Analysis** dan Stage 4–8 tetap berstatus `LOCKED`.)*
