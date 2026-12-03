# Stage Report

**Tahap**: `STAGE 3 — EXPLORATORY DATA ANALYSIS`  
**Proyek**: `MEASLES-MATHEMATICAL-MODELLING` — *Mathematical Modelling of Measles Transmission in Indonesia*  
**Fokus Wilayah**: Nasional Indonesia (`DEC-005`)  
**Tanggal**: 2026-12-02  
**Berkas Laporan**: `03_EDA/stage_3_report.md`  
**Skrip Reproducible & Output**:
- `03_EDA/notebooks/eda_analysis.py`
- `03_EDA/eda_summary.json`
- `03_EDA/national_integrated_annual_2014_2026.csv`
- `03_EDA/figures/fig_01_national_monthly_time_series.png` s.d. `fig_05_temporal_alignment_matrix.png` (5 figur 300 dpi)

---

## 1. Objective

Melaksanakan Analisis Data Eksploratif (EDA) berbasis dataset teraudit Stage 2 (`02_DATA_AUDIT/processed_data/`, keputusan `DEC-005`–`DEC-010`) guna memenuhi mandat `AGENTS.md` Bagian 4 Tahap 3, dengan sasaran spesifik:
1. Menganalisis pola temporal deret waktu **60 bulan kasus suspek campak nasional (`2017-01` s.d. `2021-12`)** meliputi tren antar-tahun, rezim epidemiologi/surveilans, musiman pra-pandemi, struktur autokorelasi, dan sinyal lonjakan akhir 2021.
2. Menghitung laju insidensi terstandar populasi (`per 100.000 penduduk`) secara bulanan dan tahunan menggunakan penyebut BPS teraudit, serta mengevaluasi distribusi kelompok umur, riwayat vaksinasi suspek, dan komposisi konfirmasi laboratorium KLB (Campak vs Rubela).
3. Menganalisis tren cakupan imunisasi nasional **MCV1 dan MCV2 (`WUENIC Estimate` 2014–2025 per `DEC-009`)** terhadap target eliminasi WHO ($\ge 95\%$), pembanding administratif Kemenkes (2017–2021), dan pembanding non-campak **DTP3 (`F8E084C_3.B.1` per `DEC-010`)**, serta mengukur kesenjangan dosis MCV1$\to$MCV2 dan indeks sisa kerentanan kohor kelahiran.
4. Menyajikan konteks geografis antar-provinsi secara deskriptif dan menguji apakah korelasi antar-provinsi dipengaruhi oleh bias sensitivitas surveilans.
5. Memetakan keselarasan waktu serta keterbatasan integrasi data sebagai dasar perancangan model matematis pada **Stage 4**.

---

## 2. Materials and Sources

Seluruh analisis Stage 3 bersumber secara langsung dan *read-only* dari keluaran Stage 2 yang telah disetujui (`DEC-007`) serta satu indikator pembanding disetujui (`DEC-010`):
1. [`02_DATA_AUDIT/processed_data/measles_national_monthly_2017_2021.csv`](../02_DATA_AUDIT/processed_data/measles_national_monthly_2017_2021.csv) (60 observasi bulanan nasional, 0 *missing*).
2. [`02_DATA_AUDIT/processed_data/measles_annual_summary_province_2017_2021.csv`](../02_DATA_AUDIT/processed_data/measles_annual_summary_province_2017_2021.csv) (175 baris; 34 provinsi + Indonesia).
3. [`02_DATA_AUDIT/processed_data/measles_age_vaccination_province_2017_2021.csv`](../02_DATA_AUDIT/processed_data/measles_age_vaccination_province_2017_2021.csv) (175 baris; strata umur & riwayat vaksinasi $\ge 1$ dosis).
4. [`02_DATA_AUDIT/processed_data/measles_outbreak_lab_province_2017_2021.csv`](../02_DATA_AUDIT/processed_data/measles_outbreak_lab_province_2017_2021.csv) (175 baris; KLB & konfirmasi lab Campak/Rubela/Gabungan/Negatif).
5. [`02_DATA_AUDIT/processed_data/kemenkes_immunization_province_2017_2021.csv`](../02_DATA_AUDIT/processed_data/kemenkes_immunization_province_2017_2021.csv) (175 baris; cakupan administratif MCV1, MCV2, BIAS Kelas 1).
6. [`02_DATA_AUDIT/processed_data/wuenic_indonesia_mcv_2014_2025.csv`](../02_DATA_AUDIT/processed_data/wuenic_indonesia_mcv_2014_2025.csv) (36 baris; seri utama `WUENIC Estimate` 2014–2025).
7. [`02_DATA_AUDIT/processed_data/population_provincial_2017_2026.csv`](../02_DATA_AUDIT/processed_data/population_provincial_2017_2026.csv) (366 baris; penyebut penduduk BPS 2017–2026).
8. `00_SOURCE_DATA/360_Indonesia/F8E084C_3.B.1 - Access to affordable medicines and vaccines/360_F8E084C_Dataset_2025-07-15.csv` (*read-only*; indikator DTP3 2000–2024 per `DEC-010`).

