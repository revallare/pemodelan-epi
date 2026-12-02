# Stage Report

**Tahap**: `STAGE 1A — LITERATURE REVIEW PROTOCOL` (Sub-tahap dari `STAGE 1 — LITERATURE REVIEW`)  
**Proyek**: `MEASLES-MATHEMATICAL-MODELLING` — *Mathematical Modelling of Measles Transmission in Indonesia*  
**Tanggal**: 2026-12-02  
**Berkas Laporan**: `01_LITERATURE_REVIEW/review_protocol.md`

---

## 1. Objective

Menyusun protokol tinjauan pustaka yang sistematis, transparan, dan dapat direproduksi sebagai landasan pelaksanaan **Stage 1B — Full Literature Review**. Secara spesifik, Stage 1A bertujuan untuk:
1. Melakukan inventarisasi *read-only* atas seluruh berkas literatur yang telah tersedia di `00_SOURCE_DATA/literature/`.
2. Mengidentifikasi tema penelitian inti dan kebutuhan pencarian literatur tambahan yang diperlukan untuk pemodelan matematis transmisi campak di Indonesia.
3. Merumuskan protokol pencarian, penyaringan (*screening*), deduplikasi, dan perolehan teks penuh (*full-text retrieval*).
4. Menetapkan kriteria inklusi dan eksklusi yang objektif dan terukur.
5. Mengusulkan struktur matriks literatur (*literature matrix*) untuk ekstraksi model, persamaan, parameter, metode estimasi, dan kesenjangan riset pada Stage 1B.

> **Batas Ruang Lingkup Stage 1A**: Tahap ini **hanya** merancang dan mengajukan protokol. Tinjauan penuh, ekstraksi parameter, sintesis naratif, dan analisis dataset epidemiologi **belum dilakukan** dan hanya akan dijalankan pada Stage 1B setelah peneliti memberikan persetujuan eksplisit (`APPROVE`).

---

## 2. Materials and Sources

Seluruh bahan yang diperiksa pada Stage 1A terbatas pada metadata bibliografis lokal (diakses secara *read-only* tanpa modifikasi apa pun) serta dokumen tata kelola proyek:

1. **Dokumen Tata Kelola Proyek**:
   - `AGENTS.md` (prinsip integritas ilmiah, cakupan Tahap 1, format laporan 10 bagian, dan protokol *approval gate*).
   - `research_config.yaml` (konfigurasi sub-tahap Stage 1A/1B dan direktori proyek).
   - `.agents/workflows/start-research.md` dan `.agents/workflows/run-stage.md`.
2. **Berkas Literatur Sumber (`00_SOURCE_DATA/literature/`, *read-only*)**:
   - `estimasi parameter.bibtex` (58.339 byte; ekspor Scopus via *Publish or Perish*, tanggal kueri `2026-12-02 12:39:31`).
   - `penelitian campak Indonesia.bibtex` (20.651 byte; ekspor Scopus via *Publish or Perish*, tanggal kueri `2026-12-02 12:40:20`).
   - `penelitian SIRSEIR campak.bibtex` (48.316 byte; ekspor Scopus via *Publish or Perish*, tanggal kueri `2026-12-02 12:37:50`).

Tidak ada dataset pada `00_SOURCE_DATA/measles_cases/`, `00_SOURCE_DATA/population/`, `00_SOURCE_DATA/immunization/`, maupun `00_SOURCE_DATA/360_Indonesia/` yang dibuka atau dianalisis pada tahap ini.

---

## 3. Methods

1. **Inventarisasi Bibliografis *Read-Only***:
   - Memeriksa struktur dan kelengkapan metadata ketiga berkas `.bibtex` menggunakan skrip inspeksi hanya-baca (jumlah entri, rentang tahun, tipe dokumen, keberadaan DOI, nama jurnal, keberadaan abstrak, dan sinyal kata kunci pada judul).
   - Menghitung potensi duplikasi lintas/dalam berkas menggunakan kunci primer DOI (huruf kecil) dan kunci sekunder judul ternormalisasi (alfanumerik huruf kecil).
