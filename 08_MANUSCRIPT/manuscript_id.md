# Pemodelan Matematis Dinamika Transmisi Campak dan Kesenjangan Cakupan Vaksinasi di Indonesia: Analisis Kompartemen dengan *Seasonal Forcing* dan Ketidakpastian Observasi

## Abstrak

**Latar Belakang:** Campak masih bersifat endemik di Indonesia, didorong oleh celah imunitas sub-nasional yang persisten serta cakupan dua dosis vaksin campak (*measles-containing vaccine*, MCV1 dan MCV2) yang belum optimal. Studi pemodelan matematis terdahulu di Indonesia umumnya berfokus pada satu kota/kabupaten atau mengabaikan model observasi eksplisit untuk menangani *under-reporting* surveilans dan misklasifikasi kasus suspek klinis.

**Metode:** Kami menyusun dan mengaudit deret waktu surveilans provinsi bulanan untuk kasus suspek campak (Januari 2017–Desember 2021; total 38.665 kasus di 34 provinsi) dari laporan resmi *Profil Kesehatan Indonesia* Kementerian Kesehatan RI, yang ditautkan dengan denominator populasi BPS dan estimasi cakupan MCV1/MCV2 WHO/UNICEF (WUENIC, revisi 2025). Karena pengalihan surveilans COVID-19 menyebabkan penurunan artifisial sebesar 79,86% pada kasus terlapor sejak April 2020, kalibrasi parameter dibatasi pada rezim pra-pandemi 39 bulan (Januari 2017–Maret 2020), dengan menyensor artefak pemotongan kanan Desember 2018 ($n = 16$). Kami membandingkan tiga model kompartemen bertingkat dengan *seasonal forcing*—SIR (`M1`), SEIR (`M2`), dan model dua-dosis $SV_1V_2EIR$ (`M3`)—yang dipadukan dengan model observasi insidensi bulanan *Negative Binomial* ($\rho, \kappa$) melalui estimasi *maximum likelihood* *multi-start*. Kinerja di luar sampel dievaluasi dengan validasi *temporal holdout*, ketidakpastian parameter dengan *parametric bootstrap* ($n = 40$), serta sensitivitas dengan indeks ternormalisasi lokal dan *Latin Hypercube Sampling–Partial Rank Correlation Coefficients* (LHS-PRCC, $n = 1.000$).

**Hasil:** Model SIR musiman (`M1`) meraih nilai AIC terendah (550,97 dibanding 551,31 untuk `M2` dan 551,14 untuk `M3`) serta konvergensi numerik penuh. Pada tingkat nasional, `M1` menghasilkan angka reproduksi dasar intrinsik $R_0 = 10{,}34$ (95% CI *bootstrap*: 8,05–13,09), angka reproduksi kontrol $R_c = 1{,}91$ (95% CI: 1,49–2,42), dan pengali observasi efektif $\rho = 0{,}143$ (95% CI: 0,110–0,179). Validasi *temporal holdout* (latih 2017–2018; uji Januari 2019–Maret 2020) mencapai cakupan empiris 93,33% pada interval prediksi 95% *Negative Binomial* (RMSE = 249,48, sMAPE = 33,11%). Pada tiga provinsi kontras yang konsisten melapor, $R_c$ tetap berada di atas 1 (Aceh: 2,55; DI Yogyakarta: 2,42; DKI Jakarta: 2,33), meskipun $\rho$ bervariasi lebar (0,033–0,818). Analisis global LHS-PRCC mengidentifikasi cakupan MCV1 ($\text{PRCC} = -0{,}959$) dan laju transmisi $\beta_0$ ($\text{PRCC} = +0{,}914$) sebagai penentu paling dominan bagi $R_c$, diikuti laju pemulihan $\gamma$ ($-0{,}860$), efikasi MCV2 ($-0{,}699$), dan cakupan MCV2 ($-0{,}619$). Proyeksi cakupan WUENIC 2017–2025 terhadap $R_c$ menunjukkan bahwa penurunan imunisasi masa pandemi (2020–2021) mendorong $R_c$ melonjak ke 3,11–3,53, sementara pemulihan parsial hingga 2025 (MCV1 85%, MCV2 78%) masih menyisakan $R_c \approx 2{,}14 > 1$.

