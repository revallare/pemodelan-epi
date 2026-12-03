# Laporan Progres Penelitian Kelompok
## Pemodelan Matematika Transmisi Penyakit Campak (*Measles*) di Indonesia

**Fokus Wilayah**: Nasional Indonesia  
**Status Progres**: Selesai Tahap 1 s.d. Tahap 5 (Tinjauan Pustaka Sistematis, Audit Kualitas Data, Analisis Data Eksploratif, Pengembangan Model Matematika, dan Implementasi Komputasional Awal) — Siap Memasuki Tahap 6 (Validasi dan Analisis Sensitivitas)  
**Tanggal Penyusunan**: 2 Desember 2026  

---

## 1. Identitas Kelompok & Pembagian Tugas Umum (5 Anggota)

*(Catatan: Kelompok dapat menyesuaikan penempatan nama anggota pada kolom Nama Anggota sesuai pembagian kerja di lapangan.)*

| No. | Nama Anggota | Peran Umum | Ringkasan Tanggung Jawab dan Kontribusi |
| :---: | :--- | :--- | :--- |
| **1** | `[Nama Anggota 1]` | Koordinator Riset & Perumusan Metodologi | Mengoordinasikan alur kerja penelitian dari tahap perencanaan hingga pelaporan; menyusun protokol tinjauan pustaka dan kriteria seleksi studi; merumuskan pertanyaan penelitian; menjaga standar konsistensi metodologi; serta menyusun rancangan evaluasi validasi model. |
| **2** | `[Nama Anggota 2]` | Tinjauan Pustaka Epidemiologi & Analisis Pola Data | Menyaring literatur ilmiah terkait epidemiologi campak di Indonesia; menganalisis pola temporal bulanan, musiman, distribusi kelompok umur, konfirmasi laboratorium Kejadian Luar Biasa (KLB), serta kesenjangan cakupan imunisasi rutin MCV1 dan MCV2 terhadap target eliminasi. |
| **3** | `[Nama Anggota 3]` | Perumusan Model Matematika & Analisis Analitik | Membandingkan kesesuaian struktur model kompartemen (SIR, SEIR, dan model dua-dosis vaksinasi); mengekstrak parameter biologis standar campak; menurunkan sistem persamaan diferensial, angka reproduksi dasar dan kontrol ($R_0$ dan $R_c$), serta indeks sensitivitas analitik. |
| **4** | `[Nama Anggota 4]` | Pengumpulan, Audit Data, & Integrasi Variabel | Mengumpulkan dan mengaudit data resmi surveilans Kementerian Kesehatan RI (2017–2021), data cakupan imunisasi WHO/UNICEF (WUENIC), statistik kependudukan Badan Pusat Statistik (2017–2026), dan indikator pembanding; memeriksa definisi kasus, konsistensi penjumlahan, serta anomali data. |
| **5** | `[Nama Anggota 5]` | Implementasi Komputasional, Kalibrasi, & Pelaporan | Mengimplementasikan solver numerik persamaan diferensial dan estimasi parameter berbasis *maximum likelihood* data cacahan; menjalankan pembandingan model bersarang serta simulasi skenario kebijakan imunisasi; dan mengompilasi laporan progres kelompok. |

---

## 2. Latar Belakang & Tujuan Penelitian

Campak merupakan penyakit menular berdaya tular sangat tinggi ($R_0$ klasik 12–18 pada populasi rentan penuh) yang menuntut cakupan imunisasi dua dosis (MCV1 dan MCV2) minimal $\ge 95\%$ secara merata untuk memutus rantai penularan. Di Indonesia, gangguan pelayanan kesehatan dan imunisasi rutin selama pandemi COVID-19 menurunkan cakupan vaksinasi secara tajam dan memicu peningkatan kerentanan populasi terhadap risiko kejadian luar biasa (KLB).