2. **Pemetaan Tema & Kebutuhan Pencarian**:
   - Mengelompokkan kebutuhan bukti pustaka berdasarkan tujuan penelitian pada `AGENTS.md` Bagian 2 (pola transmisi campak Indonesia, cakupan imunisasi MCV1/MCV2, model SIR/SEIR dan variannya, parameter biologis dan $R_0$, metode estimasi parameter, serta validasi & analisis sensitivitas).
   - Membandingkan kebutuhan tersebut dengan profil korpus lokal untuk mengidentifikasi celah cakupan (*coverage gaps*) yang perlu ditutup pada Stage 1B.
3. **Perancangan Protokol Penyaringan & Matriks Literatur**:
   - Mengadaptasi alur pelaporan seleksi literatur bergaya PRISMA-ScR (*Preferred Reporting Items for Systematic Reviews and Meta-Analyses extension for Scoping Reviews*) agar setiap keputusan inklusi/eksklusi dapat ditelusuri.
   - Merancang skema matriks literatur yang memisahkan secara tegas antara bukti terpublikasi, asumsi model, nilai parameter yang diasumsikan (*literature-fixed*), dan parameter yang diestimasi dari data (*data-fitted*).

---

## 4. Results

### 4.1 Inventarisasi Berkas Literatur Lokal (`00_SOURCE_DATA/literature/`)

#### Tabel 1. Ringkasan Inventaris per Berkas `.bibtex`

| Berkas | Jumlah Entri | Rentang Tahun | Tipe Dokumen | Kelengkapan DOI | Kelengkapan Jurnal | Kelengkapan Abstrak | Sinyal Judul: Campak/Measles | Sinyal Judul: Indonesia | Sinyal Judul: SIR/SEIR/Model Matematis | Sinyal Judul: Fraksional | Sinyal Judul: COVID-19 (*Noise*) |
| :--- | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `estimasi parameter.bibtex` | 100 | 2020–2026 | Article (87), Review (7), Conf. Paper (2), Editorial (2), Letter (1), Note (1) | 99/100 | 100/100 | **0/100** | 70 | 2 | 29 | 13 | 13 |
| `penelitian campak Indonesia.bibtex` | 37 | 2020–2026 | Article (32), Review (2), Conf. Review (1), Editorial (1), Short Survey (1) | 32/37 | 37/37 | **0/37** | 21 | 21 | 2 | 2 | 2 |
| `penelitian SIRSEIR campak.bibtex` | 87 | 2020–2026 | Article (76), Conf. Paper (7), Review (3), Book Chapter (1) | 84/87 | 87/87 | **0/87** | 52 | 2 | 38 | 10 | 2 |
| **Total Mentah** | **224** | **2020–2026** | — | **215/224** | **224/224** | **0/224** | — | — | — | — | — |

#### Ringkasan Gabungan Pasca-Deduplikasi Awal (Metadata Judul/DOI)
- **Total entri mentah**: 224 entri dari 3 berkas ekspor Scopus.
- **Duplikat terdeteksi** (berdasarkan DOI atau judul ternormalisasi): **21 entri**.
- **Entri unik awal**: **203 entri**.
- **Distribusi tahun (203 entri unik)**: 2020 (44), 2021 (30), 2022 (17), 2023 (21), 2024 (27), 2025 (27), 2026 (37).
- **Sinyal cakupan awal pada judul (203 entri unik)**:
  - Memuat kata kunci campak (`measles`/`campak`/`rubeola`/`mcv`): **129 entri**.
  - Memuat kata kunci Indonesia/wilayah Indonesia: **24 entri**.
  - Memuat **keduanya** (campak + Indonesia): **15 entri**.
- **Catatan metadata**: Tidak satu pun entri memiliki bidang `abstract` di dalam berkas `.bibtex` dan tidak ada berkas PDF teks penuh lokal di `00_SOURCE_DATA/literature/`.

---

### 4.2 Identifikasi Tema Penelitian dan Kebutuhan Pencarian Literatur

Agar tinjauan pustaka Stage 1B mampu menopang perumusan pertanyaan penelitian dan struktur model pada Tahap 4, literatur dikelompokkan ke dalam **lima tema inti**:

