# Stage Report

**Tahap**: `STAGE 1B — FULL LITERATURE REVIEW` (Sub-tahap dari `STAGE 1 — LITERATURE REVIEW`)  
**Proyek**: `MEASLES-MATHEMATICAL-MODELLING` — *Mathematical Modelling of Measles Transmission in Indonesia*  
**Tanggal**: 2026-12-02  
**Berkas Laporan**: `01_LITERATURE_REVIEW/stage_1_report.md`  
**Lampiran Terstruktur**: `01_LITERATURE_REVIEW/screening_log.csv` (236 catatan seleksi) dan `01_LITERATURE_REVIEW/literature_matrix.csv` (40 artikel inti, 18 kolom baku)

---

## 1. Objective

Melaksanakan tinjauan pustaka secara penuh dan sistematis sesuai protokol **Stage 1A** yang telah disetujui (`01_LITERATURE_REVIEW/review_protocol.md`, keputusan `DEC-001` s.d. `DEC-004`) guna:
1. Menyaring secara transparan seluruh korpus bibliografis lokal (`00_SOURCE_DATA/literature/`, *read-only*) serta hasil pencarian suplementer terarah.
2. Menyusun matriks literatur 18 kolom berbasis artikel berteks penuh *Open Access* yang terverifikasi (`DEC-002`, `DEC-004`).
3. Membandingkan kesesuaian kerangka model kompartemen (**SIR**, **SEIR**, **SVEIR/$SV_1V_2EIR$**, **TSIR**, **berstruktur usia**, **stokastik**, dan **fraksional**) untuk epidemiologi campak.
4. Mengekstrak asumsi utama, parameter biologis/epidemiologis, rumusan $R_0$, metode estimasi parameter, model observasi, serta strategi validasi dan analisis sensitivitas.
5. Mengidentifikasi kesenjangan penelitian (*research gaps*) spesifik Indonesia dan merumuskan kandidat pertanyaan penelitian untuk dievaluasi lebih lanjut bersama hasil **Stage 2 — Data Audit**.

---

## 2. Materials and Sources

Seluruh bahan sumber ditangani secara ketat berdasarkan prinsip *evidence-based research* dan *read-only* terhadap `00_SOURCE_DATA/`:

1. **Korpus Primer Lokal (`00_SOURCE_DATA/literature/`, *read-only*, 224 entri mentah Scopus 2020–2026)**:
   - `estimasi parameter.bibtex` (100 entri)
   - `penelitian campak Indonesia.bibtex` (37 entri)
   - `penelitian SIRSEIR campak.bibtex` (87 entri)
2. **Pencarian Suplementer Terarah (`DEC-001`, 12 sumber terverifikasi)**:
   - **6 literatur fondasi pra-2020** (parameter biologis campak, $R_0$, efektivitas vaksin lapangan MCV1/MCV2, dinamika TSIR, dan dinamika musiman-vaksinasi parsial): Guerra et al. (2017), Lessler et al. (2009), Moss (2017), Uzicanin & Zimmerman (2011), Bjørnstad et al. (2002), Ferrari et al. (2008).
   - **2 literatur metodologi inti** (model observasi & identifiabilitas praktis SEIR): King et al. (2015), Roosa & Chowell (2019).
   - **2 artikel *Open Access* Indonesia terakreditasi/internasional** di luar ekspor Scopus awal: Ainishafa, Abadi & Savitri (2026, *CAUCHY*, kasus Sidoarjo, Jawa Timur) dan Fadhilah & Arif (2026, *SOIC*, estimasi parameter-keadaan SEIR/SVEIR berbasis GA + Kalman/EKF/UKF).
   - **2 dokumen teknis resmi WHO/UNICEF (blok kontekstual terpisah)**: *Measles vaccines: WHO position paper – April 2017* (*WER* 92(17)) dan Burton et al. (2009, *Bull WHO*, metodologi WUENIC).
3. **Kepatuhan Integritas Data**: Tidak satu pun berkas pada `00_SOURCE_DATA/` (termasuk dataset kasus, populasi, imunisasi, dan `360_Indonesia`) dimodifikasi atau dianalisis pada Stage 1B ini.

---

## 3. Methods

Pelaksanaan Stage 1B mengikuti alur 4 tahap adaptasi **PRISMA-ScR** dan keputusan `DEC-001`–`DEC-004`:
1. **Tahap 1 — Deduplikasi**: Menggabungkan 224 entri lokal dari 3 berkas `.bibtex` menggunakan kunci primer DOI (huruf kecil) dan kunci sekunder judul ternormalisasi, mencatat seluruh duplikat secara eksplisit pada `screening_log.csv`.
2. **Tahap 2 — Penyaringan Judul, Tipe Dokumen, & Aturan `DEC-003`**: Mengeluarkan publikasi non-riset (*Editorial*, *Letter*, *Note*, *Short Survey*, *Conference Review*), artikel non-campak (*off-topic*), serta model fraksional/fuzzy tanpa kalibrasi data nyata dibandingkan ODE orde-integer (`DEC-003`).
3. **Tahap 3 — Verifikasi Akses Terbuka & Penapisan Kelayakan (`DEC-002`, `DEC-004`)**: Memverifikasi ketersediaan dan substansi artikel *Open Access* melalui rujukan DOI/publikasi resmi (PubMed/PMC, PLOS, Nature/Scientific Reports, BMC, CDC MMWR, WHO WPSAR, MDPI, AIMS, Elsevier OA, Hindawi/Wiley OA, IAENG, dan jurnal terakreditasi Indonesia). Artikel berbayar (*paywalled*) tanpa PDF lokal dicatat transparan sebagai dieksklusi (`DEC-002`) dan tidak pernah ditebak parameternya.
4. **Tahap 4 — Ekstraksi Matriks 18 Kolom & Sintesis Tematik (`T1`–`T5`)**: Memasukkan **40 artikel inti *peer-reviewed* terverifikasi** (`LIT-001` s.d. `LIT-040`) ke `01_LITERATURE_REVIEW/literature_matrix.csv` (sesuai rentang target 25–40 pada `DEC-004`), plus mendokumentasikan 2 dokumen teknis resmi WHO/WUENIC secara terpisah sebagai rujukan kontekstual. Setiap nilai numerik dan DOI diverifikasi terlebih dahulu sebelum dicatat.

