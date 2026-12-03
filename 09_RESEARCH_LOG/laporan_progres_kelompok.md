# Laporan Progres Penelitian Kelompok
## Pemodelan Matematika Transmisi Penyakit Campak (*Measles*) di Indonesia

**Fokus Wilayah**: Nasional Indonesia  
**Status Progres**: Selesai Tahap 1 (Tinjauan Pustaka Sistematis) & Tahap 2 (Pengumpulan dan Audit Kualitas Data) — Siap Memasuki Tahap 3 (Analisis Data Eksploratif)  
**Tanggal Penyusunan**: 2 Desember 2026  

---

## 1. Identitas Kelompok & Pembagian Tugas Umum (5 Anggota)

*(Catatan: Kelompok dapat menyesuaikan penempatan nama anggota pada kolom Nama Anggota sesuai pembagian kerja di lapangan.)*

| No. | Nama Anggota | Peran Umum | Ringkasan Tanggung Jawab dan Kontribusi |
| :---: | :--- | :--- | :--- |
| **1** | `[Nama Anggota 1]` | Koordinator Riset & Perumusan Metodologi | Mengoordinasikan alur kerja penelitian dari tahap perencanaan hingga pelaporan; menyusun protokol tinjauan pustaka dan kriteria seleksi studi; merumuskan pertanyaan penelitian; serta menjaga keselarasan jadwal dan standar integritas ilmiah kelompok. |
| **2** | `[Nama Anggota 2]` | Tinjauan Pustaka Epidemiologi & Konteks Indonesia | Mengumpulkan dan menyaring basis data literatur ilmiah terkait epidemiologi campak di Indonesia; menganalisis tren kasus nasional, cakupan imunisasi rutin MCV1/MCV2, risiko kejadian luar biasa (KLB), dan permasalahan kualitas surveilans lapangan. |
| **3** | `[Nama Anggota 3]` | Kajian Model Kompartemen & Parameter Biologis | Membandingkan kerangka model matematika epidemiologi (SIR, SEIR, dan model dua-dosis vaksinasi); mengekstrak parameter biologis standar campak (masa laten, masa infeksius, efikasi vaksin, dan $R_0$), metode estimasi parameter, serta strategi validasi/analisis sensitivitas. |
| **4** | `[Nama Anggota 4]` | Pengumpulan & Audit Data Surveilans dan Demografi | Mengumpulkan laporan resmi surveilans Kementerian Kesehatan RI (2017–2021) dan statistik kependudukan Badan Pusat Statistik (2017–2026); melakukan ekstraksi data bulanan, pengecekan definisi kasus, uji konsistensi penjumlahan, serta deteksi anomali denominator penduduk. |
| **5** | `[Nama Anggota 5]` | Audit Data Imunisasi, Integrasi Data, & Penyusunan Laporan | Mengumpulkan dan mengaudit data cakupan imunisasi nasional WHO/UNICEF (WUENIC) serta indikator pendukung kesehatan; membandingkan cakupan administratif terhadap estimasi survei; menilai kelayakan penggabungan seluruh dataset; serta menyusun laporan progres kelompok. |

---

## 2. Latar Belakang & Tujuan Studi

Campak merupakan penyakit menular berdaya tular sangat tinggi ($R_0$ klasik 12–18 pada populasi rentan penuh) yang memerlukan cakupan imunisasi dua dosis (MCV1 dan MCV2) minimal $\ge 95\%$ secara merata untuk memutus transmisi. Di Indonesia, gangguan layanan imunisasi selama pandemi COVID-19 menyebabkan penurunan cakupan imunisasi dan memicu risiko resurgensi KLB.

Penelitian ini bertujuan membangun model matematika kompartemen yang terkalibrasi secara empiris untuk memahami dinamika transmisi campak di tingkat **nasional Indonesia**, mengestimasi angka reproduksi kontrol/efektif ($R_c$) dengan memperhitungkan ketidakpastian pelaporan (*under-reporting*), serta mengevaluasi sensitivitas skenario peningkatan cakupan imunisasi MCV1 dan MCV2.

---

## 3. Capaian Progres Tahap 1: Tinjauan Pustaka Sistematis