| Kode Tema | Tema Penelitian | Fokus Bukti yang Dicari | Status Awal pada Korpus Lokal |
| :---: | :--- | :--- | :--- |
| **T1** | **Epidemiologi Campak & Imunisasi (MCV1/MCV2) di Indonesia** | Tren insidensi, KLB, faktor risiko, kesenjangan cakupan MCV1/MCV2, gangguan imunisasi pasca-COVID-19, dan kualitas surveilans Indonesia. | Cukup terwakili pada 2020–2026 (15 entri judul campak+Indonesia), namun perlu verifikasi teks penuh dan laporan surveilans resmi WHO/CDC/Kemenkes. |
| **T2** | **Struktur Model Kompartemen Campak (SIR, SEIR, SVEIR/SEIRV, Varian Vaksinasi)** | Perbandingan kesesuaian SIR vs SEIR (peran kompartemen laten $E$), representasi vaksinasi 1 dosis vs 2 dosis (MCV1/MCV2), efikasi vaksin (*leaky* vs *all-or-nothing*), dan asumsi demografi (kelahiran/kematian alami). | Banyak kandidat pada korpus lokal (terutama `penelitian SIRSEIR campak.bibtex`), tetapi bercampur dengan model turunan fraksional murni tanpa kalibrasi data nyata. |
| **T3** | **Parameter Biologis & Epidemiologis Campak serta $R_0$ / $R_{\text{eff}}$** | Rentang nilai empiris masa laten ($1/\sigma$), masa infeksius ($1/\gamma$), efikasi vaksin MCV1 dan MCV2, laju transmisi ($\beta$), dan formulasi/rentang $R_0$ serta ambang kekebalan kelompok (*herd immunity threshold*). | **Celah kritis**: Literatur klasik/fondasi pra-2020 (mis. estimasi $R_0$ klasik campak dan durasi fase laten/infeksius standar epidemiologi) belum tercakup karena korpus lokal dibatasi 2020–2026. |
| **T4** | **Metode Estimasi Parameter, Model Observasi, & Identifiabilitas** | Metode *fitting* (nonlinear least squares, maximum likelihood dengan Poisson/Negative Binomial, MCMC/Bayesian, Kalman/particle filter), pemodelan *under-reporting* / hubungan antara insidensi terlapor dan prevalensi infeksius aktif ($I(t)$), serta masalah *identifiability*. | Tercakup sebagian pada `estimasi parameter.bibtex`, namun terkontaminasi artikel non-campak (13 judul COVID-19) dan kemungkinan terpotong (*capped*) pada 100 entri teratas Scopus. |
| **T5** | **Validasi Model, Analisis Sensitivitas, & Ketidakpastian** | Metrik evaluasi (*RMSE*, *MAE*, *AIC/BIC*, *log-likelihood*, *out-of-sample/rolling forecast*), analisis sensitivitas lokal (*normalized forward sensitivity index* untuk $R_0$) dan global (*PRCC/LHS*, *Sobol*), serta interval kepercayaan/kredibel (*bootstrap*, *profile likelihood*, posterior). | Perlu diekstrak secara sistematis dari studi yang benar-benar melakukan kalibrasi dan validasi terhadap data surveilans nyata. |

---

### 4.3 Usulan Protokol Pencarian dan Seleksi Literatur (Stage 1B)

#### A. Sumber Pencarian
1. **Korpus Primer Lokal (Wajib Disaring Seluruhnya)**:
   - Gabungan 203 entri unik dari 3 berkas `.bibtex` Scopus di `00_SOURCE_DATA/literature/`.