---

## 4. Results

### 4.1 Ringkasan Alur Seleksi PRISMA-ScR (`screening_log.csv`)

| Tahap Seleksi | Jumlah | Keterangan |
| :--- | :---: | :--- |
| Identifikasi — Korpus lokal Scopus (3 berkas `.bibtex`) | 224 | 100 + 37 + 87 entri mentah |
| Duplikat dihapus (berdasarkan DOI / judul ternormalisasi) | -21 | Tercatat pada `screening_log.csv` (`Excluded - Duplicate`) |
| **Rekaman unik korpus lokal yang disaring** | **203** | — |
| Eksklusi — Tipe non-riset (*Editorial/Letter/Note/Short Survey/Conf. Review*) | -7 | Sesuai protokol Stage 1A |
| Eksklusi — *Off-topic* (non-campak: COVID-19, pneumonia, tsunami, stunting, gondongan, dll.) | -72 | Di luar fokus transmisi campak |
| Eksklusi — Di luar cakupan inti (studi multi-penyakit sekunder non-Indonesia) | -3 | Kontekstual non-inti |
| Eksklusi — Model fraksional/fuzzy (`DEC-003`) | -21 | Model fraksional/skema numerik tanpa perbandingan ODE terkalibrasi inti (*Catatan*: Islam et al., 2020 **dipertahankan** karena membandingkan ODE vs FDE pada data nyata) |
| Eksklusi — Prosiding konferensi / bab buku tanpa teks penuh OA terverifikasi (`DEC-002`) | -6 | Tidak memenuhi syarat verifikasi penuh |
| Eksklusi — *Paywalled* tanpa PDF lokal atau non-prioritas di luar kuota inti (`DEC-002`/`DEC-004`) | -64 | Dicatat transparan; tidak ditebak isinya |
| **Lolos dari korpus lokal Scopus ke Matriks Inti** | **30** | Seluruhnya terverifikasi OA (`LIT-001`–`LIT-028`, `LIT-030`–`LIT-031`) |
| Identifikasi — Pencarian suplementer terarah (`DEC-001`) | +12 | 6 fondasi pra-2020 + 2 metodologi + 2 Indonesia OA + 2 dokumen teknis resmi WHO |
| **Total Artikel Inti *Peer-Reviewed* pada `literature_matrix.csv`** | **40** | **30 lokal Scopus + 10 suplementer** (tepat dalam target 25–40 `DEC-004`) |
| **Dokumen Teknis Resmi Kontekstual (Terpisah)** | **2** | WHO Measles Position Paper (2017) & Burton et al. (2009) WUENIC |
| **Total Rekaman Terdokumentasi pada `screening_log.csv`** | **236** | 224 lokal + 12 suplementer (100% tertelusur) |

---

### 4.2 Sintesis Epidemiologi Campak & Imunisasi MCV1/MCV2 di Indonesia (Tema T1)

Bukti empiris Indonesia dari korpus terpilih menunjukkan empat pola epidemiologis kunci:
1. **Penurunan jangka panjang diikuti lonjakan tajam pasca-COVID-19**: Laporan surveilans nasional CDC *MMWR* (`LIT-007`, Chacko et al., 2023) mencatat insidensi campak terlapor di Indonesia turun 95% dari **33,2 kasus per juta penduduk (2013)** menjadi **1,4 per juta (2021)**, sebelum melonjak kembali menjadi **29 kasus per juta pada 2022** akibat gangguan imunisasi rutin dan surveilans selama pandemi COVID-19.
2. **Penurunan cakupan rutin MCV1 & MCV2 serta *dropout* antar-dosis**: Antara 2013 dan 2022, cakupan rutin **MCV1 turun dari 87% menjadi 84%** dan **MCV2 turun dari 76% menjadi 67%** (`LIT-007`), jauh di bawah target eliminasi WHO $\ge 95\%$ untuk dua dosis secara merata di setiap kabupaten/kota (WHO, 2017; `LIT-027`, Plans-Rubió, 2020). Secara global, analisis GBD 2023 (`LIT-015`, Haeuser et al., 2025) menempatkan stagnasi MCV1 2010–2019 dan celah MCV2 sebagai tantangan utama menuju target IA2030. Investigasi KLB di Brondong, Lamongan, Jawa Timur tahun 2023 (`LIT-011`, Ua et al., 2025) mengonfirmasi bahwa *dropout* MCV2 (dipicu jeda panjang antara dosis 1 usia 9 bulan dan dosis 2 usia 18–24 bulan, gangguan pandemi, serta keraguan vaksin) memicu KLB berpola propagasi dengan 62,7% kasus dirawat inap dan 60,8% terklaster di satu desa.
3. **Heterogenitas subnasional yang tajam**: Kerentanan campak di Indonesia tidak seragam antar-provinsi maupun antar-desa. Di Aceh (`LIT-012`, Murphy et al., 2025), keraguan berbasis keagamaan (*halal/haram*) dan kekhawatiran keamanan vaksin menjadi penghambat struktural utama di luar kendala pasokan. Di Langkat, Sumatera Utara (`LIT-008`, Sitepu et al., 2020), status belum divaksinasi ($\text{aOR} = 2{,}31$) dan kontak langsung kasus ($\text{aOR} = 1{,}15$) merupakan faktor risiko dominan dengan *attack rate* tertinggi pada anak usia 1–4 tahun. Di Cirebon, Jawa Barat (`LIT-013`, Salim et al., 2026), analisis SEM-PLS pada 424 desa menegaskan bahwa cakupan nominal tinggi saja tidak cukup tanpa kapasitas respons surveilans dan sistem kesehatan desa. Bahkan di dalam Jawa Timur sendiri, studi pemodelan Sidoarjo (`LIT-040`, Ainishafa et al., 2026) mengestimasi $R_0 = 0{,}668$ (rezim bebas penyakit) sementara Lamongan mengalami KLB serius (`LIT-011`).
4. **Kualitas surveilans, *under-reporting*, dan misklasifikasi klinis**: Analisis data surveilans nasional 2008–2013 (`LIT-009`, Setiawaty et al., 2024; 115.105 kasus terlapor) menunjukkan hanya **16%–37% kasus suspek yang diuji laboratorium**, dan dari spesimen yang diuji hanya **12%–26% positif IgM campak** sementara **24%–44% ternyata rubela**. Evaluasi *Case-Based Measles Surveillance* (CBMS) di Bantul, Yogyakarta (`LIT-010`, Gusrina et al., 2024) juga menemukan kelemahan pelaporan fasilitas kesehatan swasta. Sementara itu, dokumen metodologi WUENIC (Burton et al., 2009) menekankan bahwa cakupan administratif rutin dapat terbias oleh denominator populasi target yang tidak akurat, sehingga perlu dibandingkan dengan estimasi terkalibrasi survei (*WUENIC*).