**Simpulan:** Transmisi campak pra-pandemi di Indonesia berlangsung persisten di atas ambang eliminasi ($R_c > 1$), tersamarkan oleh *under-reporting* surveilans dan misklasifikasi klinis yang signifikan. Penurunan $R_c < 1$ menuntut pemulihan cakupan MCV1 dan MCV2 secara berkelanjutan dan merata menuju target WHO $\ge 95\%$ disertai penguatan surveilans berbasis konfirmasi laboratorium.

**Kata Kunci:** Campak; Pemodelan matematis; SIR musiman; Angka reproduksi kontrol; Cakupan vaksinasi; Indonesia; Negative Binomial; Identifiabilitas praktis.

---

## 1. Pendahuluan

Campak merupakan salah satu penyakit virus yang paling menular namun dapat dicegah dengan imunisasi, dengan angka reproduksi dasar intrinsik ($R_0$) yang tinggi sehingga memerlukan imunitas populasi $\ge 95\%$ melalui dua dosis vaksin campak (MCV1 dan MCV2) untuk memutus transmisi endemik [16, 17, 26]. Di Indonesia, MCV1 rutin diberikan pada usia 9 bulan—usia ketika interferensi antibodi maternal membatasi efektivitas lapangan vaksin hingga sekitar 84%—sehingga dosis kedua (MCV2 pada usia 18–24 bulan dengan efektivitas dua-dosis $\approx 94{,}1\%$) menjadi krusial untuk mencapai kekebalan kelompok [20, 26].

Kajian epidemiologis mutakhir mendokumentasikan tantangan persisten dalam jalur eliminasi campak Indonesia, termasuk disparitas imunisasi antar-daerah, *dropout* MCV1–MCV2, keraguan vaksin, serta lonjakan kasus pasca-pandemi pada tahun 2022 akibat disrupsi COVID-19 [4, 7, 8]. Di sisi lain, evaluasi surveilans nasional menunjukkan bahwa pelaporan rutin mencatat kasus *suspek* klinis (demam dan ruam) alih-alih infeksi terkonfirmasi laboratorium, dengan proporsi pengujian laboratorium yang rendah (16%–37%), ko-sirkulasi rubela yang tinggi, serta lemahnya pelaporan dari fasilitas kesehatan swasta [5, 6].

Model kompartemen matematis telah diterapkan untuk campak di Indonesia [1–3, 25], namun masih terdapat empat kesenjangan metodologis: (i) studi terkalibrasi sebelumnya berfokus pada satu kota/kabupaten (mis. Jakarta atau Sidoarjo) dibanding dinamika nasional yang dikontekstualisasikan lintas provinsi; (ii) sebagian besar studi ODE Indonesia menyamakan kasus terlapor langsung dengan prevalensi infeksius aktif $I(t)$ atau mencocokkan kurva kumulatif, yang terbukti membiaskan parameter dan menghasilkan interval kepercayaan semu [23]; (iii) belum tersedia seleksi model formal yang membandingkan struktur SIR, SEIR, dan $SV_1V_2EIR$ pada data surveilans Indonesia yang sama; serta (iv) ketidakpastian parameter dan identifiabilitas praktis [24] jarang dikuantifikasi.

Untuk menjawab kesenjangan tersebut, kami mengaudit dan menganalisis 60 bulan data surveilans suspek campak provinsi (2017–2021) bersama data populasi BPS dan estimasi imunisasi WUENIC revisi 2025, lalu mengkalibrasi model kompartemen dengan *seasonal forcing* dan proses observasi insidensi *Negative Binomial*.

---

## 2. Metode

### 2.1 Sumber Data dan Audit Kualitas

Jumlah kasus suspek campak bulanan per provinsi dan cakupan administratif MCV1/MCV2 provinsi tahun 2017–2021 (60 bulan berturut-turut di 34 provinsi) diekstrak dari Lampiran resmi *Profil Kesehatan Indonesia* (2017–2021) Kementerian Kesehatan RI [28], dengan verifikasi silang 100% terhadap total baris provinsi dan kolom nasional. Denominator populasi provinsi dan nasional (2017–2026) diperoleh dari Badan Pusat Statistik (BPS) [29]. Estimasi cakupan MCV1 dan MCV2 nasional terkalibrasi (2014–2025) diambil dari revisi WHO/UNICEF WUENIC 2025 [27].