Penelitian ini bertujuan membangun model matematika kompartemen yang parsimoni dan terkalibrasi secara empiris untuk memahami dinamika transmisi campak di tingkat **nasional Indonesia**, menjawab empat pertanyaan penelitian utama:
1. **RQ-1**: Bagaimana pola temporal kasus suspek campak nasional, karakteristik umur/vaksinasi dan konfirmasi laboratorium KLB, serta kesenjangan cakupan imunisasi MCV1 dan MCV2 terhadap target eliminasi $\ge 95\%$?
2. **RQ-2**: Di antara kerangka model SIR dasar, SEIR dasar, dan SEIR dengan dua dosis imunisasi ($SV_1V_2EIR$), struktur model manakah yang paling parsimoni, konsisten secara biologis, dan teridentifikasi secara praktis pada data surveilans Indonesia?
3. **RQ-3**: Berapakah estimasi laju transmisi serta angka reproduksi dasar dan kontrol ($R_0$ dan $R_c$) Indonesia ketika insidensi model dihubungkan dengan kasus suspek terlapor melalui fraksi pelaporan efektif ($\rho_{\text{eff}}$) dan faktor disrupsi pandemi ($\kappa_{\text{cov}}$)?
4. **RQ-4**: Parameter imunisasi dan epidemiologis manakah yang paling dominan menentukan $R_c$, serta kombinasi peningkatan cakupan rutin MCV1/MCV2 dan kampanye kejar seperti apa yang diperlukan untuk mendorong $R_c < 1$?

---

## 3. Capaian Progres Penelitian (Tahap 1 s.d. Tahap 5)

### 3.1 Tahap 1 — Tinjauan Pustaka Sistematis
Kelompok telah menyusun protokol tinjauan pustaka beradaptasi kerangka **PRISMA-ScR** dan menyaring **236 rekaman pustaka** (224 entri Scopus 2020–2026 menjadi 203 artikel unik setelah deduplikasi, ditambah 12 sumber suplementer terarah). Sebanyak **40 artikel inti *peer-reviewed* terverifikasi akses terbuka** dan **2 dokumen teknis resmi WHO/UNICEF** diekstrak ke dalam matriks kajian:
- **Keselarasan Biologis Model Kompartemen**: Campak memiliki masa inkubasi median **12,5 hari** dengan masa laten **$1/\sigma \approx 8\text{--}10$ hari** dan masa infeksius **$1/\gamma \approx 8$ hari** (4 hari sebelum hingga 4 hari sesudah muncul ruam). Karena panjang masa laten hampir setara dengan masa infeksius, model dengan kompartemen laten (**SEIR**) lebih akurat secara biologis dibanding SIR murni. Selain itu, pemberian MCV1 pada usia 9 bulan di Indonesia memiliki efektivitas lapangan terverifikasi sekitar **84,0%** akibat interferensi antibodi maternal, sedangkan dua dosis penuh (**MCV2**) mencapai **94,1%**, sehingga pemisahan dosis 1 dan dosis 2 menjadi krusial.
- **Kaidah Kalibrasi & Identifiabilitas**: Literatur metodologi menekankan agar model tidak pernah dicocokkan pada kurva kasus kumulatif dan tidak menyamakan kasus terlapor dengan prevalensi aktif $I(t)$. Kalibrasi wajib dilakukan pada insidensi per interval menggunakan distribusi cacahan (*Negative Binomial*), disertai penjangkaran parameter biologis mapan agar model tetap teridentifikasi secara praktis.
- **Lima Kesenjangan Riset Indonesia**: Dominasi studi satu kota/kabupaten dibanding analisis nasional terkalibrasi; minimnya model observasi eksplisit untuk *under-reporting* dan kontaminasi rubela; jarangnya perbandingan formal SIR vs SEIR vs model dua-dosis pada data yang sama; kurangnya uji identifiabilitas parameter; serta perlunya integrasi kesenjangan MCV1–MCV2 pasca-pandemi ke dalam proyeksi risiko resurgensi.