### 3.1 Cakupan Penyaringan Literatur
Kelompok telah menyusun protokol tinjauan pustaka beradaptasi kerangka **PRISMA-ScR** dan menyaring **236 rekaman pustaka** yang berasal dari 224 entri terindeks Scopus (2020–2026; 203 artikel unik setelah deduplikasi) ditambah 12 sumber suplementer terarah (6 literatur fondasi biologis/teoretis pra-2020, 2 rujukan metodologi estimasi dan identifiabilitas model, 2 studi pemodelan Indonesia terbaru, serta 2 dokumen teknis resmi WHO/WUENIC). Dari seleksi teks penuh *Open Access* yang terverifikasi, sebanyak **40 artikel inti *peer-reviewed*** berhasil diekstrak ke dalam matriks kajian 18 kolom.

### 3.2 Ringkasan Temuan Pustaka Utama
1. **Keselarasan Biologis Model Kompartemen**: Model **SEIR** (dan perluasan dua-dosis **$SV_1V_2EIR$**) lebih tepat secara biologis dibandingkan SIR murni karena masa laten campak (**~8–10 hari**) hampir sama panjangnya dengan masa infeksiusnya (**~8 hari**), serta karena jadwal imunisasi Indonesia memberikan MCV1 pada usia 9 bulan (efikasi lapangan rata-rata **~84%** akibat interferensi antibodi maternal) sehingga dosis kedua MCV2 (efikasi gabungan **~94–95%**) berperan menentukan dalam mencapai kekebalan kelompok.
2. **Prinsip Parsimoni & Model Observasi**: Literatur metodologi menegaskan agar kalibrasi **tidak** dilakukan pada kurva kumulatif dan **tidak** menyamakan kasus terlapor secara langsung dengan kompartemen infeksius aktif $I(t)$. Kasus terlapor pada interval waktu $[t_{k-1}, t_k]$ perlu dimodelkan melalui fraksi pelaporan $\rho \in (0, 1]$ terhadap fluks kejadian baru, disertai penjangkaran parameter biologis mapan agar model tetap teridentifikasi secara praktis (*practically identifiable*).
3. **Lima Kesenjangan Riset (*Research Gaps*) di Indonesia**:
   - Dominasi studi pada skala satu kota/kabupaten (terutama DKI Jakarta) atau simulasi teoretis tanpa kalibrasi data nasional.
   - Minimnya model kompartemen Indonesia yang memisahkan proses observasi/pelaporan ($\rho$) dan risiko kontaminasi rubela pada kasus suspek.
   - Jarangnya perbandingan kuantitatif formal antara struktur SIR, SEIR, dan model dua-dosis pada dataset Indonesia yang sama.
   - Terbatasnya evaluasi *practical identifiability* dan interval ketidakpastian parameter/estimasi $R_c$.
   - Belum terintegrasinya kesenjangan cakupan MCV1–MCV2 pasca-pandemi ke dalam analisis sensitivitas global dan skenario eliminasi nasional.

### 3.3 Kandidat Pertanyaan Penelitian (*Research Questions*)
1. **RQ-1**: Bagaimana pola temporal kasus suspek campak terlapor, laju insidensi terstandar populasi, karakteristik umur/vaksinasi, serta kesenjangan cakupan MCV1 dan MCV2 di tingkat nasional Indonesia?
2. **RQ-2**: Di antara kerangka SIR dasar, SEIR dasar, dan SEIR dengan vaksinasi dua dosis (MCV1/MCV2), struktur model manakah yang paling parsimoni, konsisten secara biologis, dan teridentifikasi secara praktis terhadap data Indonesia?
3. **RQ-3**: Berapakah estimasi laju transmisi dan angka reproduksi kontrol ($R_c$) di Indonesia ketika model kompartemen dihubungkan ke kasus terlapor melalui fraksi pelaporan ($\rho$), serta seberapa besar ketidakpastian estimasi tersebut?
4. **RQ-4**: Parameter epidemiologis dan imunisasi manakah yang paling dominan memengaruhi $R_c$ dan beban kasus melalui analisis sensitivitas lokal dan global, serta seberapa besar peningkatan cakupan MCV1/MCV2 yang diperlukan untuk menekan $R_c < 1$?