2. **Pencarian Suplementer Terarah (*Targeted Supplementary Search*)** — *diperlukan untuk menutup bias sumber tunggal, batas 100 entri, dan celah pra-2020*:
   - **Basis data ilmiah**: PubMed/MEDLINE, Google Scholar, dan portal jurnal Indonesia terakreditasi (Garuda/Sinta) khusus untuk studi pemodelan campak Indonesia berbahasa Indonesia/Inggris yang tidak terindeks Scopus.
   - **Literatur Fondasi (*Foundational Anchors*, pra-2020)**: Pencarian terarah dan *backward snowballing* (maksimal 10–15 rujukan klasik *peer-reviewed* berdaya sitasi tinggi) untuk parameter biologis campak (masa inkubasi/laten, masa infeksius, efikasi MCV1/MCV2, teori $R_0$ dan model SIR/SEIR campak).
   - **Dokumen Teknis / Surveilans Resmi (Konteks Epidemiologi, Dipisahkan dari Literatur Model *Peer-Reviewed*)**: Publikasi resmi WHO (mis. *Measles Position Paper*, WUENIC methodology notes), CDC *MMWR*, dan Kementerian Kesehatan RI sebagai konteks definisi kasus dan program imunisasi.

#### B. Usulan String Kueri Suplementer
- **Kueri S1 (Model SIR/SEIR Campak & Vaksinasi Indonesia)**:
  `("measles" OR "campak") AND ("Indonesia") AND ("SIR" OR "SEIR" OR "SVEIR" OR "mathematical model" OR "compartmental model" OR "pemodelan matematika" OR "reproduction number")`
- **Kueri S2 (Estimasi Parameter & Model Observasi Campak)**:
  `("measles") AND ("SEIR" OR "SIR" OR "compartmental model") AND ("parameter estimation" OR "calibration" OR "maximum likelihood" OR "Bayesian" OR "identifiability" OR "underreporting") AND ("vaccination" OR "MCV1" OR "MCV2")`
- **Kueri S3 (Parameter Biologis & $R_0$ Fondasi Campak — Pra-2020)**:
  `("measles") AND ("basic reproduction number" OR "R0" OR "latent period" OR "infectious period" OR "vaccine efficacy") AND ("systematic review" OR "meta-analysis" OR "epidemiological model")`

#### C. Alur Seleksi 4 Tahap (Adaptasi PRISMA-ScR)
1. **Tahap 1 — Deduplikasi**: Menggabungkan 224 entri lokal (+ hasil pencarian suplementer bila disetujui), menghapus duplikat berdasarkan DOI dan judul ternormalisasi, serta mendokumentasikan jumlah persis pada setiap langkah.
2. **Tahap 2 — Penyaringan Judul & Tipe Dokumen (*Title & Metadata Screening*)**: Menyingkirkan entri yang jelas di luar topik (penyakit non-campak seperti COVID-19/pneumonia/bencana tanpa campak) dan tipe non-riset (*Editorial*, *Letter*, *Note*, *Short Survey*, *Conference Review*).
3. **Tahap 3 — Penyaringan Abstrak & Perolehan Teks Penuh (*Abstract & Full-Text Retrieval*)**:
   - Karena berkas `.bibtex` tidak berisi abstrak, seluruh kandidat yang lolos Tahap 2 akan diambil abstrak/metadata lengkapnya melalui DOI (CrossRef/PubMed/OpenAlex/halaman jurnal resmi) atau teks penuh *Open Access* (PMC/jurnal OA) serta berkas PDF yang disediakan peneliti.
   - **Aturan Integritas Ketat**: Artikel yang teks penuhnya tidak dapat diakses (*paywalled* tanpa PDF lokal) **tidak boleh** ditebak persamaan atau parameternya; artikel tersebut hanya boleh dicatat pada daftar *"Excluded — Full Text Unavailable"* atau (jika abstrak terverifikasi tersedia) ditandai eksplisit sebagai *"Abstract-Only — Contextual Reference"* dan dipisahkan dari matriks ekstraksi parameter utama.
4. **Tahap 4 — Penilaian Kelayakan Teks Penuh & Ekstraksi ke Matriks Literatur**:
   - Menilai teks penuh berdasarkan kriteria inklusi/eksklusi dan mengklasifikasikan artikel terpilih ke dalam tiga tingkat prioritas (*Tier 1*: pemodelan campak dengan kalibrasi data/Indonesia; *Tier 2*: pemodelan campak SIR/SEIR/vaksinasi internasional & metodologi estimasi/validasi; *Tier 3*: epidemiologi campak Indonesia & parameter biologis fondasi).