### 3.2 Tahap 2 — Pengumpulan dan Audit Kualitas Data
Kelompok telah menginventarisasi **188 berkas sumber data resmi**, mengekstrak **9 tabel terstruktur (132 variabel)** secara setia tanpa modifikasi sumber asli ataupun imputasi diam-diam, serta melakukan uji konsistensi silang:
- **Sumber Data Utama**: (1) Lima dokumen *Profil Kesehatan Indonesia* Kementerian Kesehatan RI (2017–2021) untuk kasus bulanan, distribusi umur/vaksinasi, KLB & uji laboratorium, dan imunisasi rutin; (2) Laporan *WUENIC 2025 revision* (WHO/UNICEF, 2014–2025) beserta dataset global MCV2 (2000–2024); (3) Sepuluh seri data kependudukan Badan Pusat Statistik (2017–2026); serta (4) 36 indikator kesehatan pendukung nasional (35 indikator bersifat konteks non-campak, sedangkan cakupan DTP3 dipilih sebagai indikator pembanding layanan imunisasi rutin).
- **Penemuan Kunci**: Berbeda dari asumsi awal bahwa laporan tahunan hanya menyajikan angka agregat tahunan, lampiran *Profil Kesehatan Indonesia* menyediakan **60 titik pengamatan bulanan penuh (Januari 2017 – Desember 2021)** tanpa nilai hilang dengan total **38.665 kasus suspek campak** (**15.104** pada 2017; **8.429** pada 2018; **8.819** pada 2019; **3.382** pada 2020; **2.931** pada 2021).
- **Anomali & Batasan Kualitas Data**:
  1. Kasus terlapor berstatus **suspek campak** (gejala demam dan ruam), bukan konfirmasi IgM campak. Pada sampel KLB, proporsi positif campak (+ campuran) menurun dari **66,8% (2017)** menjadi **9,8% (2020)** dan **13,3% (2021)**, sedangkan pada tahun 2021 sebanyak **58 dari 75 kasus KLB terklasifikasi (77,3%, atau 79,5% dari 73 sampel serum) positif rubela**.
  2. Terjadi **bias ke atas pada cakupan administratif** dibanding estimasi WUENIC yang terkalibrasi survei (misalnya MCV1 tahun 2021 tercatat **87,0%** secara administratif vs **72%** pada WUENIC; selisih 15 poin persentase), sehingga seri **WUENIC Estimate** ditetapkan sebagai rujukan utama nasional.
  3. Terdeteksi anomali minor dokumen sumber yang telah ditandai eksplisit: selisih angka *Incidence Rate* (IR) tahun 2021 antara teks narasi (0,48/100.000) dan perhitungan ulang penduduk BPS (**1,075/100.000**), revisi retrospektif kasus 2020 antar-edisi (3.382 vs 3.434), tertukarnya baris Bali (480) dan Kalimantan Selatan (251) di tabel bulanan 2018 (tanpa memengaruhi total nasional), serta patahan proyeksi penduduk BPS pada 2020 (nasional tetap mulus $+0{,}79\%$).
  4. Kampanye imunisasi MR massal tahun 2017 (Pulau Jawa) dan 2018 (luar Jawa) tidak tercakup dalam angka rutin WUENIC.
  5. Data kasus nasional berhenti pada Desember 2021, sehingga periode 2017–2021 menjadi jendela kalibrasi (60 bulan) sedangkan data WUENIC 2022–2025 dan BPS 2022–2026 digunakan untuk simulasi skenario kebijakan prospektif.

### 3.3 Tahap 3 — Analisis Data Eksploratif (EDA)
Analisis statistik deskriptif dan non-parametrik terhadap data teraudit menghasilkan empat temuan utama:
1. **Perubahan Rezim & Disrupsi Pandemi COVID-19**: Sepanjang 2017–2021, rata-rata kasus suspek adalah **644,42 kasus/bulan** (median **633,0**; minimum **16** pada Desember 2018; maksimum **2.505** pada Januari 2017). Selama masa disrupsi COVID-19 (**April 2020 – September 2021**, 18 bulan), median kasus anjlok **86,5%** menjadi **108,0/bulan** dibandingkan periode pra-pandemi (**802,0/bulan**; uji Mann-Whitney $U = 681{,}5$, $p = 1{,}47 \times 10^{-8}$), lalu diikuti lonjakan cepat pada **Oktober–Desember 2021** (`450 -> 610 -> 695` kasus; laju pertumbuhan log-linier Juli–Desember 2021 sebesar `0,511/bulan`, $R^2 = 0{,}9467$).
2. **Pola Musiman & Struktur Umur**: Pada tahun 2017–2019 terdapat variasi musiman yang signifikan secara statistik (uji Kruskal-Wallis $H = 28{,}11$, $p = 0{,}0031$) dengan puncak pada **Januari (`1,77×`)** hingga April dan titik terendah pada **Desember (`0,30×`)**, serta autokorelasi tahunan lag-12 sebesar **+0,313**. Pergeseran umur suspek memperlihatkan penurunan pangsa anak usia 5–9 tahun (`29,2%` di 2017 $\to$ `18,2%` di 2021) pasca-kampanye MR, sementara proporsi bayi `<1 tahun` (`9,7%` $\to$ `15,1%`) dan kelompok `>14 tahun` (`20,4%` $\to$ `29,3%`) meningkat.
3. **Kesenjangan Imunisasi MCV1–MCV2 & Sisa Kerentanan Kohor**: Sepanjang 2014–2025, baik MCV1 (puncak `92%` pada 2022; turun ke `72%` pada 2021; `85%` pada 2025) maupun MCV2 (`28%`–`82%`; turun ke `53%` pada 2021; `78%` pada 2025) belum pernah mencapai ambang WHO **$\ge 95\%$**. Penurunan masa pandemi juga tercermin kuat pada indikator pembanding DTP3 (korelasi Spearman $\rho = 0{,}8318$, $p = 0{,}0015$). Akibatnya, estimasi sisa kerentanan kohor kelahiran melonjak hingga **34,2% pada 2021** dan masih berada di **20,7% pada 2025**.
4. **Bias Sensitivitas Surveilans Antar-Provinsi**: Korelasi Spearman lintas 34 provinsi antara cakupan imunisasi dan laju insidensi suspek campak ternyata tidak signifikan dan cenderung lemah positif ($\rho = +0{,}229$ pada 2019; $+0{,}164$ pada 2021), yang mencerminkan tingginya sensitivitas pelaporan di provinsi berkapasitas surveilans kuat (seperti DI Yogyakarta dan DKI Jakarta) dibanding provinsi dengan pelaporan nol kasus. Temuan ini menguatkan pilihan fokus pemodelan pada skala **nasional Indonesia**.