---

## 4. Capaian Progres Tahap 2: Pengumpulan dan Audit Kualitas Data

Kelompok telah menyelesaikan inventarisasi, ekstraksi terstruktur, penyusunan kamus data (132 variabel), dan uji konsistensi silang terhadap empat kelompok sumber data resmi.

### 4.1 Inventarisasi Sumber Data yang Diaudit
1. **Data Kasus & Imunisasi Rutin Nasional (Kementerian Kesehatan RI, 2017–2021)**: 5 dokumen *Profil Kesehatan Indonesia* (tahun 2017–2021) meliputi tabel kasus bulanan, ringkasan tahunan PD3I, distribusi umur & status vaksinasi suspek, data KLB & konfirmasi laboratorium, serta cakupan imunisasi rutin bayi (MCV1), baduta (MCV2), dan anak sekolah (BIAS Kelas 1).
2. **Data Estimasi Cakupan Imunisasi Global (WHO/UNICEF, 2000–2025)**: Laporan *WUENIC 2025 revision* untuk Indonesia (MCV1, RCV1, dan MCV2 tahun 2014–2025 beserta rincian survei Riskesdas/SDKI/Susenas) dan dataset global Data360 untuk indikator MCV2 (2000–2024).
3. **Data Kependudukan (Badan Pusat Statistik, 2017–2026)**: 10 berkas tahunan jumlah penduduk, laju pertumbuhan, kepadatan, dan rasio jenis kelamin di tingkat provinsi dan nasional Indonesia.
4. **Arsip Indikator Kesehatan Tambahan (36 indikator SDG/WHO untuk Indonesia)**: Telah diaudit relevansinya; 35 indikator merupakan konteks non-campak (28 di luar cakupan seperti penyakit tidak menular/lingkungan dan 7 indikator latar belakang sistem kesehatan/gizi/mortalitas balita), sedangkan 1 indikator (`DTP3` tahun 2000–2024) relevan sebagai pembanding tren layanan imunisasi rutin selama pandemi.

### 4.2 Temuan Positif untuk Pemodelan
- **Tersedia 60 Titik Data Bulanan Penuh (Januari 2017 – Desember 2021)**: Ekstraksi lampiran *Profil Kesehatan Indonesia* berhasil memperoleh deret waktu kasus suspek campak **bulanan** yang utuh (0 nilai hilang) dengan total tahunan nasional: **15.104 kasus (2017)**, **8.429 (2018)**, **8.819 (2019)**, **3.382 (2020)**, dan **2.931 (2021)**. Penemuan resolusi bulanan ini memungkinkan kalibrasi model dinamis secara jauh lebih tajam dibanding data tahunan.
- **Konsistensi Internal Penjumlahan Bulanan**: Seluruh 60 bulan nasional dan 34 provinsi pada tabel bulanan menunjukkan selisih nol terhadap total tahunan masing-masing tabel.
- **Konsistensi Seri Imunisasi WHO/UNICEF**: Data MCV2 pada dataset global Data360 (2014–2024) cocok 100% dengan seri estimasi WUENIC.