---

### 4.4 Usulan Kriteria Inklusi dan Eksklusi

| Dimensi | Kriteria Inklusi (Harus Memenuhi) | Kriteria Eksklusi (Dikeluarkan) |
| :--- | :--- | :--- |
| **Penyakit / Fokus** | Berfokus pada campak (*measles* / *rubeola* / MCV1–MCV2), atau studi perbandingan multi-penyakit yang menyajikan analisis/parameter campak secara eksplisit dan terpisah. | Penyakit lain (COVID-19, pneumonia, TB, malaria, dengue, rubella tunggal) tanpa analisis campak yang substantif. |
| **Jenis Publikasi** | Artikel jurnal *peer-reviewed*, *systematic review/meta-analysis* yang relevan, *conference paper peer-reviewed* berteks penuh yang menyajikan formulasi matematis/estimasi parameter, serta laporan resmi WHO/CDC/Kemenkes (khusus untuk blok konteks epidemiologi/imunisasi). | *Editorial*, *Letter to the Editor*, *Note*, *Erratum*, *Conference Review* (indeks prosiding), abstrak konferensi tanpa teks penuh, dan preprint yang belum *peer-reviewed* (kecuali dicatat terpisah bila mendesak dan disetujui peneliti). |
| **Keluarga Model (Khusus Tema T2, T4, T5)** | Model kompartemen deterministik atau stokastik (SIR, SEIR, SVEIR/SEIRV, model berstruktur usia/spasial) yang mendefinisikan variabel, parameter, dan asumsi epidemiologis secara eksplisit. | Model murni teoritis tanpa relevansi epidemiologis campak. **Aturan khusus model turunan fraksional (*Caputo/Atangana-Baleanu*)**: *Diinklusikan hanya jika* dikalibrasi terhadap data campak nyata dan dibandingkan dengan ODE orde-integer; *dieksklusikan dari inti matriks* jika hanya berisi simulasi numerik hipotetis tanpa data epidemiologi atau tanpa interpretasi parameter biologis yang jelas. |
| **Rentang Waktu** | **Korpus utama**: 2020–2026 (selaras dengan berkas Scopus lokal). **Jangkar fondasi (*foundational anchors*)**: pra-2020 secara selektif khusus untuk parameter biologis standar campak, teori $R_0$, dan studi kunci Indonesia sebelum 2020. | Artikel duplikat atau artikel lama yang metodologi/datanya telah sepenuhnya tergantikan tanpa kontribusi fondasi. |
| **Bahasa** | Bahasa Inggris atau Bahasa Indonesia. | Bahasa lain tanpa terjemahan teks penuh resmi dalam bahasa Inggris/Indonesia. |
| **Ketersediaan Teks** | Teks penuh terverifikasi dapat diakses (untuk ekstraksi persamaan, parameter, dan metode estimasi ke matriks utama). | Teks penuh tidak tersedia (*paywalled* tanpa PDF lokal) — dicatat transparan dalam log seleksi dan tidak dipaksakan masuk ekstraksi parameter. |

---

### 4.5 Usulan Struktur Matriks Literatur (*Literature Matrix*) untuk Stage 1B

Pada Stage 1B, matriks literatur akan disimpan sebagai berkas terstruktur (`01_LITERATURE_REVIEW/literature_matrix.csv` dan ringkasan tabel di `01_LITERATURE_REVIEW/stage_1_report.md`) dengan **18 kolom baku** berikut:

| No. | Nama Kolom | Deskripsi & Tujuan Analitis |
| :---: | :--- | :--- |
| 1 | `study_id` | Kode unik studi (mis. `LIT-001`) untuk keterlacakan sitasi. |
| 2 | `citation_key_and_doi` | Penulis, tahun, jurnal, dan DOI terverifikasi (atau URL resmi bila tanpa DOI). |
| 3 | `theme_tags` | Tag tema (`T1`–`T5`) dan tingkat relevansi (`Tier 1`, `Tier 2`, `Tier 3`). |
| 4 | `geographic_and_time_scope` | Negara/provinsi (khususnya Indonesia vs global/negara pembanding) dan rentang waktu data. |
| 5 | `study_category` | `Empirical Epidemiology`, `Compartmental Model (Data-Calibrated)`, `Theoretical Model`, atau `Methodological/Review`. |
| 6 | `model_framework` | Jenis model (SIR, SEIR, SVEIR, SEIRV-2 dose, age-structured, spatial, stochastic, fractional). |
| 7 | `compartments_and_demographics` | Daftar kompartemen, apakah populasi tertutup (*closed*) atau terbuka (kelahiran/kematian alami), serta resolusi waktu (harian/mingguan/tahunan). |
| 8 | `vaccination_representation` | Cara memodelkan vaksinasi (tidak ada, 1 dosis/MCV1, 2 dosis/MCV1+MCV2, SIA/kampanye, *all-or-nothing* vs *leaky*, *waning immunity*). |
| 9 | `key_assumptions` | Asumsi utama (pencampuran homogen, musiman $\beta(t)$, struktur usia, populasi konstan, dll.). |
| 10 | `fixed_biological_parameters` | Parameter yang diambil dari literatur beserta nilai, satuan, dan rujukan aslinya ($1/\sigma$, $1/\gamma$, efikasi vaksin, dll.). |
| 11 | `estimated_parameters` | Parameter yang diestimasi dari data beserta nilai/rentang ketidakpastian dan satuannya ($\beta$, proporsi pelaporan $\rho$, kondisi awal, dll.). |
| 12 | `r0_or_reff_formulation_and_value` | Rumus analitik $R_0$ / $R_{\text{eff}}$ (mis. via *Next Generation Matrix*) dan nilai estimasi beserta syarat asumsi berlakunya. |
| 13 | `data_source_and_observation_model` | Jenis data surveilans (kasus terlapor bulanan/tahunan/mingguan, suspek vs terkonfirmasi lab) dan model observasi (bagaimana kasus terlapor dihubungkan ke insidensi baru/transisi $E \to I$, bukan langsung disamakan dengan $I(t)$). |
| 14 | `estimation_method` | Metode estimasi parameter (NLS, MLE Poisson/NegBin, MCMC/Bayesian, ABC, dll.) dan perangkat lunak yang digunakan. |
| 15 | `validation_and_sensitivity` | Strategi validasi (*goodness-of-fit*, *out-of-sample*, *RMSE/MAE/AIC*) dan analisis sensitivitas (PRCC/LHS, indeks elastisitas $R_0$, *profile likelihood*). |
| 16 | `key_findings` | Temuan substantif utama (dibedakan secara tegas antara temuan empiris dan hasil simulasi). |
| 17 | `stated_limitations_and_critique` | Kelemahan yang diakui penulis dan evaluasi kritis agen (mis. identifiabilitas, asumsi homogenitas, *under-reporting*). |
| 18 | `relevance_to_indonesia_study` | Implikasi langsung bagi perumusan pertanyaan penelitian, desain model, dan perbandingan pada studi Indonesia ini. |

---

## 5. Interpretation

1. **Korpus lokal merupakan titik awal yang kuat tetapi belum memadai jika berdiri sendiri**:
   - Keberadaan 203 entri unik Scopus (2020–2026) menyediakan jendela yang sangat baik atas tren terkini pemodelan campak dan studi campak Indonesia pasca-2020.
   - Namun, terdapat empat kesenjangan struktural yang terungkap sejak inventarisasi awal: (a) **nol abstrak dan nol teks penuh lokal**, (b) **tidak adanya literatur fondasi pra-2020**, (c) **indikasi batas 100 entri (*truncation*)** pada `estimasi parameter.bibtex`, dan (d) **proporsi *noise* non-campak serta model fraksional murni yang signifikan** (mis. 13 judul COVID-19 pada `estimasi parameter.bibtex` dan 25 kemunculan judul *fractional* lintas berkas).