---

### 4.3 Perbandingan Sistematis Struktur Model Kompartemen (Tema T2)

| Keluarga Model | Studi Representatif | Struktur Kompartemen & Ciri Utama | Kelebihan | Kelemahan & Asumsi Kritis | Kesesuaian Awal untuk Data Indonesia |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **SIR / SIHR / SVIR** (tanpa kompartemen laten $E$) | `LIT-001` (Fakhruddin 2020, Jakarta SIHR), `LIT-018` (Tilahun 2020, $SV_1V_2IR$), `LIT-040` (Ainishafa 2026, Sidoarjo SVIR) | $S \to I \to (H) \to R$ atau $S \to V_1 \to V_2 \to I \to R$ | Parsimoni tinggi (parameter paling sedikit, risiko *non-identifiability* lebih rendah pada data tahunan/kasar). | **Kelemahan biologis utama**: Mengabaikan masa laten campak (~8–10 hari) yang hampir sama panjang dengan masa infeksiusnya (~8 hari), sehingga mendistorsi laju pertumbuhan epidemi (*generation time*) dan hubungan $r$ terhadap $R_0$. | Berguna hanya sebagai **model pembanding (*baseline*)** atau bila resolusi data sangat kasar (tahunan); kurang tepat secara biologis untuk dinamika KLB mingguan/bulanan. |
| **SEIR Dasar & SVEIR (1 Dosis / Umum)** | `LIT-005` (Hamzah 2025), `LIT-016` (Kuddus 2021), `LIT-019` (El Hajji 2022), `LIT-022` (Berhe 2024), `LIT-030` (Chin 2020) | $S \to (V) \to E \to I \to R$ dengan demografi terbuka ($\Lambda, \mu$) | Memisahkan fase laten ($E$) dan infeksius ($I$) secara konsisten dengan biologi campak; rumus $R_0$ analitik (NGM) dan indeks sensitivitas jelas. | Satu kompartemen $V$ tidak membedakan efikasi MCV1 usia 9 bulan (~84%) vs MCV2 (~94%) maupun *dropout* MCV1 $\to$ MCV2; pencampuran homogen mengabaikan struktur usia. | **Kandidat kuat tahap awal** untuk menguji kesesuaian dasar SEIR vs SIR dan menilai sensitivitas parameter pada data nasional/provinsi. |
| **$SV_1V_2EIR$ / SVEIQR / Model 2 Dosis (MCV1 & MCV2)** | `LIT-002` (Aldila 2025, Jakarta), `LIT-003` (Rahmayani 2021, Jakarta), `LIT-006` (Bahri 2026), `LIT-021` (Ibrahim & Dénes 2023) | Memisahkan $V_1$ (MCV1, proteksi parsial) dan $V_2$ (MCV2, proteksi tinggi), kadang ditambah $Q$ atau musiman $\beta(t)$ | Langsung merepresentasikan kebijakan imunisasi Indonesia (MCV1 9 bln + MCV2 18–24 bln) dan *dropout* antar-dosis; mendukung analisis skenario kebijakan. | Menambah jumlah parameter bebas sehingga memperburuk *practical identifiability* (`LIT-039`, Roosa & Chowell, 2019) apabila data surveilans hanya agregat tahunan tanpa stratifikasi status vaksinasi kasus. | **Kandidat utama yang paling relevan secara epidemiologis untuk Indonesia**, dengan syarat parameter biologis & efikasi vaksin dijangkarkan (*fixed/prior*) dari literatur agar tetap teridentifikasi. |
| **TSIR (*Time-Series SIR*)** | `LIT-036` (Bjørnstad 2002), `LIT-024` (Leung & Ferrari 2025), `LIT-028` (Madden 2024) | Rekonstruksi rentan diskret bi-mingguan berbasis angka kelahiran & kasus terlapor dengan fraksi pelaporan $\rho$ | Sangat kuat untuk mengestimasi fraksi pelaporan $\rho$ dan transmisi musiman pada deret waktu panjang. | Membutuhkan deret waktu resolusi **bi-mingguan** selama banyak tahun; tanpa koreksi kasus pra-vaksinasi usia <9 bulan, estimasi $\rho$ terbias (`LIT-024`). | Tidak dapat diterapkan langsung bila data Indonesia yang tersedia pada Tahap 2 hanya beresolusi **tahunan**; sangat bernilai sebagai rujukan konseptual model observasi ($\rho$). |
| **Model Berstruktur Usia (*Age-Structured* / DynaMICE)** | `LIT-014` (Fu 2021, mencakup Indonesia), `LIT-025` (Fu 2026), `LIT-026` (Goult 2024) | Kompartemen terstratifikasi usia dengan matriks kontak sosial, antibodi maternal, dan efikasi vaksin linier menurut usia | Paling realistis secara biologis untuk menangkap kerentanan usia 1–4 tahun, antibodi maternal, dan efektivitas SIA *zero-dose*. | Membutuhkan data masukan beresolusi tinggi (matriks kontak, seroprevalensi usia, CFR terstratifikasi usia) yang sering tidak tersedia lengkap di tingkat provinsi Indonesia. | Dijadikan **referensi pembanding eksternal** (khususnya `LIT-014` untuk Indonesia) dan pertimbangan perluasan hanya jika Tahap 2 membuktikan tersedianya data terstratifikasi usia. |
| **Model Stokastik & Musiman ($\beta(t)$)** | `LIT-018` (Tilahun 2020), `LIT-023` (Xue 2020), `LIT-037` (Ferrari 2008) | Penambahan *noise* demografis/lingkungan atau transmisi periodik $\beta(t)$ | Menangkap *stochastic fadeout*, variabilitas KLB pasca-vaksinasi parsial (`LIT-037`), dan siklus tahunan/musiman (`LIT-023`). | Memerlukan data minimal bulanan/mingguan untuk mengidentifikasi amplitudo musiman dan varians proses. | Evaluasi musiman/stokastik hanya layak apabila audit Tahap 2 menemukan data beresolusi minimal bulanan/mingguan. |
| **Model Orde Fraksional (Caputo/ABC)** | `LIT-020` (Islam et al., 2020 — *memenuhi DEC-003*) | Turunan fraksional orde $0 < \alpha \le 1$ pada sistem SEIR | Kadang menurunkan SSE pada kurva KLB anomalistik tertentu (Portsmouth $\alpha \approx 0{,}88$). | Pada New York & London, $\alpha \approx 0{,}99\text{--}1{,}0$ (tidak mengungguli ODE klasik); interpretasi biologis $\alpha$ lemah dan menambah parameter tak-teridentifikasi. | **Tidak direkomendasikan** sebagai model inti; ODE orde-integer lebih terjustifikasi secara biologis dan parsimoni (`DEC-003`). |