Audit data mengungkap tiga karakteristik kritis surveilans: (1) seluruh tabel bulanan merekam kasus *suspek* klinis, dengan proporsi positif IgM campak pada sampel KLB menurun dari 55,7% (2017) menjadi 29,3% (2019) dan 5,5% (2021, ketika 79,5% sampel KLB positif rubela); (2) Desember 2018 ($n = 16$) merupakan artefak pemotongan kanan pelaporan akibat tanggal tarik data terlalu dini (10 Januari 2019); dan (3) kasus suspek turun 79,86% sejak April 2020 akibat pengalihan tenaga surveilans ke COVID-19. Oleh karena itu, kalibrasi model dinamik dibatasi pada jendela pra-pandemi 39 bulan (Januari 2017–Maret 2020), dengan menyensor Desember 2018 dalam fungsi *likelihood* ($n_{\text{obs}} = 38$).

### 2.2 Model Matematis dan *Next-Generation Matrix*

Kami merumuskan tiga model deterministik berwaktu kontinu yang tersarang (satuan waktu: hari, $t$) dengan *seasonal forcing* kosinus tahunan $\beta(t) = \beta_0 [1 + \beta_1 \cos(\omega(t - \phi))]$, di mana $\omega = 2\pi / 365{,}25\ \text{rad/hari}$, dan laju pergantian demografis $\Lambda = \mu N_0$ ($\mu = 1 / (71{,}5 \times 365{,}25)\ \text{hari}^{-1}$).

Pada model dua-dosis $SV_1V_2EIR$ (`M3`), rekrutmen kohort dibagi menjadi rentan tanpa vaksin $S$ ($1 - p_1$), penerima MCV1 saja $V_1$ ($p_1 - p_2$, kerentanan sisa $1 - \varepsilon_1$), dan penerima dua dosis MCV2 $V_2$ ($p_2$, kerentanan sisa $1 - \varepsilon_2$), dengan laju progresi laten $\sigma = 1/9\ \text{hari}^{-1}$ [18, 19] dan laju pemulihan $\gamma = 1/8\ \text{hari}^{-1}$ [19]. Penyederhanaan $V_1, V_2$ melalui imunisasi efektif $p_{\text{eff}} = \varepsilon_1 p_1 + (\varepsilon_2 - \varepsilon_1)p_2$ menghasilkan model SEIR musiman (`M2`), dan peniadaan kompartemen $E$ menghasilkan model SIR musiman (`M1`):
$$\frac{dS}{dt} = \mu N_0 (1 - p_{\text{eff}}) - \beta(t)\frac{S I}{N_0} - \mu S, \qquad \frac{dI}{dt} = \beta(t)\frac{S I}{N_0} - (\gamma + \mu)I, \qquad \frac{dR}{dt} = \mu N_0 p_{\text{eff}} + \gamma I - \mu R$$
Melalui *Next-Generation Matrix* pada *Disease-Free Equilibrium* otonom ($\bar{\beta} = \beta_0$), angka reproduksi intrinsik dan kontrol dirumuskan sebagai:
$$R_0^{\text{SIR}} = \frac{\beta_0}{\gamma + \mu}, \qquad R_c = R_0^{\text{SIR}}\Big[1 - \varepsilon_1 p_1 - (\varepsilon_2 - \varepsilon_1)p_2\Big]$$
(dengan $R_0^{\text{SEIR}} = \frac{\beta_0 \sigma}{(\sigma+\mu)(\gamma+\mu)}$ untuk `M2`/`M3`). Parameter biologis dan vaksin dijangkarkan dari literatur ($\varepsilon_1 = 0{,}840$, $\varepsilon_2 = 0{,}941$ [20]; rata-rata WUENIC nasional 2017–2019 $p_1 = 0{,}890$, $p_2 = 0{,}670$ [27]).

### 2.3 Model Observasi, Kalibrasi, Validasi, dan Analisis Sensitivitas