2. **Kebutuhan pemisahan tegas antara studi empiris Indonesia dan studi metodologi pemodelan**:
   - Pada `penelitian campak Indonesia.bibtex`, dari 37 entri hanya 2 judul yang mengindikasikan pemodelan matematis; mayoritas merupakan studi epidemiologi deskriptif/faktor risiko/surveilans. Ini justru mengisyaratkan **potensi kesenjangan penelitian (*research gap*)** yang penting untuk diverifikasi pada Stage 1B: masih terbatasnya model matematis campak Indonesia yang dikalibrasi secara transparan dengan mempertimbangkan cakupan MCV1/MCV2, model observasi, dan uji validasi/sensitivitas yang ketat.
3. **Kesesuaian dengan prinsip integritas ilmiah**:
   - Protokol ini secara eksplisit mencegah kesalahan umum dalam tinjauan pustaka pemodelan epidemiologi: menebak persamaan/parameter dari judul saja, menyamakan kasus terlapor dengan prevalensi aktif $I(t)$, dan mengadopsi model fraksional yang tidak tervalidasi secara biologis.

---

## 6. Limitations

1. **Ketergantungan pada Akses Teks Penuh Eksternal pada Stage 1B**: Karena berkas `.bibtex` lokal tidak memuat abstrak maupun PDF teks penuh, kelengkapan ekstraksi pada Stage 1B akan bergantung pada ketersediaan artikel *Open Access* melalui DOI/basis data publik serta PDF tambahan yang dapat disediakan oleh peneliti untuk artikel berbayar (*paywalled*).
2. **Sinyal Kata Kunci Judul Bersifat Indikatif, Bukan Final**: Penghitungan sinyal judul pada Tabel 1 (mis. 129 judul campak, 15 judul campak+Indonesia) dilakukan murni untuk pemetaan awal korpus pada Stage 1A; artikel campak yang tidak mencantumkan kata *"measles"* atau *"Indonesia"* secara eksplisit di judul akan tetap diverifikasi pada penyaringan Stage 1B.
3. **Bias Sumber Tunggal pada Korpus Awal**: Ketiga berkas `.bibtex` berasal semata-mata dari Scopus (*Publish or Perish*), sehingga berpotensi melewatkan artikel jurnal nasional Indonesia (Sinta/Garuda) dan literatur kesehatan masyarakat non-Scopus jika pencarian suplementer tidak diaktifkan.
4. **Keterbatasan Akses Jaringan pada Sandbox Terminal**: Pencarian metadata daring pada Stage 1B akan memanfaatkan alat pencarian web resmi yang tersedia di lingkungan agen (serta PDF yang diunggah peneliti ke `00_SOURCE_DATA/literature/` bila ada), tanpa mengubah berkas `.bibtex` asli.

---

## 7. Research Decisions Required

Sebelum Stage 1A disetujui dan Stage 1B dijalankan, peneliti dimohon memutuskan 4 hal berikut:

1. **Kebijakan Pencarian Suplementer**: Apakah peneliti menyetujui dilakukannya pencarian suplementer terarah di luar 3 berkas `.bibtex` lokal (yakni: literatur fondasi pra-2020 untuk parameter biologis/$R_0$, pencarian PubMed/Google Scholar/Garuda untuk studi Indonesia, serta dokumen teknis WHO/CDC/Kemenkes)?
2. **Penanganan Artikel *Paywalled* (Teks Penuh Tidak Terbuka)**: Apakah peneliti memiliki/akan menyediakan berkas PDF untuk artikel *paywalled* prioritas yang lolos penyaringan judul/abstrak, atau apakah Stage 1B dibatasi pada artikel *Open Access* (dengan artikel *paywalled* dicatat transparan sebagai *excluded/contextual*)?
3. **Aturan Model Turunan Fraksional (*Fractional-Order Models*)**: Apakah peneliti menyetujui usulan untuk **mengeksklusi** model turunan fraksional murni tanpa kalibrasi data campak nyata dari inti matriks literatur, dan hanya menginklusikan studi fraksional yang melakukan kalibrasi data nyata serta perbandingan terhadap ODE orde-integer?
4. **Target Jumlah Artikel Inti pada Matriks Literatur Stage 1B**: Apakah rentang target **25–40 artikel inti berteks penuh terverifikasi** (mencakup seluruh tema `T1`–`T5`, termasuk studi Indonesia dan literatur fondasi) sudah sesuai dengan kedalaman studi yang diharapkan?