---

## 3. Methods

1. **Integrasi Seri Tahunan & Standarisasi Populasi**:
   - Menggabungkan data penduduk nasional BPS (dikonversi ke jiwa), kasus tahunan, cakupan WUENIC MCV1/MCV2, cakupan administratif Kemenkes, DTP3, dan konfirmasi lab KLB menjadi tabel terintegrasi [`03_EDA/national_integrated_annual_2014_2026.csv`](national_integrated_annual_2014_2026.csv).
   - Menghitung laju insidensi terstandar populasi per 100.000 penduduk untuk deret bulanan (penyebut tahunan BPS) dan tahunan ($\text{IR} = \text{Kasus} / \text{Populasi BPS} \times 100.000$).
2. **Analisis Deret Waktu 60 Bulan (`2017-01` – `2021-12`)**:
   - Membandingkan 4 fase/rezim temporal yang teramati secara deskriptif: (i) Pra-Kampanye MR Jawa (`Jan–Sep 2017`), (ii) Pasca-Kampanye Jawa / Pra-Pandemi (`Okt 2017–Mar 2020`), (iii) Disrupsi Surveilans COVID-19 (`Apr 2020–Sep 2021`), dan (iv) Sinyal Lonjakan Akhir 2021 (`Okt–Des 2021`).
   - Menguji perbedaan distribusi bulanan antara periode Pra-COVID (39 bulan) dan Disrupsi COVID-19 (18 bulan) menggunakan uji non-parametrik **Mann-Whitney U** dua arah.
   - Menghitung indeks musiman rasio terhadap rata-rata tahunan pada periode non-disrupsi lengkap (**2017–2019**, 36 bulan) beserta uji **Kruskal-Wallis** antar-bulan kalender dan fungsi autokorelasi (**ACF** lag 1–12 bulan).
   - Mengestimasi laju pertumbuhan eksponensial log-linier deskriptif ($r$ per bulan dan *doubling time*) pada segmen kenaikan `Jul–Des 2021` (sekadar deskripsi kurva terlapor, bukan estimasi $R_0$ model).
3. **Analisis Kesenjangan Imunisasi & Indeks Kerentanan Kohor**:
   - Menghitung selisih dosis (*dropout gap*) $\text{MCV1} - \text{MCV2}$ dan selisih terhadap target WHO $95\%$.
   - Menghitung **indeks deskriptif sisa kerentanan kohor kelahiran (*cohort residual susceptibility*)** menggunakan parameter efikasi terpublikasi Stage 1B ($\varepsilon_1 = 0{,}84$ untuk MCV1 usia 9 bulan dan $\varepsilon_2 = 0{,}941$ untuk 2 dosis MCV2):
     $$\text{Proteksi Efektif Kohor} = \varepsilon_1 (c_1 - \min(c_1, c_2)) + \varepsilon_2 \min(c_1, c_2)$$
     dengan asumsi eksplisit bahwa dosis ke-2 diberikan pada individu yang telah menerima dosis ke-1 dan tanpa memperhitungkan SIA maupun infeksi alami.
   - Menguji korelasi peringkat **Spearman** antara tren WUENIC MCV1 dan DTP3 nasional (2014–2024) serta mengevaluasi korelasi Spearman lintas 34 provinsi antara cakupan MCV1/MCV2 dan IR suspek campak tahunan untuk mendeteksi potensi bias surveilans.

---

## 4. Results

### 4.1 Pola Temporal Nasional 60 Bulan (`fig_01`)