---

### 4.4 Sintesis Parameter Biologis, Efikasi Vaksin, dan $R_0$ (Tema T3)

Seluruh rentang parameter di bawah ini bersumber langsung dari literatur terverifikasi (memisahkan secara tegas **parameter biologis terpublikasi** dari **nilai estimasi terkalibrasi pada populasi berkekebalan parsial**):

| Parameter | Simbol Umum | Nilai / Rentang Terverifikasi | Satuan | Sumber Terverifikasi | Catatan Epidemiologis & Implikasi Model |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **Masa inkubasi** (paparan $\to$ gejala/prodromal) | — | Median **12,5 hari** (95% CI: 11,8–13,3 hari); rentang klinis 7–21 hari (prodromal 10–14 hari; ruam 2–4 hari kemudian) | hari | `LIT-033` (Lessler et al., 2009), `LIT-034` (Moss, 2017) | Inkubasi klinis **tidak identik** dengan masa laten, karena penderita mulai menular ~4 hari sebelum ruam. |
| **Masa laten** (paparan $\to$ awal infeksius, $1/\sigma$) | $1/\sigma$ (atau $1/\delta$) | Sekitar **8–10 hari** ($\sigma \approx 0{,}10\text{--}0{,}125\text{ hari}^{-1}$; beberapa studi bulanan memakai $\sigma = 2{,}17\text{ bulan}^{-1} \approx 13{,}8$ hari pada `LIT-023`) | hari ($\sigma$: $\text{hari}^{-1}$) | Turunan langsung dari `LIT-033` (Lessler et al., 2009) & `LIT-034` (Moss, 2017); `LIT-023` (Xue et al., 2020) | Masa laten yang panjang membenarkan penggunaan kompartemen $E$ (SEIR) dibanding SIR murni. |
| **Masa infeksius** ($1/\gamma$) | $1/\gamma$ | Sekitar **8 hari** (4 hari sebelum s.d. 4 hari sesudah muncul ruam; $\gamma \approx 0{,}125\text{ hari}^{-1}$). *Catatan*: konvensi model diskret/DynaMICE memakai **14 hari** ($\approx$ *generation time*, `LIT-014`, `LIT-036`); model China bulanan memakai $3\text{ bulan}^{-1}$ (`LIT-023`). | hari ($\gamma$: $\text{hari}^{-1}$) | `LIT-034` (Moss, 2017), `LIT-014` (Fu et al., 2021), `LIT-036` (Bjørnstad et al., 2002), `LIT-023` (Xue et al., 2020) | Konsistensi dimensi wajib dijaga: jika model beresolusi hari/minggu/tahun, $\sigma$ dan $\gamma$ harus dikonversi ke satuan waktu yang sama! |
| **Efikasi / Efektivitas Vaksin MCV1 (usia 9–11 bulan — jadwal Indonesia)** | $\varepsilon_1$ / $\text{VE}_1$ | Median lapangan **77,0%** (IQR 62%–91%); **84,0%** (IQR 72,0%–95,0%) pada studi terverifikasi kartu & lab; WHO Position Paper: **~84%** pada usia 9 bulan | proporsi (tak berdimensi) | `LIT-035` (Uzicanin & Zimmerman, 2011), WHO (2017), `LIT-026` (Goult et al., 2024) | Efikasi lebih rendah pada usia 9 bulan disebabkan interferensi antibodi maternal — alasan biologis mengapa 1 dosis (MCV1) saja **tidak cukup** memutus transmisi. |
| **Efikasi / Efektivitas Vaksin MCV1 ($\ge 12$ bulan) & 2 Dosis (MCV2)** | $\varepsilon_2$ / $\text{VE}_2$ | MCV1 $\ge 12$ bln: **92,0%–92,5%** (WHO: 93%–95%); **2 dosis (MCV2)**: median **94,1%** (IQR 88,3%–98,3%; Plans-Rubió memakai tolok ukur ~95%) | proporsi (tak berdimensi) | `LIT-035` (Uzicanin & Zimmerman, 2011), WHO (2017), `LIT-027` (Plans-Rubió, 2020) | Memodelkan perbedaan $\varepsilon_1 \approx 0{,}84$ vs $\varepsilon_2 \approx 0{,}94\text{--}0{,}95$ krusial bagi studi Indonesia. |
| **$R_0$ Intrinsik** (populasi rentan penuh) | $R_0$ | Literatur klasik sering mengutip **12–18**, namun tinjauan sistematis global menemukan rentang **1,43–770** (`LIT-032`) dan studi 172 seroprevalensi di 57 LMIC menemukan rentang **0,93–147** dengan **<13%** median berada di dalam 12–18 (`LIT-025`); DynaMICE memakai baseline **16** (`LIT-014`). | tak berdimensi | `LIT-032` (Guerra et al., 2017), `LIT-025` (Fu et al., 2026), `LIT-014` (Fu et al., 2021) | Menunjukkan bahwa $R_0$ sangat kontekstual (kepadatan, struktur usia, HDI); tidak boleh diasumsikan seragam tanpa uji sensitivitas. |
| **$R_0$ Kontrol / $R_{\text{eff}}$ Terkalibrasi** (populasi dengan imunisasi parsial) | $R_c$ / $R_{\text{eff}}$ | Ethiopia 2015: **1,3973** (`LIT-022`); China 2013–2016: **1,0077** (`LIT-023`); Sidoarjo, Indonesia: **0,668** (`LIT-040`). | tak berdimensi | `LIT-022` (Berhe et al., 2024), `LIT-023` (Xue et al., 2020), `LIT-040` (Ainishafa et al., 2026) | Banyak studi kompartemen melaporkan $R_0$ *dengan vaksinasi* (sebenarnya **control reproduction number** $R_c$) di sekitar 1 — harus dibedakan secara ketat dari $R_0$ intrinsik! |
| **Ambang Cakupan Kritis ($p_c$)** | $p_c$ | $p_c = \dfrac{1 - 1/R_0}{\text{VE}}$: pada $\text{VE} = 0{,}95$, $R_0 = 6 \Rightarrow p_c \approx 87{,}7\%$; $R_0 = 15 \Rightarrow p_c \approx 98{,}2\%$; $R_0 = 19 \Rightarrow p_c \approx 99{,}7\%$. Target WHO: $\ge 95\%$ 2 dosis merata di setiap kabupaten. | proporsi | `LIT-027` (Plans-Rubió, 2020), WHO (2017) | Cakupan nasional Indonesia 2022 (MCV1 84%, MCV2 67% pada `LIT-007`) berada jauh di bawah $p_c$, menjelaskan tingginya risiko KLB berulang. |
| **Fraksi Pelaporan Surveilans ($\rho$)** | $\rho$ | Inggris & Wales pra-vaksinasi: **$\rho \approx 0{,}52 \pm 0{,}01$** (`LIT-036`); di Indonesia, hanya **16%–37%** suspek diuji lab (`LIT-009`) dengan kelemahan pelaporan faskes swasta (`LIT-010`). | proporsi (tak berdimensi) | `LIT-036` (Bjørnstad et al., 2002), `LIT-009` (Setiawaty et al., 2024), `LIT-010` (Gusrina et al., 2024), `LIT-024` (Leung & Ferrari, 2025) | **Bukti definitif** bahwa kasus terlapor bukanlah prevalensi infeksius aktif $I(t)$ dan pasti mengandung *under-reporting* serta potensi misklasifikasi suspek. |