### 3.4 Tahap 4 — Pengembangan Model Matematika
Berdasarkan prinsip **parsimoni maksimal** agar tetap teridentifikasi pada 60 titik data bulanan, kelompok merumuskan keluarga tiga model kompartemen bersarang pada skala proporsi populasi $x_j(t) = X_j(t)/N(t)$ (satuan waktu: bulan):
1. **Struktur Tiga Model Pembanding**:
   - **Model M1 (`SIR`)**: $S, I, R$ sebagai pembanding minimal tanpa kompartemen laten $E$.
   - **Model M2 (`SEIR`)**: $S, E, I, R$ dengan kompartemen laten $E$ dan imunisasi rutin teragregasi melalui proteksi efektif kohor $p_{\text{eff}}(t) = \varepsilon_1(c_1 - c_2) + \varepsilon_2 c_2$.
   - **Model M3 (`SV₁V₂EIR`, Kandidat Utama Kebijakan)**: memisahkan **$S$** (rentan tanpa vaksin), **$V_1$** (MCV1 saja dengan kerentanan sisa $\theta_1 = 1 - \varepsilon_1$), **$V_2$** (dua dosis lengkap / sasaran kampanye dengan kerentanan sisa $\theta_2 = 1 - \varepsilon_2$), **$E$** (laten), **$I$** (infeksius), dan **$R$** (kebal alami).
   - Masing-masing diuji bertingkat dari mekanisme otonom (`B0`) $\to$ + musiman tahunan (`B1`) $\to$ + 1 laju kampanye MR 2017–2018 (`B2`) $\to$ + **1 pengali rezim pandemi COVID-19 $\kappa_{\text{cov}}$** (`Apr 2020–Sep 2021`, `B3`), baik pada supresi laju transmisi (`R1`: $\beta$) maupun supresi pelaporan surveilans (`R2`: $\rho$).
2. **Penjangkaran Parameter & Model Observasi**: Parameter biologis dan demografis dikunci dari literatur dan data ($1/\sigma = 9{,}0$ hari; $1/\gamma = 8{,}0$ hari; $\varepsilon_1 = 0{,}840$; $\varepsilon_2 = 0{,}941$; laju rekrutmen $b = 0{,}017645\text{ thn}^{-1}$; kondisi awal $e(0), i(0)$ tertaut pada kasus Januari 2017 sebesar `2.505` kasus). Dengan demikian hanya **6–7 parameter bebas ODE/observasi + 1 parameter dispersi** yang diestimasi. Ekspektasi kasus bulanan dimodelkan sebagai $\mu_k = \rho(t_k)\int_{k-1}^k N(t)\,\Phi_{\text{baru}}(t)\,dt$ dalam distribusi cacahan **Negative Binomial**.
3. **Penurunan $R_0$, $R_c$, dan Verifikasi Matematis**: Di bawah asumsi otonom konstan dan pencampuran homogen, metode *Next-Generation Matrix* (NGM) menghasilkan:
   $$R_0 = \frac{\beta_0\,\sigma}{(\sigma + b)(\gamma + b)}, \qquad R_c = R_0 \big[1 - \varepsilon_1(c_1 - c_2) - \varepsilon_2 c_2\big]$$
   Seluruh persamaan telah diverifikasi memenuhi hukum kekekalan massa ($\max|\sum \dot{x}_j| \le 3{,}33 \times 10^{-15}$), invariansi wilayah positif, kecocokan nilai eigen Jacobian DFE (100% sesuai ambang $R_c = 1$), dan analisis sensitivitas lokal yang menunjukkan cakupan MCV1 ($\Upsilon_{c_1}^{R_c} = -3{,}446$ pada profil 2025) sebagai tuas paling sensitif.