### 4.3 Temuan Kritis Kualitas Data & Batasan yang Teridentifikasi
1. **Definisi Kasus Berupa "Suspek Campak" (*Suspected Measles*)**: Data bulanan mencatat kasus klinis suspek campak, bukan kasus terkonfirmasi IgM campak. Pada sampel KLB yang diuji serum, proporsi kasus positif rubela sangat besar — bahkan pada tahun **2021**, dari 73 sampel serum KLB hanya **4 positif campak** (+6 gabungan) sementara **58 kasus (79,5%) positif rubela**. Hal ini wajib diatasi melalui parameter pelaporan/proporsi positif pada model observasi.
2. **Patahan Struktural Pandemi COVID-19 (April 2020 – September 2021)**: Kasus suspek bulanan turun drastis dari **650 kasus (Maret 2020)** menjadi **168 kasus (April 2020)** dan **94 kasus (Mei 2020)** karena pengalihan tenaga surveilans ke COVID-19, sebelum kembali melonjak tajam pada kuartal IV 2021 (**450 $\to$ 610 $\to$ 695 kasus** di Okt–Des 2021).
3. **Bias Cakupan Administratif vs Estimasi WUENIC**: Cakupan administratif Kemenkes secara konsisten lebih tinggi daripada estimasi WUENIC yang terkalibrasi survei — misalnya pada tahun **2021**, MCV1 administratif tercatat **87,0%** sementara estimasi WUENIC hanya **72%** (selisih 15 poin persentase), dan MCV2 tercatat **58,5%** vs **53%** (WUENIC). Selain itu, kampanye imunisasi MR massal tahun 2017–2018 tidak tercatat dalam cakupan rutin WUENIC sehingga perlu dimodelkan secara terpisah.
4. **Inkonsistensi Minor & Kesalahan Ketik di Dokumen Publikasi Resmi**:
   - Revisi retrospektif kasus 2020 (*Profil 2020*: 3.382 kasus; narasi *Profil 2021*: 3.434 kasus).
   - Ketidaksesuaian *Incidence Rate* (IR) tahun 2021 pada narasi *Profil 2021* (tertulis `0,48` per 100.000, sementara penghitungan ulang atas `2.931 / 272.682.500` penduduk menghasilkan **`1,075` per 100.000**; sel tabel lampiran 2021 dibiarkan kosong).
   - Tertukarnya baris angka kasus tahun 2018 antara Provinsi Bali (480) dan Kalimantan Selatan (251) pada lampiran bulanan dibandingkan tabel tahunan & narasi KLB (tidak memengaruhi total nasional 8.429).
   - Pergantian basis proyeksi penduduk BPS pada tahun 2020 (dari SUPAS 2015 ke Sensus Penduduk 2020) yang menggeser angka beberapa provinsi secara tajam, namun hanya mengubah total nasional sebesar `+0,79%`.
5. **Keterbatasan Jendela Waktu Kasus (2017–2021)**: Data kasus surveilans berhenti pada Desember 2021, sedangkan data cakupan imunisasi tersedia hingga 2025 (MCV1: 85%, MCV2: 78%) dan demografi hingga 2026. Dengan demikian, kalibrasi model dibatasi pada periode **2017–2021 (60 bulan)**, sedangkan data 2022–2026 dimanfaatkan untuk simulasi skenario proyeksi risiko resurgensi.

---

## 5. Rencana Tahap Penelitian Berikutnya

Setelah evaluasi Tahap 2 diselesaikan, rencana kerja kelompok secara bertahap meliputi:
1. **Tahap 3 — Analisis Data Eksploratif (EDA)**: Visualisasi deret waktu 60 bulan (pra-pandemi vs disrupsi COVID-19), pola musiman, distribusi kelompok umur dan status vaksinasi suspek, serta pemetaan kesenjangan cakupan MCV1–MCV2 terhadap ambang eliminasi $\ge 95\%$.
2. **Tahap 4 — Pengembangan Model Matematis**: Perumusan sistem persamaan diferensial (SIR pembanding, SEIR dasar, dan SEIR dua-dosis $SV_1V_2EIR$ dengan efek kampanye MR serta model observasi insidensi $\rho$), penurunan analitik $R_0/R_c$, dan verifikasi konsistensi dimensi.
3. **Tahap 5 — Implementasi Komputasional & Estimasi Parameter**: Simulasi numerik dan kalibrasi parameter pada data bulanan 2017–2021 menggunakan metode *likelihood* data cacahan / *Bayesian* atau *bootstrap* parametrik dengan menjaga identifiabilitas praktis.
4. **Tahap 6 — Validasi Model & Analisis Sensitivitas**: Evaluasi metrik galat (*RMSE*, *MAE*, *AIC/BIC*), diagnosis residual, analisis sensitivitas lokal dan global (*LHS-PRCC*), serta simulasi skenario intervensi imunisasi MCV1/MCV2 hingga 2025/2026.
5. **Tahap 7 — Pembahasan & Penyusunan Naskah Akhir**: Interpretasi epidemiologis, evaluasi keterbatasan studi, serta finalisasi laporan/manuskrip penelitian.