![Deret Waktu Bulanan dan Matriks Musiman Nasional](figures/fig_01_national_monthly_time_series.png)

Selama 2017–2021 tercatat total **38.665 kasus suspek campak** nasional dengan rata-rata **644,42 kasus/bulan** (median **633,0**; IQR **749,5**; rentang **16** pada Desember 2018 hingga **2.505** pada Januari 2017). Analisis per fase menunjukkan empat dinamika berbeda:

| Rezim / Periode Waktu | Jumlah Bulan ($n$) | Total Kasus | Rata-rata $\pm$ SD (/bln) | Median (IQR) (/bln) | Min – Maks | Rata-rata IR Bulanan (`/100rb`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Pra-Kampanye MR Jawa** (`Jan–Sep 2017`) | 9 | 13.614 | 1.512,7 $\pm$ 554,5 | 1.522,0 (868,0) | 899 – 2.505 | 0,5776 |
| **2. Pasca-Kampanye Jawa / Pra-COVID** (`Okt 2017–Mar 2020`) | 30 | 21.180 | 706,0 $\pm$ 297,3 | 711,0 (377,0) | 16 – 1.432 | 0,2648 |
| **3. Disrupsi Surveilans COVID-19** (`Apr 2020–Sep 2021`) | 18 | 2.116 | **117,6 $\pm$ 37,5** | **108,0 (61,8)** | 65 – 189 | **0,0433** |
| **4. Sinyal Lonjakan Q4 2021** (`Okt–Des 2021`) | 3 | 1.755 | 585,0 $\pm$ 124,4 | 610,0 (122,5) | 450 – 695 | 0,2145 |

1. **Penurunan Tajam Pasca-Kampanye MR & Perbedaan Rezim Pandemi**:
   - Setelah puncak Januari 2017 (`2.505` kasus), kasus turun bertahap hingga `277` pada Desember 2017 seiring kampanye MR Pulau Jawa (Ags–Sep 2017), melonjak musiman pada Januari 2018 (`1.432`), lalu jatuh menjadi `16` kasus pada Desember 2018 setelah kampanye MR luar Jawa.
   - Uji **Mann-Whitney U** antara periode pra-COVID (`Jan 2017–Mar 2020`, $n=39$, median `802,0`) dan periode disrupsi COVID-19 (`Apr 2020–Sep 2021`, $n=18$, median `108,0`) menunjukkan penurunan ekstrem yang sangat signifikan secara statistik ($U = 681{,}5$, $p = 1{,}47 \times 10^{-8}$ — turun **86,5%** pada median bulanan).
2. **Musiman & Persistensi Autokorelasi (2017–2019)**:
   - Indeks musiman 2017–2019 berbeda signifikan antar-bulan (**Kruskal-Wallis** $H = 28{,}11$, $p = 0{,}0031$): puncak utama terjadi pada **Januari** (`1,77x` rata-rata tahunan) hingga **April** (`1,26x`), menurun menuju lembah pertengahan tahun di **Juni** (`0,60x`), membentuk gelombang sekunder ringan pada **Agustus–September** (`0,95x–0,99x`), dan mencapai titik terendah pada **Desember** (`0,30x`).
   - Pada 39 bulan pra-pandemi, **ACF lag-1 = `+0,634`** dan **lag-2 = `+0,399`** menunjukkan persistensi antar-bulan yang moderat-kuat, dengan **ACF lag-12 = `+0,313`** yang mengonfirmasi siklus tahunan. (Pada seluruh 60 bulan, ACF lag-1 meningkat semu menjadi `+0,760` akibat pergeseran tingkat rata-rata pada masa pandemi).
3. **Sinyal Pertumbuhan Cepat Akhir 2021**:
   - Dari Juli 2021 (`71` kasus) hingga Desember 2021 (`695` kasus), jumlah kasus suspek terlapor tumbuh hampir 10 kali lipat dengan laju pertumbuhan log-linier $r = 0{,}511\text{ bulan}^{-1}$ ($R^2 = 0{,}9467$; *doubling time* $\approx 1{,}36$ bulan). **Catatan kehati-hatian**: sebagian lonjakan ini juga mencerminkan pemulihan pelaporan serta sirkulasi rubela (lihat 4.2).

---

### 4.2 Profil Kelompok Umur, Status Vaksinasi Suspek, & Konfirmasi Lab KLB (`fig_02`)

![Profil Umur, Vaksinasi Suspek, dan Konfirmasi Laboratorium KLB](figures/fig_02_age_vax_and_klb_lab_profile.png)

1. **Pergeseran Struktur Umur Suspek Campak (2017 $\to$ 2021)**:
   - Sebelum kampanye MR (2017), proporsi terbesar adalah usia **5–9 tahun (`29,2%`)** diikuti `1–4 tahun` (`24,6%`).
   - Pasca-kampanye MR (yang menyasar anak usia 9 bulan hingga $<15$ tahun), pangsa kelompok **5–9 tahun** menyusut terus-menerus (`29,2%` $\to$ `25,3%` $\to$ `23,4%` $\to$ `19,9%` $\to$ **`18,2%`** di 2021) dan kelompok **10–14 tahun** turun (`16,2%` $\to$ **`10,8%`**).
   - Sebaliknya, pangsa **bayi `<1 tahun`** meningkat dari **`9,7%` (2017) menjadi `15,1%` (2021)**, kelompok **`1–4 tahun`** tetap tinggi (`26,7%` di 2021), dan kelompok **`>14 tahun`** meningkat dari **`20,4%` (2017) menjadi `29,3%` (2021)**.
   - Proporsi suspek yang tercatat menerima $\ge 1$ dosis vaksin berfluktuasi tajam (`45,0%` [2017], `19,0%` [2018], `44,9%` [2019], `48,3%` [2020], `22,4%` [2021]), yang mencerminkan variabilitas kelengkapan pencatatan riwayat imunisasi.
2. **Dekomposisi Konfirmasi Lab KLB (`Campak` vs `Rubela`)**:
   - Pada KLB yang memiliki hasil lab selesai (*completed lab*), proporsi positif campak (+ campuran) menurun drastis dari **`66,8%` (2017: `1.173+173` dari 2.014 teruji selesai)** dan **`47,9%` (2018)** menjadi **`40,1%` (2019)**, **`9,8%` (2020: hanya 5 dari 51)**, dan **`13,3%` (2021: `4+6` dari 75)**.
   - Sebaliknya, proporsi **positif rubela** pada KLB melonjak hingga mendominasi pada tahun **2021 (`58/75` = `77,3%` kasus terklasifikasi atau `79,5%` dari 73 sampel serum)**. Ini menjadi bukti empiris penting bagi Stage 4 bahwa data suspek campak mengandung komponen *non-measles* (terutama rubela dan demam-ruam negatif) yang bervariasi menurut waktu.

---

### 4.3 Analisis Cakupan Imunisasi MCV1/MCV2 & Kesenjangan Kekebalan (`fig_03`)

![Tren Cakupan Imunisasi dan Sisa Kerentanan Kohor](figures/fig_03_immunization_coverage_and_gaps.png)

1. **Kesenjangan Konsisten Terhadap Target Eliminasi 95% (`WUENIC Estimate`, `DEC-009`)**:
   - Sepanjang 2014–2025, **tidak satu tahun pun** cakupan `WUENIC Estimate` MCV1 maupun MCV2 mencapai ambang WHO $\ge 95\%$. Puncak tertinggi MCV1 hanya **`92%` (2022, didorong pemulihan/intensifikasi BIAN)** dan **`90%` (2017)**, sementara MCV2 paling tinggi hanya **`82%` (2024)** dan turun kembali ke **`78%` (2025)**.
   - Pandemi COVID-19 menjatuhkan MCV1 dari `88%` (2019) ke **`76%` (2020)** dan **`72%` (2021)**, serta menjatuhkan MCV2 dari `71%` (2019) ke **`60%` (2020)** dan **`53%` (2021)**.
   - Pola penurunan pandemi tersebut terkonfirmasi secara independen oleh indikator pembanding **DTP3 (`F8E084C_3.B.1`, `DEC-010`)** dengan korelasi sangat kuat terhadap WUENIC MCV1 pada 2014–2024 (**Spearman $\rho = 0{,}8318$, $p = 0{,}0015$**), menandakan gangguan sistemik layanan imunisasi rutin nasional.
2. **Bias Administratif Kemenkes & Indeks Sisa Kerentanan Kohor**:
   - Selisih antara MCV1 Administratif Kemenkes dan `WUENIC Estimate` melebar konsisten dari `+1,8` poin % (2017) $\to$ `+3,0` (2018) $\to$ `+7,1` (2019) $\to$ `+10,2` (2020) $\to$ **`+15,0` poin % (2021: `87,0%` vs `72%`)**, mengonfirmasi risiko *overestimation* bila memakai cakupan administratif tanpa koreksi pada tahun 2019–2021.
   - Menggunakan indeks deskriptif proteksi kohor ($\varepsilon_1 = 0{,}84$, $\varepsilon_2 = 0{,}941$), **proporsi sisa kohor kelahiran yang tetap rentan** meningkat dari `18,0%–18,9%` (2017–2019) menjadi **`30,1%` (2020)** dan **`34,2%` (2021)**, lalu masih bertahan pada kisaran **`20,3%–24,2%` (2023–2025)** — jauh di atas ambang kerentanan kritis teoritis (~5–6% untuk $R_0 \approx 16\text{--}18$ di bawah pencampuran homogen).

---

### 4.4 Konteks Geografis Antar-Provinsi & Uji Bias Surveilans (`fig_04`)

![Konteks Spasial IR dan Cakupan MCV1 vs MCV2 Provinsi](figures/fig_04_provincial_context_heatmap_scatter.png)

1. **Konsentrasi & Pergeseran Jawa vs Luar Jawa**:
   - Pada 2017, Pulau Jawa menyumbang **`54,6%` (`8.240/15.104`)** kasus suspek nasional. Tepat setelah kampanye MR Jawa (2017), pangsa Jawa pada 2018 anjlok menjadi **`27,3%` (`2.301/8.429`)** sementara luar Jawa (terutama Aceh `1.619` kasus, IR `30,66/100rb`) mendominasi `72,7%`. Pada 2019–2021, pangsa Jawa kembali ke `59,1%`–`67,7%`.
   - Provinsi dengan rata-rata IR suspek tertinggi selama 2017–2021 adalah **DI Yogyakarta (`21,34/100rb`)**, **Aceh (`13,23`)**, **Kalimantan Utara (`10,03`)**, **Papua (`8,81`)**, dan **DKI Jakarta (`8,06`)**.
2. **Disparitas Imunisasi & Bukti Empiris Bias Sensitivitas Surveilans**:
   - Sebaran cakupan provinsi sangat timpang: pada 2021, Aceh hanya mencapai `43,8%` MCV1 dan `13,3%` MCV2, sedangkan beberapa provinsi mencatat $>100\%$ (mis. Sulawesi Selatan MCV1 `103,2%`, Bali BIAS `102,6%`) akibat bias denominator sasaran.
   - **Uji Kritis Korelasi Lintas-Provinsi**: Korelasi Spearman antara cakupan MCV1/MCV2 provinsi dan IR suspek campak ternyata **tidak signifikan dan justru cenderung lemah positif pada 2019–2021** (mis. 2019 MCV2 vs IR: $\rho = +0{,}229, p = 0{,}193$; 2021 MCV2 vs IR: $\rho = +0{,}164, p = 0{,}354$). Secara epidemiologis, temuan ini **tidak berarti vaksinasi menaikkan kasus**, melainkan mengonfirmasi adanya ***surveillance reporting bias***: provinsi dengan sistem kesehatan lebih kuat (seperti DI Yogyakarta dan DKI Jakarta) memiliki pelaporan surveilans CBMS yang lebih sensitif dibanding provinsi yang melaporkan `0` kasus (10 provinsi pada 2017; 4 pada 2020; 3 pada 2021).

---

### 4.5 Keselarasan Temporal & Kesiapan untuk Pengembangan Model (`fig_05`)

![Kesesuaian Cakupan Waktu dan Kesiapan Dataset Nasional](figures/fig_05_temporal_alignment_matrix.png)

1. **Zona Kalibrasi Model ODE (`2017-01` s.d. `2021-12`, 60 titik bulanan)**: Seluruh elemen inti (kasus bulanan nasional, `WUENIC Estimate` MCV1/MCV2 tahunan, populasi nasional BPS tahunan, informasi waktu kampanye MR 2017–2018, dan konfirmasi lab KLB) tersedia lengkap dan selaras pada jendela 5 tahun ini.
2. **Zona Simulasi Skenario Prospektif (`2022–2025/2026`)**: Data cakupan WUENIC (2022–2025) dan populasi BPS (2022–2026) tersedia, tetapi tanpa data kasus aktual. Oleh karena itu, data pasca-2021 hanya sah digunakan untuk **proyeksi skenario (*forward policy simulation*)** pada Stage 5/6, bukan untuk uji *out-of-sample fit* kasus aktual.

---

## 5. Interpretation

1. **Kelayakan Perbandingan Model Kompartemen Bertingkat (`RQ-2`)**:
   - Dengan **60 titik bulanan** yang memiliki struktur musiman jelas (Kruskal-Wallis $p = 0{,}0031$; ACF lag-12 $= +0{,}313$) serta dinamika penurunan pasca-SIA 2017–2018 dan sinyal kenaikan Q4 2021, data Indonesia cukup kaya untuk menguji perbandingan terstruktur: **(i) SIR dasar**, **(ii) SEIR dasar**, dan **(iii) SEIR dengan vaksinasi dua-dosis ($SV_1V_2EIR$)**, asalkan parameter biologis ($1/\sigma$, $1/\gamma$, $\varepsilon_1$, $\varepsilon_2$) dijangkarkan dari literatur Stage 1B demi menjaga *practical identifiability*.
2. **Kebutuhan Mutlak Model Observasi Adaptif Rezim (`RQ-3`)**:
   - Temuan paling krusial dari EDA ini adalah bahwa penurunan ekstrem kasus pada `Apr 2020–Sep 2021` ($p = 1{,}47 \times 10^{-8}$) beriringan dengan penurunan cakupan imunisasi rutin (MCV1 $88\% \to 72\%$, MCV2 $71\% \to 53\%$) dan pergeseran komposisi lab KLB (hanya `9,8%–13,3%` positif campak pada 2020–2021).
   - Konsekuensinya, pada **Stage 4**, persamaan pengamatan $\mathbb{E}[C_{\text{obs}}(t_k)] = \rho(t) \int_{t_{k-1}}^{t_k} \sigma E(t)\,dt$ **tidak boleh mengasumsikan laju kontak $\beta$ maupun probabilitas pelaporan $\rho$ konstan sepanjang 2017–2021** tanpa menguji perubahan rezim pandemi (pembatasan mobilitas PPKM/PSBB yang menurunkan $\beta$ dan pengalihan surveilans yang menurunkan $\rho$, serta *pulse* kampanye MR 2017–2018).
3. **Justifikasi Ilmiah Fokus Nasional (`DEC-005`)**:
   - Uji Spearman antar-provinsi membuktikan bahwa pemodelan langsung di level agregat provinsi tanpa koreksi *under-reporting* akan terdistorsi berat oleh variasi sensitivitas surveilans (contoh ekstrem: DI Yogyakarta melaporkan IR tinggi sementara beberapa provinsi dengan cakupan rendah melaporkan 0 kasus). Fokus **Nasional Indonesia** merupakan pilihan metodologis paling valid untuk dataset ini.

---

## 6. Limitations

1. **Data Bulanan Tidak Dipisahkan Menurut Hasil Lab atau Umur**: Deret 60 bulan merupakan total suspek campak; proporsi positif campak vs rubela hanya diketahui di tingkat tahunan khusus KLB (`Lampiran 6.26/62.f`), bukan seluruh suspek bulanan.
2. **Ketiadaan Data Kasus 2022–2026 & Data Cakupan SIA Sub-tahunan**: Tanggal dan cakupan pasti per bulan untuk kampanye MR Pulau Jawa (2017) dan luar Jawa (2018) tidak tersedia rinci di dalam file CSV repositori (hanya tercantum periode umum pelaksanaan di narasi/catatan kaki PDF Kemenkes).
3. **Keterbatasan Indeks Kerentanan Kohor Deskriptif**: Perhitungan sisa kerentanan kohor pada Gambar 3B hanyalah indeks statis per kohor kelahiran tahunan dan belum memasukkan kekebalan alami dari infeksi maupun kampanye MR 2017–2018 (yang justru menjadi alasan utama perlunya model dinamis ODE pada Stage 4!).
4. **Ketidakpastian Seri WUENIC**: Sebagian besar estimasi WUENIC tahun 2017–2022 berstatus kepercayaan rendah (`•`) tanpa selang ketidakpastian numerik resmi, sehingga Stage 6 wajib melakukan uji sensitivitas terhadap variasi cakupan vaksinasi.

---

## 7. Research Decisions Required

Sebelum menyetujui Stage 3 dan membuka **Stage 4 — Mathematical Model Development**, peneliti dimohon meninjau dan memutuskan 3 arah desain model yang muncul dari temuan EDA ini:

1. **Penanganan Rezim Pandemi COVID-19 (2020–2021) dalam Perumusan Model Stage 4**:
   - Apakah model Stage 4 dirancang untuk mengakomodasi **perubahan rezim pra-pandemi (`Jan 2017–Mar 2020`) vs periode COVID-19 (`Apr 2020–Des 2021`)** (misalnya melalui parameter pengali laju transmisi/kontak dan/atau fraksi pelaporan $\rho_{\text{covid}}$ selama pandemi, serta musiman $\beta(t)$), dibandingkan model tanpa perubahan rezim?
2. **Representasi Kampanye MR Massal (SIA 2017–2018) dalam Model**:
   - Karena WUENIC hanya mencatat imunisasi rutin dan grafik bulanan memperlihatkan penurunan tajam sesudah kampanye MR Jawa (2017) dan luar Jawa (2018), apakah pada Stage 4 kita menguji mekanisme imunisasi tambahan (*pulse/campaign vaccination rate*) untuk periode 2017–2018 secara eksplisit?
3. **Penanganan Kontaminasi Suspek Non-Campak (Rubela) pada Model Observasi**:
   - Mengingat pada 2017–2021 kasus terlapor berstatus **suspek campak** (dengan proporsi positif campak di KLB bervariasi ~10%–67%), apakah pada Stage 4–6 kita menetapkan fraksi pelaporan gabungan ($\rho_{\text{eff}}$ yang menyerap pelaporan campak dan *background* suspek, atau dikalibrasi dengan analisis sensitivitas berbasis rentang rasio positif lab dari Stage 3)?

---

## 8. Files Created or Modified

| Status | Jalur Berkas | Keterangan |
| :--- | :--- | :--- |
| **Dibuat** | `03_EDA/notebooks/eda_analysis.py` | Skrip analisis EDA *reproducible* lengkap (statistik deskriptif, uji non-parametrik, musiman, ACF, indeks kohor, dan pembuat 5 figur). |
| **Dibuat** | `03_EDA/eda_summary.json` | Ringkasan kuantitatif terverifikasi seluruh hasil statistik EDA. |
| **Dibuat** | `03_EDA/national_integrated_annual_2014_2026.csv` | Tabel gabungan tahunan nasional (populasi BPS, kasus, IR, WUENIC MCV1/MCV2, Kemenkes MCV1/MCV2/BIAS, DTP3, dan lab KLB). |
| **Dibuat** | `03_EDA/figures/fig_01_national_monthly_time_series.png` | Figur 1 (300 dpi): Deret waktu bulanan 60 bulan & matriks musiman Tahun $\times$ Bulan. |
| **Dibuat** | `03_EDA/figures/fig_02_age_vax_and_klb_lab_profile.png` | Figur 2 (300 dpi): Proporsi vaksinasi suspek, distribusi umur, & komposisi konfirmasi lab KLB. |
| **Dibuat** | `03_EDA/figures/fig_03_immunization_coverage_and_gaps.png` | Figur 3 (300 dpi): Cakupan WUENIC MCV1/MCV2 vs Kemenkes & DTP3, serta *dropout gap* & sisa kerentanan kohor. |
| **Dibuat** | `03_EDA/figures/fig_04_provincial_context_heatmap_scatter.png` | Figur 4 (300 dpi): Konteks spasial IR 34 provinsi (2017–2021) & disparitas cakupan MCV1 vs MCV2. |
| **Dibuat** | `03_EDA/figures/fig_05_temporal_alignment_matrix.png` | Figur 5 (300 dpi): Matriks keselarasan waktu, resolusi, dan batas zona kalibrasi vs proyeksi. |
| **Dibuat** | `03_EDA/stage_3_report.md` | Laporan lengkap Stage 3 dalam format baku 10 bagian (`AGENTS.md` Bagian 6). |
| **Dimodifikasi** | `requirements.txt` | Mencatat versi terpasang paket EDA (`scipy==1.18.1`, `matplotlib==3.11.2`, `seaborn==0.13.2`, `statsmodels==0.15.0`). |
| **Dimodifikasi** | `research_config.yaml` | Memperbarui `workflow.current_stage` ke `"STAGE_3_EDA"`, `current_approval_status` ke `"PENDING APPROVAL"`, `next_unlocked_stage` ke `null`, dan `stage_3_eda.status` ke `"PENDING APPROVAL"`. Stage 4–8 tetap `LOCKED`. |
| **Dimodifikasi** | `09_RESEARCH_LOG/progress.md` | Memperbarui pelacak tahap dan log aktivitas Stage 3 (`PENDING APPROVAL`). |
| **Tidak Dimodifikasi** | `00_SOURCE_DATA/*` | Seluruh 188 berkas sumber asli tetap utuh 100% (*read-only*). |

---

## 9. Recommendation for Next Stage

Apabila **Stage 3 — Exploratory Data Analysis** ini disetujui (`APPROVE`), tahap berikutnya yang direkomendasikan adalah **STAGE 4 — MATHEMATICAL MODEL DEVELOPMENT (`04_MATHEMATICAL_MODEL/`)** untuk:
1. Menetapkan **Pertanyaan Penelitian Final (`RQ-1`–`RQ-4`)** yang selaras sepenuhnya dengan data 60 bulan nasional dan imunisasi WUENIC.
2. Memformulasikan secara matematis kandidat model bertingkat (**SIR dasar**, **SEIR dasar**, dan **$SV_1V_2EIR$ dua dosis** dengan musiman/rezim pandemi & opsi pulsa SIA), lengkap dengan definisi variabel keadaan, dimensi parameter, asumsi biologis, kondisi awal, dan persamaan pengamatan insidensi bulanan.
3. Menurunkan **Basic Reproduction Number ($R_0$)** dan **Control Reproduction Number ($R_c$)** secara analitik menggunakan metode *Next Generation Matrix* (NGM) di bawah asumsi yang dinyatakan eksplisit.
4. Menyerahkan rancangan model lengkap di `04_MATHEMATICAL_MODEL/stage_4_report.md` untuk persetujuan peneliti sebelum memasuki implementasi kode numerik di Stage 5.

---

## 10. Approval Status

**APPROVED** *(Disetujui secara eksplisit oleh peneliti pada 2026-12-02)*

### Keputusan Peneliti yang Ditetapkan (`DEC-011` – `DEC-013`)
1. **Paket Desain Parsimoni Adaptif (`DEC-011`)**: **Disetujui** — Pengaruh disrupsi rezim pandemi COVID-19 (`Apr 2020–Sep 2021`) dimodelkan secara ringkas melalui maksimal **1 parameter pengali gabungan** (dibandingkan terhadap baseline tanpa faktor pandemi), dan peneliti mengarahkan agar formulasi Stage 4 dijaga **sesederhana dan seramping mungkin tanpa mengorbankan esensi ilmiah/epidemiologis proyek**.
2. **Representasi Kampanye MR Massal SIA 2017–2018 (`DEC-012`)**: **Disetujui** — Menggunakan representasi kampanye SIA 2017–2018 yang ringkas dan berjangkar (*parsimonious pulse/window*) sebagai pembanding terhadap model rutin murni tanpa menambah parameter bebas yang tidak teridentifikasi.
3. **Model Observasi Suspek & Kontaminasi Rubela (`DEC-013`)**: **Disetujui** — Menggunakan **1 parameter skalar fraksi pelaporan efektif gabungan ($\rho_{\text{eff}}$)** pada persamaan pengamatan insidensi bulanan, sedangkan ketidakpastian proporsi campak vs rubela (`~10%–67%` dari KLB) dievaluasi melalui analisis sensitivitas pada Stage 6.

*(Persetujuan Stage 3 ini **hanya** membuka izin **Stage 4 — Mathematical Model Development**. Stage 5–8 tetap berstatus `LOCKED`.)*