Ekspektasi kasus terlapor bulanan pada interval kalender $[t_{k-1}, t_k]$ dimodelkan sebagai $\mu_{\text{obs}}(t_k) = \rho \int_{t_{k-1}}^{t_k} \text{insidensi}(t)\,dt$, dengan $\rho \in (0, 1]$ sebagai pengali pelaporan-suspek efektif, yang dipadukan dengan *likelihood* cacahan *Negative Binomial* $C_{\text{obs}}(t_k) \sim \text{NegBin}(\mu_{\text{obs}}(t_k), \kappa)$. Tujuh parameter bebas $(\beta_0, \beta_1, \phi, \rho, \kappa, I(0), s_{\text{init\_mult}})$ diestimasi melalui optimasi *multi-start* `L-BFGS-B`, lalu model dibandingkan dengan AIC dan BIC.

Untuk model utama terpilih (`M1`), kami melaksanakan: (i) kalibrasi sensitivitas sub-nasional pada tiga provinsi kontras yang konsisten melapor (Aceh, DI Yogyakarta, DKI Jakarta); (ii) validasi *temporal holdout* (latih: Januari 2017–Desember 2018; uji: Januari 2019–Maret 2020) menggunakan RMSE, MAE, sMAPE, dan cakupan interval prediksi (PI) 95%; (iii) diagnosis residual Pearson (ACF lag-1 dan uji Ljung-Box); (iv) uji sensitivitas penyensoran Desember 2018; (v) *parametric bootstrap* ($n = 40$) untuk interval kepercayaan 95% dan kolinearitas parameter; serta (vi) indeks sensitivitas lokal ternormalisasi, LHS-PRCC global ($n = 1.000$), dan proyeksi $R_c$ pada cakupan WUENIC 2017–2025.

---

## 3. Hasil

### 3.1 Pola Epidemiologis dan Kesenjangan Imunisasi

Sepanjang Januari 2017 hingga Desember 2021, tercatat 38.665 kasus suspek campak secara nasional. Insidensi bulanan pra-COVID rata-rata mencapai 915,21 kasus/bulan (tanpa artefak Desember 2018), memuncak pada Januari–April (indeks musiman 1,24–1,59) dan mencapai lembah pada Juni (0,63), sebelum anjlok 79,86% menjadi 184,33 kasus/bulan selama April 2020–Desember 2021 (**Gambar 1**). Standardisasi populasi mengungkap beban per kapita tertinggi di DI Yogyakarta (rata-rata IR 21,34/100.000), Aceh (13,23/100.000), dan Kalimantan Utara (10,03/100.000) (**Gambar 2**). Secara nasional, cakupan WUENIC MCV1 (72%–92%) dan MCV2 (53%–82%) selalu berada di bawah ambang 95% WHO sepanjang 2014–2025, dengan rata-rata kesenjangan *dropout* MCV1–MCV2 sebesar 20,2 poin persentase pada 2017–2021 (**Gambar 3**).

![Deret waktu nasional kasus suspek campak bulanan](figures/fig1_national_monthly_timeseries.png)
*Gambar 1. Deret waktu nasional kasus suspek campak bulanan di Indonesia (Januari 2017–Desember 2021), menyoroti artefak pemotongan Desember 2018 dan disrupsi surveilans COVID-19.*

![Peta panas laju insidensi provinsi](figures/fig2_provincial_ir_heatmap.png)
*Gambar 2. Laju insidensi (IR) suspek campak terstandar populasi (per 100.000 penduduk) di 34 provinsi Indonesia, 2017–2021.*

![Cakupan nasional WUENIC vs administratif MCV1 dan MCV2](figures/fig3_mcv1_mcv2_national_wuenic.png)
*Gambar 3. Cakupan MCV1 dan MCV2 nasional di Indonesia (2014–2025): estimasi WHO/UNICEF WUENIC revisi 2025 dibandingkan laporan administratif.*

### 3.2 Perbandingan Model dan Estimasi Parameter