---

### 4.5 Sintesis Metode Estimasi Parameter, Model Observasi, Identifiabilitas, Validasi & Sensitivitas (Tema T4 & T5)

1. **Kesalahan Umum yang Wajib Dihindari dalam Estimasi Parameter**:
   - **Larangan *fitting* pada kurva kasus kumulatif (`LIT-038`, King et al., 2015)**: Mencocokkan ODE deterministik ke kasus kumulatif dengan *least squares* melanggar asumsi galat independen (*i.i.d.*), menyembunyikan kegagalan model (*lack-of-fit*), membiaskan estimasi $R_0$, dan menghasilkan interval kepercayaan yang terlalu sempit secara semu (*vastly overconfident*). Model harus dicocokkan pada **insidensi mentah per interval waktu** (*raw interval incidence*), idealnya menggunakan *likelihood* cacahan (Poisson atau *Negative Binomial* untuk menangani *overdispersion*).
   - **Pemisahan wajib antara keadaan laten $I(t)$ dan kasus terlapor $C_{\text{obs}}(t)$**: Dalam model SEIR, kasus baru yang terjadi pada interval $[t_{k-1}, t_k]$ adalah integral fluks infeksi baru (mis. $\int_{t_{k-1}}^{t_k} \sigma E(t)\,dt$ atau $\int_{t_{k-1}}^{t_k} \beta S(t)I(t)/N\,dt$), lalu dikalikan fraksi pelaporan $\rho \in (0,1]$:
     $$\mathbb{E}[C_{\text{obs}}(t_k)] = \rho \int_{t_{k-1}}^{t_k} \sigma E(t)\,dt$$
     Bukan menyamakan $C_{\text{obs}}(t_k) = I(t_k)$ secara naif! Selain itu, `LIT-024` (Leung & Ferrari, 2025) membuktikan bahwa pada jadwal MCV1 usia 9 bulan (seperti Indonesia), menganggap vaksinasi sekadar mengurangi angka kelahiran dalam TSIR membiaskan estimasi $\rho$ dan beban total akibat *double-counting* anak yang terinfeksi sebelum usia 9 bulan.
2. **Perbandingan Metode Estimasi Parameter**:
   - **Nonlinear Least Squares (NLS)** (`LIT-001`, `LIT-020`, `LIT-022`): Sederhana dan cepat, tetapi mengasumsikan varians galat konstan (*homoscedastic Gaussian*) sehingga rentan pada data cacahan bervarians besar kecuali disertai *parametric bootstrap* (`LIT-039`).
   - **Maximum Likelihood Estimation (MLE) Poisson / Negative Binomial** (`LIT-038`): Lebih sesuai untuk data cacahan kasus surveilans, memungkinkan perbandingan model formal via **AIC / BIC** dan evaluasi identifiabilitas via *profile likelihood*.
   - **Bayesian MCMC** (`LIT-025`, Fu et al., 2026): Unggul untuk menggabungkan *prior* biologis terinformasi ($1/\sigma$, $1/\gamma$, $\varepsilon_1$, $\varepsilon_2$) dengan data terbatas serta menghasilkan distribusi posterior ketidakpastian secara alami.
   - **Hybrid State-Space Filtering (GA + Kalman/EKF/UKF)** (`LIT-029`, Fadhilah & Arif, 2026): Berguna untuk estimasi simultan keadaan laten ($E, I$) dan parameter pada deret waktu berfrekuensi tinggi, namun sensitif terhadap resolusi waktu kasar.