---

## 8. Files Created or Modified

| Status | Jalur Berkas | Keterangan |
| :--- | :--- | :--- |
| **Dibuat** | `01_LITERATURE_REVIEW/review_protocol.md` | Laporan Stage 1A (Protokol Tinjauan Pustaka) dalam format 10 bagian baku. |
| **Dimodifikasi** | `research_config.yaml` | Memperbarui `workflow.current_stage` ke `"STAGE_1A_LITERATURE_REVIEW_PROTOCOL"`, `current_approval_status` ke `"PENDING APPROVAL"`, `next_unlocked_stage` ke `null`, dan `stage_1a_literature_review_protocol.status` ke `"PENDING APPROVAL"`. Stage 1B dan Tahap 2–8 tetap `LOCKED`. |
| **Dimodifikasi** | `09_RESEARCH_LOG/progress.md` | Mencatat persetujuan penyempurnaan konfigurasi dan pembaruan status Stage 1A menjadi `PENDING APPROVAL`. |
| **Dimodifikasi** | `09_RESEARCH_LOG/configuration_refinement_report.md` | Memperbarui status penyempurnaan konfigurasi menjadi `APPROVED` sesuai persetujuan eksplisit peneliti. |
| **Tidak Dimodifikasi** | `00_SOURCE_DATA/*` | Seluruh berkas asli (termasuk 3 berkas `.bibtex`) tetap utuh dan tidak tersentuh. |

---

## 9. Recommendation for Next Stage

Apabila protokol pada laporan ini telah sesuai (atau setelah revisi jika ada perubahan atas 4 keputusan di Bagian 7):
1. Peneliti memberikan perintah eksplisit `APPROVE` untuk **Stage 1A — Literature Review Protocol** (yang **hanya** akan membuka izin **Stage 1B — Full Literature Review** dan **tidak** membuka Stage 2).
2. Setelah Stage 1B berstatus `unlocked`, peneliti dapat memberikan perintah terpisah (mis. menjalankan `run-stage` untuk Stage 1B) agar agen melaksanakan penyaringan penuh, ekstraksi matriks literatur (`01_LITERATURE_REVIEW/literature_matrix.csv`), sintesis perbandingan SIR vs SEIR, identifikasi kesenjangan riset, dan usulan pertanyaan penelitian pada `01_LITERATURE_REVIEW/stage_1_report.md`.

---

## 10. Approval Status

**APPROVED** *(Disetujui secara eksplisit oleh peneliti pada 2026-12-02)*

### Keputusan Peneliti yang Ditetapkan (`DEC-001` – `DEC-004`)
1. **Pencarian Suplementer (`DEC-001`)**: **Disetujui** — Pencarian suplementer terarah diaktifkan (literatur fondasi pra-2020, PubMed/Google Scholar/Garuda, serta dokumen teknis WHO/CDC/Kemenkes sebagai konteks).
2. **Artikel *Paywalled* (`DEC-002`)**: **Disetujui (Fokus *Open Access*)** — Tidak ada berkas PDF berbayar lokal dari peneliti; ekstraksi parameter inti dibatasi pada teks penuh *Open Access* yang terverifikasi, sedangkan artikel *paywalled* dicatat transparan di log seleksi tanpa menebak isi.
3. **Model Turunan Fraksional (`DEC-003`)**: **Disetujui** — Model fraksional murni tanpa kalibrasi data campak nyata dieksklusi dari inti matriks literatur; hanya diinklusikan bila dikalibrasi data nyata dan dibandingkan dengan ODE orde-integer.
4. **Target Artikel Inti (`DEC-004`)**: **Disetujui** — Target 25–40 artikel inti berteks penuh terverifikasi lintas tema `T1`–`T5`.

*(Persetujuan Stage 1A ini hanya membuka izin **Stage 1B — Full Literature Review**. Stage 2–8 tetap `LOCKED`.)*