| Model / Cakupan | Konvergen | Log-Lik | AIC | BIC | RMSE | $\rho$ | $R_0$ Intrinsik | $R_c$ Kontrol |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`M1`: Seasonal SIR (Nasional)** | **Ya** | **-268,49** | **550,97** | **562,43** | **240,96** | **0,143** | **10,34** | **1,91** |
| `M2`: Seasonal SEIR (Nasional) | Tidak* | -268,65 | 551,31 | 562,77 | 243,78 | 0,199 | 13,01 | 2,40 |
| `M3`: Seasonal $SV_1V_2EIR$ (Nasional) | Tidak* | -268,57 | 551,14 | 562,61 | 248,82 | 0,585 | 12,97 | 2,40 |
| `M1`: Aceh ($p_1=0{,}603, p_2=0{,}219$) | Ya | -202,37 | 418,73 | 430,19 | 48,95 | 0,033 | 5,41 | 2,55 |
| `M1`: DI Yogyakarta ($p_1=0{,}828, p_2=0{,}740$) | Tidak* | -192,41 | 398,82 | 410,29 | 33,50 | 0,693 | 10,53 | 2,42 |
| `M1`: DKI Jakarta ($p_1=0{,}990, p_2=0{,}947$) | Tidak* | -205,33 | 424,66 | 436,13 | 43,50 | 0,818 | 31,99** | 2,33 |

*\*Mencapai batas iterasi/batas domain optimasi. \*\*Nilai $R_0$ membesar akibat cakupan administratif mendekati 100% yang memperkecil $S_{\text{eff}}$.*

`M1` meraih nilai AIC dan BIC terendah ($\Delta\text{AIC} < 0{,}35$) serta konvergensi penuh (**Gambar 4**). Di seluruh cakupan analisis, $R_c$ konsisten berada di atas 1 (`1,91` nasional; `2,33–2,55` provinsi).

![Kalibrasi nasional model M1, M2, M3](figures/fig4_national_model_fit.png)
*Gambar 4. Kalibrasi model `M1` (Seasonal SIR, utama) serta pembanding `M2`/`M3` terhadap kasus suspek campak bulanan nasional pra-COVID (Januari 2017–Maret 2020).*

### 3.3 Validasi, Ketidakpastian *Bootstrap*, dan Analisis Sensitivitas

Pada validasi *temporal holdout*, `M1` yang dilatih pada 2017–2018 ($R_c = 1{,}79$) memprediksi Januari 2019–Maret 2020 dengan RMSE = 249,48, MAE = 219,59, sMAPE = 33,11%, dan **cakupan 93,33% pada 95% PI *Negative Binomial*** (**Gambar 5**). Residual Pearson tidak menunjukkan autokorelasi lag-1 yang signifikan ($\text{ACF}_1 = 0{,}193$, Ljung-Box $p = 0{,}231$), meskipun autokorelasi lag menengah masih tersisa ($p = 0{,}010$ pada lag 3). Memasukkan artefak Desember 2018 tanpa penyensoran menurunkan parameter dispersi hingga setengahnya ($\kappa: 8{,}48 \to 4{,}19$) sementara $R_c$ tetap stabil (`1,91` vs. `1,99`).

*Parametric bootstrap* ($n = 40$) menghasilkan rentang ketidakpastian yang ketat untuk $R_c = 1{,}92$ (95% CI: 1,49–2,42), $R_0 = 10{,}41$ (95% CI: 8,05–13,09), dan $\rho = 0{,}141$ (95% CI: 0,110–0,179). Analisis LHS-PRCC global ($n = 1.000$) menempatkan cakupan MCV1 $p_1$ ($\text{PRCC} = -0{,}959$) dan $\beta_0$ ($\text{PRCC} = +0{,}914$) sebagai penentu terkuat $R_c$, diikuti $\gamma$ ($-0{,}860$), $\varepsilon_2$ ($-0{,}699$), dan cakupan MCV2 $p_2$ ($-0{,}619$) (**Gambar 6**). Proyeksi cakupan WUENIC 2017–2025 menunjukkan $R_c$ melonjak hingga `3,11` (2020) dan `3,53` (2021) selama penurunan imunisasi pandemi, dan tetap berada pada `2,10–2,14` pada 2024–2025.

![Validasi temporal holdout dan residual Pearson](figures/fig5_holdout_and_residuals.png)
*Gambar 5. Prediksi out-of-sample temporal holdout dengan interval prediksi 95% Negative Binomial (kiri) dan diagnosis residual Pearson (kanan).*