3. **Identifiabilitas Praktis & Prinsip Parsimoni (`LIT-039`, Roosa & Chowell, 2019)**:
   - Menambah terlalu banyak kompartemen atau mengestimasi seluruh parameter sekaligus menyebabkan degradasi tajam pada *practical identifiability* (interval kepercayaan melebar dan MSE melonjak).
   - Namun, **besaran komposit $R_0$ (atau $R_c$) tetap relatif tangguh (*robust*)** meski parameter individual berkorelasi — dengan syarat parameter biologis yang sudah mapan secara klinis ($1/\sigma$, $1/\gamma$, $\varepsilon_1$, $\varepsilon_2$) dijangkarkan dari literatur dan hanya parameter transmisi/konteks lokal ($\beta$, $\rho$, atau kondisi awal) yang diestimasi, lalu diuji dengan *parametric bootstrap* atau *profile likelihood*.
4. **Standar Validasi & Analisis Sensitivitas**:
   - **Validasi**: Tidak boleh hanya mengandalkan kecocokan visual (*visual fit*). Literatur mutakhir (`LIT-028`, `LIT-038`, `LIT-039`) mensyaratkan metrik kuantitatif (*RMSE*, *MAE*, *log-likelihood*, *AIC/BIC*), diagnosis residual, serta uji *out-of-sample* / *temporal holdout* (bila panjang deret waktu mencukupi) dan perbandingan antar-model kandidat (mis. SIR vs SEIR vs $SV_1V_2EIR$).
   - **Analisis Sensitivitas**: Gabungan **analisis sensitivitas lokal** (indeks sensitivitas maju ternormalisasi $\Upsilon_p^{R_0} = \frac{\partial R_0}{\partial p}\cdot\frac{p}{R_0}$, seperti pada `LIT-019`, `LIT-018`) dan **analisis sensitivitas global** (*Latin Hypercube Sampling* + *Partial Rank Correlation Coefficient* [LHS-PRCC], seperti pada `LIT-002`, `LIT-016`, `LIT-017`).

---

### 4.6 Kesenjangan Penelitian (*Research Gaps*) untuk Pemodelan Campak di Indonesia

Berdasarkan sintesis 40 studi inti, teridentifikasi **lima kesenjangan penelitian utama** pada studi pemodelan matematis campak di Indonesia:

1. **GAP-1 — Dominasi Studi Kota/Kabupaten Tunggal vs Minimnya Analisis Nasional/Lintas-Provinsi yang Terkalibrasi**: Studi pemodelan Indonesia yang terkalibrasi data nyata sebagian besar berfokus pada satu wilayah lokal — terutama DKI Jakarta (`LIT-001`, `LIT-002`, `LIT-003`) atau satu kabupaten seperti Sidoarjo (`LIT-040`) — sementara studi nasional (`LIT-004`, `LIT-005`) masih bersifat simulasi teoritis tanpa kalibrasi data surveilans Indonesia, dan studi global seperti DynaMICE (`LIT-014`) menyajikan agregat multi-negara tanpa fokus diagnostik antar-provinsi Indonesia.
2. **GAP-2 — Ketiadaan Model Observasi & Penanganan *Under-Reporting* / Misklasifikasi pada Model Kompartemen Indonesia**: Studi empiris Indonesia (`LIT-009`, `LIT-010`) membuktikan rendahnya proporsi uji laboratorium (16%–37%), tingginya kasus rubela dalam suspek campak, serta lemahnya pelaporan faskes swasta. Namun, nyaris tidak ada studi ODE kompartemen campak Indonesia (`LIT-001`, `LIT-002`, `LIT-003`, `LIT-040`) yang secara eksplisit memisahkan insidensi terlapor melalui fraksi pelaporan $\rho$ dan model galat cacahan (Poisson/Negative Binomial) atau menguji sensitivitas terhadap *under-reporting*.
3. **GAP-3 — Minimnya Perbandingan Formal SIR vs SEIR vs Model Dua-Dosis (MCV1/MCV2) Berbasis Data yang Sama**: Studi Indonesia umumnya langsung memilih satu struktur (SIHR di `LIT-001`, SVIR di `LIT-040`, SVEIQR di `LIT-002`, atau $SV_1V_2EIR$ di `LIT-003`) tanpa membandingkan secara kuantitatif (*AIC/BIC*, residual, dan *practical identifiability*) apakah penambahan kompartemen laten $E$ dan pemisahan dosis MCV1 ($\varepsilon_1 \approx 84\%$) vs MCV2 ($\varepsilon_2 \approx 94\%$) benar-benar teridentifikasi dan meningkatkan daya jelaskan terhadap data surveilans Indonesia.
4. **GAP-4 — Kurangnya Evaluasi Identifiabilitas Praktis & Ketidakpastian Parameter**: Mayoritas studi pemodelan campak Indonesia hanya melaporkan estimasi titik (*point estimate*) parameter dan kecocokan visual kurva, tanpa uji *practical identifiability* (*parametric bootstrap* / *profile likelihood* sesuai `LIT-039`) maupun ketidakpastian pada estimasi $R_0$ / $R_c$.
5. **GAP-5 — Kesenjangan Kuantifikasi Dampak Celah Cakupan MCV1–MCV2 & Disrupsi Pasca-Pandemi terhadap Risiko Resurgensi**: Meskipun studi epidemiologi Indonesia (`LIT-007`, `LIT-011`, `LIT-012`) mendokumentasikan penurunan MCV1 (84%) dan MCV2 (67%) serta disparitas antar-provinsi, integrasi langsung data cakupan MCV1/MCV2 (WUENIC/Kemenkes) dan demografi populasi Indonesia ke dalam analisis ambang $R_c$ dan simulasi skenario penutupan kesenjangan imunisasi masih terbatas.