### 3.5 Tahap 5 — Implementasi Komputasional & Kalibrasi Model
Seluruh 9 variasi model bersarang telah diimplementasikan dalam Python modular teruji (verifikasi integrator orde tinggi `DOP853` memiliki selisih maksimum $\le 3{,}23 \times 10^{-5}$ kasus terhadap skema optimasi langkah tetap) dan dikalibrasi menggunakan *Maximum Likelihood Estimation* (MLE) *Negative Binomial* pada 60 bulan data 2017–2021:

| Peringkat (AICc) | Spesifikasi Model | Log-Likelihood | AICc | $\Delta$AICc | RMSE (/bln) | MAE (/bln) | $R_0$ Intrinsik | $R_c$ (2019) | $R_c$ (2025) | $\rho_{\text{eff}}$ | $\kappa_{\text{cov}}$ |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | **`M2: SEIR` (Rezim Pelaporan `R2`)** | -404,18 | 827,19 | 0,00 | 279,8 | 186,1 | 7,53 | 1,42 | 1,56 | 1,000* | 0,228 |
| **2** | **`M3: SV₁V₂EIR` (Rezim Pelaporan `R2`)** | -404,31 | 827,45 | +0,26 | 282,1 | **184,7** | 7,47 | 1,41 | 1,55 | **0,311** | 0,235 |
| **3** | `M1: SIR` (Rezim Pelaporan `R2`) | -406,46 | 831,74 | +4,55 | 306,4 | 199,8 | 5,91 | 1,12 | 1,22 | 0,382 | 0,263 |
| 4–6 | `M1/M3/M2` (Rezim Transmisi `R1`) | -414,43 s.d. -416,41 | 847,68–851,65 | +20,49–24,46 | 258,5–269,9 | 190,0–196,1 | 17,75–31,86 | 3,36–6,02 | 3,68–6,60 | 0,010–0,174 | 0,822–0,901 |
| 7–9 | `M3` Tanpa Pandemi (`B0/B1/B2`) | -424,70 s.d. -429,23 | 863,17–867,18 | +35,98–39,99 | 344,4–357,7 | 233,3–289,7 | 6,49–7,06 | 1,23–1,34 | 1,35–1,46 | 0,024–1,000* | 1,000 |

*\*Menyentuh batas atas artifisial karena data agregat tidak mengunci skala pelaporan tunggal secara penuh.*