![Sensitivitas LHS-PRCC dan kontur ambang Rc](figures/fig6_sensitivity_and_wuenic_rc.png)
*Gambar 6. Diagram tornado sensitivitas global LHS-PRCC terhadap $R_c$ (kiri) dan kontur ambang $R_c < 1$ beserta lintasan WUENIC Indonesia 2017–2025 (kanan).*

---

## 4. Pembahasan

Temuan kami membuktikan bahwa transmisi campak di Indonesia bertahan secara persisten di atas ambang epidemi ($R_c \approx 1{,}91$; 95% CI: 1,49–2,42) sebelum pandemi COVID-19, meskipun cakupan administratif nominal sering melampaui 90%. Estimasi $R_0$ intrinsik sebesar `10,34` (95% CI: 8,05–13,09) selaras dengan estimasi empiris LMIC berbasis seroprevalensi [15, 17] dan sedikit di bawah estimasi SEIR (`~13,0`) karena peniadaan masa laten ~9 hari memperpendek waktu generasi.

Pengali observasi nasional yang rendah ($\rho \approx 0{,}143$) konsisten dengan bukti *under-reporting* dalam surveilans Indonesia, termasuk pelaporan faskes swasta yang belum lengkap dan rendahnya cakupan uji laboratorium [5, 6]. Karena data bulanan berupa kasus suspek klinis—dan proporsi positif rubela pada KLB meningkat dari 26,4% (2017) menjadi 79,5% (2021)—nilai $\rho$ merepresentasikan rasio neto antara *under-reporting* campak sejati dan misklasifikasi rubela. Hal ini juga menjelaskan ketiadaan korelasi ekologis negatif antara cakupan administratif provinsi dan IR suspek terlapor: provinsi berkapasitas surveilans kuat (DI Yogyakarta, DKI Jakarta) mencatat deteksi tinggi ($\rho = 0{,}69\text{–}0{,}82$), sedangkan Aceh memadukan cakupan imunisasi rendah akibat keraguan vaksin [8] dengan *under-reporting* berat ($\rho = 0{,}033$).

Akhirnya, lonjakan proyeksi $R_c$ hingga `3,53` pada 2021 akibat penurunan cakupan WUENIC memberikan penjelasan mekanistik atas resurgensi campak Indonesia tahun 2022 [4]. Karena LHS-PRCC menegaskan MCV1 dan MCV2 sebagai pengungkit utama, menutup kesenjangan *dropout* 20,2 poin persentase dan mencapai cakupan dua dosis $\ge 95\%$ secara merata di seluruh provinsi merupakan syarat mutlak untuk menekan $R_c < 1$.

### Keterbatasan

Keterbatasan utama meliputi penggunaan data suspek klinis alih-alih kasus terkonfirmasi IgM bulanan, asumsi pencampuran homogen tanpa struktur usia (yang tidak memisahkan kerentanan bayi usia <9 bulan [14]), autokorelasi residual lag menengah pada *seasonal forcing* satu harmonik, serta cakupan seri kasus terkalibrasi yang terbatas pada 2017–2021.

---

## 5. Simpulan

Model SIR musiman yang parsimoni dengan proses observasi *Negative Binomial* mampu merepresentasikan dinamika transmisi campak pra-pandemi di Indonesia ($R_c = 1{,}91$; 95% CI: 1,49–2,42) dengan cakupan 95% PI *out-of-sample* sebesar 93,3%. Celah imunitas persisten di bawah ambang dua dosis 95% mempertahankan $R_c > 1$, menegaskan urgensi penguatan cakupan MCV1/MCV2 sekaligus surveilans berbasis konfirmasi laboratorium.

---

## Ketersediaan Data

Dataset terproses yang telah teraudit dan skrip Python reprodusibel diarsipkan pada `02_DATA_AUDIT/processed_data/`, `03_EDA/`, `05_COMPUTATIONAL/`, dan `06_VALIDATION/` dalam repositori proyek, diekstrak secara *read-only* dari `00_SOURCE_DATA/`.

---

## Daftar Pustaka

*(Lihat [references.md](references/references.md) untuk daftar 29 pustaka terverifikasi lengkap.)*