---

### 4.7 Usulan Kandidat Pertanyaan Penelitian (*Proposed Research Questions*)

> **Catatan Metodologis Penting (`AGENTS.md` Bagian 2)**: Pertanyaan penelitian berikut merupakan **kandidat awal berbasis literatur** dan **belum mengasumsikan bahwa seluruh komponen dapat dijawab oleh dataset lokal**. Seleksi dan penyempurnaan final RQ wajib ditinjau ulang setelah **Stage 2 — Data Audit** memverifikasi resolusi waktu, cakupan geografis, definisi kasus, dan kelengkapan data `00_SOURCE_DATA/`.

- **RQ-1 (Pola Epidemiologis & Kesenjangan Imunisasi)**: Bagaimana pola temporal (dan spasial antar-provinsi, bila didukung resolusi data) kasus campak terlapor, laju insidensi terstandar populasi, serta kesenjangan cakupan MCV1 dan MCV2 di Indonesia berdasarkan data surveilans, demografi, dan imunisasi yang tersedia?
- **RQ-2 (Komparasi Struktur Model & Justifikasi Matematis)**: Di antara kerangka model kompartemen bertingkat — SIR dasar, SEIR dasar, dan ekstensi SEIR dengan vaksinasi (1 dosis vs 2 dosis MCV1/MCV2 dengan efikasi berbeda) — struktur model manakah yang paling parsimoni, konsisten secara biologis, dan teridentifikasi secara praktis (*practically identifiable*) untuk merepresentasikan dinamika transmisi campak di Indonesia sesuai resolusi data yang tersedia?
- **RQ-3 (Estimasi Parameter, $R_0$/$R_c$, & Model Observasi)**: Berapakah estimasi laju transmisi dan angka reproduksi efektif/kontrol ($R_c$ / $R_0$ di bawah asumsi yang dinyatakan secara eksplisit) untuk campak di Indonesia apabila model kompartemen dihubungkan ke kasus terlapor melalui model observasi insidensi dengan fraksi pelaporan ($\rho$), dan seberapa besar ketidakpastian serta sensitivitas estimasi tersebut terhadap asumsi *under-reporting*?
- **RQ-4 (Analisis Sensitivitas & Skenario Intervensi MCV1/MCV2)**: Parameter epidemiologis dan imunisasi manakah (laju transmisi $\beta$, cakupan MCV1, cakupan/retensi MCV2, atau efikasi vaksin) yang paling dominan memengaruhi $R_c$ dan beban kasus campak melalui analisis sensitivitas lokal dan global (LHS-PRCC), serta berapa tingkat peningkatan cakupan MCV1 dan MCV2 yang diperlukan untuk mendorong $R_c < 1$?

---

## 5. Interpretation

1. **Bukti terpublikasi mendukung SEIR (dengan representasi MCV1/MCV2) di atas SIR sebagai kerangka biologis utama**, karena masa laten campak (~8–10 hari) sebanding dengan masa infeksiusnya (~8 hari) dan jadwal Indonesia memberikan MCV1 pada usia 9 bulan (efikasi ~84%) sehingga dosis kedua MCV2 (~94%) sangat menentukan pencapaian ambang kekebalan kelompok.
2. **Namun, kompleksitas model harus dibatasi secara ketat oleh identifiabilitas dan resolusi data (*trade-off* realisme vs parsimoni)**: Mengacu pada `LIT-039` (Roosa & Chowell, 2019) dan `LIT-038` (King et al., 2015), jika audit Tahap 2 nantinya menunjukkan bahwa data kasus campak Indonesia pada `00_SOURCE_DATA/measles_cases/` beresolusi **tahunan** (berasal dari 5 laporan *Profil Kesehatan Indonesia* 2017–2021), maka pemodelan harus sangat berhati-hati: model berparameter terlalu banyak (mis. $SV_1V_2EIQTR$ dengan musiman dan 12 parameter bebas) hampir pasti **tidak teridentifikasi** (*unidentifiable*) dari 5 titik tahunan! Sebaliknya, pada data tahunan/provinsial, diperlukan pendekatan yang jauh lebih parsimoni, penjangkaran parameter biologis dari literatur (`LIT-033`, `LIT-034`, `LIT-035`), pemanfaatan variasi spasial lintas provinsi atau data deret waktu tambahan bila tersedia, serta analisis ketidakpastian yang jujur.
3. **Konsekuensi penting bagi integritas interpretasi $R_0$**: Berbeda dari asumsi buku teks $R_0 \in [12, 18]$, studi empiris LMIC (`LIT-025`, `LIT-032`) dan kalibrasi surveilans (`LIT-022`, `LIT-023`, `LIT-040`) menegaskan perlunya membedakan secara tegas antara **$R_0$ intrinsik** (populasi rentan penuh) dan **$R_c / R_{\text{eff}}$** (populasi dengan imunisasi parsial), serta tidak pernah mengeklaim bahwa kasus terlapor sama dengan prevalensi aktif $I(t)$.

---

## 6. Limitations

1. **Pembatasan Teks Penuh *Open Access* (`DEC-002`)**: Sebanyak 64 entri dari korpus lokal Scopus berada di balik *paywall* (tanpa PDF lokal) atau berada di luar kuota inti 40 studi (`DEC-004`). Meskipun seluruhnya dicatat transparan pada `screening_log.csv`, terdapat kemungkinan sebagian artikel *paywalled* (mis. studi di *Vaccine*, *Computers in Biology and Medicine*, atau *Journal of Theoretical Biology*) memuat detail kalibrasi tambahan yang tidak diekstrak ke matriks inti.
2. **Akses Ringkasan Terverifikasi vs Lampiran Numerik Penuh**: Untuk beberapa artikel *Open Access*, ringkasan terverifikasi dari repositori ilmiah resmi (PubMed/PMC, PLOS, MDPI, AIMS, WHO, CDC) telah mengonfirmasi struktur kompartemen, metode estimasi, dan temuan utama, namun seluruh tabel parameter minor di lampiran (*supplementary tables*) tidak selalu terekstrak penuh — pada `literature_matrix.csv`, keterbatasan ini dicatat secara jujur tanpa ada satu pun nilai numerik yang direka-reka.
3. **Bias Sumber Awal Scopus (2020–2026)**: Meskipun telah dimitigasi dengan 12 sumber suplementer (`DEC-001`), literatur berbahasa Indonesia yang hanya terbit di repositori kampus non-indeks tidak tercakup menyeluruh.
4. **Ketidakpastian Keselarasan Data Sebelum Stage 2**: Kesesuaian akhir struktur model (SIR vs SEIR vs $SV_1V_2EIR$) dan kandidat pertanyaan penelitian (`RQ-1` s.d. `RQ-4`) **belum dapat dikunci** sebelum **Stage 2 — Data Audit** memeriksa isi, satuan, rentang tahun, dan resolusi geografis dataset pada `00_SOURCE_DATA/`.