**Temuan Kunci Implementasi Komputasional**:
1. **Penurunan Pelaporan Surveilans Pandemi Lebih Kuat Menjelaskan Data (`R2` vs `R1`)**: Menempatkan faktor disrupsi COVID-19 pada fraksi pelaporan (`R2`) mengungguli penurunan transmisi murni (`R1`) sebesar **20,5–24,5 poin AICc** dan mengungguli model tanpa faktor pandemi sebesar **36,0–40,0 poin AICc**. Model mengestimasi penurunan pelaporan surveilans sebesar **76,5%–77,2%** ($\kappa_{\text{cov}} \approx 0{,}23$) selama April 2020–September 2021 sebelum pulih kembali pada kuartal IV 2021.
2. **Keunggulan Model Berfase Laten & Pemilihan Model Kerja**: Baik `SEIR` maupun $SV_1V_2EIR$ mengungguli `SIR` sebesar **4,29–4,55 poin AICc** dan mencegah bias penurunan $R_0$. Karena `SEIR` dan $SV_1V_2EIR$ setara secara statistik ($\Delta\text{AICc} = 0{,}26$), sedangkan `SEIR` menyentuh batas tidak realistis $\rho_{\text{eff}} = 1{,}00$, model **$SV_1V_2EIR$ (`M3_B3_R2`)** ($\rho_{\text{eff}} = 0{,}311$; $\chi^2_{\text{Pearson}}/\text{df} = 0{,}632$; $R_0 = 7{,}47$) ditetapkan sebagai model kerja kebijakan utama bersama `SEIR` sebagai pembanding struktural. Seluruh 60 observasi berada di dalam selang prediktif 95% *Negative Binomial*.
3. **Simulasi Skenario Prospektif 2022–2026** *(bukan uji prediksi observasi karena data kasus berhenti di 2021)*: Pada status quo cakupan 2025 (`85% / 78%`), $R_c$ ekuilibrium tetap di atas ambang (**1,548**). Menaikkan cakupan rutin bayi/baduta menjadi **95% / 95% mulai 2026 saja** memang menurunkan $R_c$ jangka panjang ke **0,792 < 1**, tetapi $R_t$ pada Desember 2026 masih bertahan di **1,067** karena menumpuknya utang kekebalan pada anak yang lebih tua. Sebaliknya, **kombinasi rutin 95%/95% dan kampanye kejar (SIA) pada awal 2026** memangkas proyeksi kasus tahun 2026 sebesar **86,5%** (`535.799 -> 72.495` kasus terlapor) dan langsung menekan $R_t$ ke **0,568 < 1**.

---

## 4. Keterbatasan Penelitian yang Diidentifikasi

1. **Keterbatasan Rentang Data Kasus**: Data kasus bulanan nasional yang telah diaudit baru mencakup Januari 2017 – Desember 2021, sehingga simulasi 2022–2026 bersifat skenario kebijakan kontrafaktual dan belum dapat divalidasi langsung terhadap insidensi aktual pasca-2021.
2. **Data Bulanan Belum Terpilah Lab Campak vs Rubela**: Uji konfirmasi laboratorium hanya dilaporkan pada KLB tahunan, sehingga parameter $\rho_{\text{eff}}$ saat ini masih menyerap kombinasi *under-reporting* dan kasus suspek non-campak.
3. **Ketidakpastian Skala Absolut $\rho_{\text{eff}}$**: Kesetaraan skor AICc antara $\rho_{\text{eff}} = 0{,}311$ dan $1{,}00$ mengonfirmasi adanya *ridge* identifiabilitas pada skala pelaporan, kendati estimasi $R_0$ (`7,47–7,53`) dan $\kappa_{\text{cov}}$ (`0,228–0,235`) tetap konsisten.

---

## 5. Rencana Tahap Penelitian Selanjutnya (Tahap 6 s.d. Tahap 8)

Tahap 1 s.d. Tahap 5 telah selesai dan disahkan. Rencana kerja kelompok berikutnya meliputi:
1. **Tahap 6 — Validasi Model & Analisis Sensitivitas** *(Tahap Berikutnya)*:
   - Melakukan validasi *regime-aware* (menguji stabilitas parameter pada periode pra-pandemi 2017–Maret 2020).
   - Menjalankan *profile likelihood* dan *parametric bootstrap* *Negative Binomial* untuk mengkuantifikasi interval kepercayaan 95% dan identifiabilitas ($\beta_0, \rho_{\text{eff}}, \kappa_{\text{cov}}$).
   - Menguji sensitivitas terhadap variasi rentang biologis literatur ($1/\sigma \in [8,10]$ hari, $1/\gamma \in [7,14]$ hari, $\varepsilon_1, \varepsilon_2$), rentang proporsi positif campak vs rubela pada KLB (`10%–67%`), pembandingan cakupan administratif Kemenkes vs WUENIC, serta analisis sensitivitas global (*Latin Hypercube Sampling – Partial Rank Correlation Coefficient* [LHS-PRCC]).
2. **Tahap 7 — Pembahasan (*Discussion*)**: Menafsirkan temuan $R_0$, $R_c$, efek gangguan surveilans COVID-19, dan implikasi kebijakan imunisasi di Indonesia dibandingkan studi internasional serta merumuskan keterbatasan secara kritis.
3. **Tahap 8 — Penyusunan Naskah Akhir (*Manuscript Development*)**: Finalisasi laporan lengkap atau draf artikel ilmiah sesuai struktur akademik baku dengan referensi, persamaan, tabel, dan grafik terverifikasi.