---

## 7. Research Decisions Required

Peneliti dimohon meninjau hasil Stage 1B dan memberikan arahan/persetujuan atas poin berikut:
1. **Persetujuan Kelengkapan Stage 1B**: Apakah matriks literatur 40 studi (`01_LITERATURE_REVIEW/literature_matrix.csv`), log seleksi 236 catatan (`01_LITERATURE_REVIEW/screening_log.csv`), sintesis perbandingan model & parameter, serta identifikasi 5 *research gaps* sudah memadai?
2. **Arah Kandidat Pertanyaan Penelitian (`RQ-1` – `RQ-4`)**: Apakah keempat kandidat pertanyaan penelitian di Bagian 4.7 dapat ditetapkan sebagai **kerangka kerja sementara** yang kelayakannya akan diuji ulang secara ketat terhadap ketersediaan data pada Stage 2?
3. **Konfirmasi Membuka Stage 2 — Data Audit**: Apabila Stage 1B disetujui (`APPROVE`), sistem hanya akan membuka izin **Stage 2 — Data Audit** (termasuk evaluasi relevansi `00_SOURCE_DATA/360_Indonesia` dan seluruh berkas di `measles_cases/`, `population/`, dan `immunization/` tanpa memodifikasi berkas asli), sambil menjaga Stage 3–8 tetap `LOCKED`.

---

## 8. Files Created or Modified

| Status | Jalur Berkas | Keterangan |
| :--- | :--- | :--- |
| **Dibuat** | `01_LITERATURE_REVIEW/screening_log.csv` | Log seleksi lengkap 236 rekaman (224 lokal Scopus + 12 suplementer) beserta alasan inklusi/eksklusi PRISMA-ScR. |
| **Dibuat** | `01_LITERATURE_REVIEW/literature_matrix.csv` | Matriks literatur terstruktur 18 kolom baku berisi 40 artikel inti *peer-reviewed* terverifikasi (`LIT-001` s.d. `LIT-040`). |
| **Dibuat** | `01_LITERATURE_REVIEW/stage_1_report.md` | Laporan lengkap Stage 1B dalam format 10 bagian baku (`AGENTS.md` Bagian 6). |
| **Dimodifikasi** | `research_config.yaml` | Memperbarui `workflow.current_stage` ke `"STAGE_1B_FULL_LITERATURE_REVIEW"`, `current_approval_status` ke `"PENDING APPROVAL"`, `next_unlocked_stage` ke `null`, dan `stage_1b_full_literature_review.status` ke `"PENDING APPROVAL"`. Stage 2–8 tetap `LOCKED`. |
| **Dimodifikasi** | `09_RESEARCH_LOG/progress.md` | Mencatat penyelesaian Stage 1B dengan status `PENDING APPROVAL` dan menautkan laporan `01_LITERATURE_REVIEW/stage_1_report.md`. |
| **Tidak Dimodifikasi** | `00_SOURCE_DATA/*` | Seluruh berkas asli (224 entri `.bibtex`, 5 PDF kasus, 2 berkas imunisasi, 10 CSV populasi, 168 berkas `360_Indonesia`) tetap utuh 100%. |

---

## 9. Recommendation for Next Stage

Apabila laporan Stage 1B ini disetujui (`APPROVE`), tahap berikutnya yang direkomendasikan adalah **STAGE 2 — DATA AUDIT** (`02_DATA_AUDIT/`) untuk:
1. Menginventarisasi secara mendalam seluruh berkas pada `00_SOURCE_DATA/measles_cases/` (5 PDF Profil Kesehatan Indonesia 2017–2021), `00_SOURCE_DATA/population/` (10 CSV populasi provinsi 2017–2026), `00_SOURCE_DATA/immunization/` (`BB4567B_ALL_LATEST.csv` dan `wuenic_idn.pdf`), serta menilai relevansi `00_SOURCE_DATA/360_Indonesia/`.
2. Memeriksa resolusi waktu (tahunan/bulanan/mingguan), resolusi geografis (nasional/provinsi), definisi kasus (suspek vs terkonfirmasi lab), nilai hilang, duplikat, dan kompatibilitas penggabungan antar-dataset.
3. Menyusun kamus data (*data dictionary*) dan laporan kualitas data sebelum mempertimbangkan ekstraksi dataset terproses ke `02_DATA_AUDIT/processed_data/`.

---

## 10. Approval Status

**APPROVED** *(Disetujui secara eksplisit oleh peneliti pada 2026-12-02)*

### Catatan Persetujuan & Cakupan Lanjutan
- Peneliti menyetujui hasil **Stage 1B — Full Literature Review** (`01_LITERATURE_REVIEW/stage_1_report.md`, `01_LITERATURE_REVIEW/literature_matrix.csv`, `01_LITERATURE_REVIEW/screening_log.csv`).
- **Keputusan ruang lingkup (`DEC-005`, `DEC-006`)**: Fokus wilayah utama studi ditetapkan pada tingkat **nasional Indonesia** berdasarkan inventaris data yang tersedia saat ini di `00_SOURCE_DATA/`.
- *(Persetujuan Stage 1B ini **hanya** membuka izin **Stage 2 — Data Audit**. Stage 3–8 tetap berstatus `LOCKED`.)*
