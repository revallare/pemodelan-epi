# Stage Report

**Tahap**: `STAGE 7 — DISCUSSION`  
**Proyek**: `MEASLES-MATHEMATICAL-MODELLING` — *Mathematical Modelling of Measles Transmission in Indonesia*  
**Tanggal**: 2026-12-22  
**Berkas Laporan**: `07_DISCUSSION/stage_7_report.md`

---

## 1. Objective

Menyintesis seluruh temuan empiris dan komputasional dari **Stage 1B–Stage 6** dalam konteks epidemiologi campak Indonesia (`DEC-014`) guna:
1. Menjawab secara terintegrasi keempat pertanyaan penelitian (`RQ-1` s.d. `RQ-4`).
2. Membandingkan estimasi $R_0$, $R_c$, $\rho$, dan dinamika cakupan MCV1/MCV2 dengan studi terdahulu di Indonesia dan negara berpenghasilan rendah-menengah (LMIC) yang terverifikasi pada Stage 1B.
3. Mengevaluasi secara kritis ketidakpastian, keterbatasan data/model, dan penjelasan alternatif (termasuk bias surveilans dan misklasifikasi rubela).
4. Merumuskan implikasi kesehatan masyarakat berbasis bukti tanpa melebih-lebihkan klaim kausal sebelum memasuki **Stage 8 — Manuscript Development**.

---

## 2. Materials and Sources

1. **Matriks Literatur Stage 1B** (`01_LITERATURE_REVIEW/stage_1_report.md` & `literature_matrix.csv`): `LIT-001`–`LIT-040` + WHO (2017) & Burton et al. (2009).
2. **Audit & EDA Stage 2–3** (`02_DATA_AUDIT/stage_2_report.md`, `03_EDA/stage_3_report.md`, `eda_summary.json`).
3. **Model & Hasil Komputasional Stage 4–6** (`04_MATHEMATICAL_MODEL/stage_4_report.md`, `05_COMPUTATIONAL/stage_5_report.md`, `06_VALIDATION/stage_6_report.md`).

---

## 3. Methods

Sintesis naratif-kuantitatif terstruktur yang memetakan setiap temuan numerik tervalidasi (Stage 3–6) ke literatur *peer-reviewed* terverifikasi (Stage 1B), memisahkan secara tegas antara **observasi dataset**, **asumsi model**, dan **interpretasi epidemiologis** (`AGENTS.md` Bagian 3).

---

## 4. Results (Sintesis Temuan Lintas-Tahap untuk `RQ-1`–`RQ-4`)

1. **`RQ-1` (Pola Temporal, Spasial, & Kesenjangan MCV1/MCV2)**:
   - Surveilans nasional 2017–2021 mencatat **38.665 kasus suspek campak** dengan pola musiman pra-COVID yang memuncak pada **Januari–April** (indeks `1,24–1,59`) dan lembah **Juni** (`0,63`).
   - Penurunan kasus **-79,86%** sejak April 2020 merupakan artefak disrupsi surveilans COVID-19, bukan hilangnya transmisi biologis.
   - Standardisasi populasi BPS mengungkap bahwa provinsi berpenduduk lebih kecil seperti **DI Yogyakarta (`21,34/100k`)**, **Aceh (`13,23/100k`)**, dan **Kalimantan Utara (`10,03/100k`)** memiliki laju insidensi jauh lebih tinggi daripada rata-rata nasional, sementara cakupan WUENIC nasional (MCV1 `72%–92%`, MCV2 `53%–82%` pada 2017–2025) belum pernah mencapai target WHO $\ge 95\%$.
2. **`RQ-2` (Parsimoni & Pemilihan Struktur Model)**:
   - Pada data agregat bulanan nasional (38 bulan efektif pra-COVID), **Model M1 (Seasonal SIR)** meraih AIC (`550,97`) dan BIC (`562,43`) terendah serta konvergensi numerik penuh dibanding M2 (`AIC=551,31`) dan M3 (`AIC=551,14`), menunjukkan bahwa pada resolusi bulanan agregat, struktur SIR berimunitas efektif lebih parsimoni daripada penambahan kompartemen laten $E$ yang memperberat kolinearitas parameter (`LIT-039`).
3. **`RQ-3` (Estimasi $R_0$, $R_c$, $\rho$, & Validasi)**:
   - Model M1 menghasilkan **$R_0$ intrinsik = `10,34` (`95% CI bootstrap: 8,05–13,09`)**, **$R_c$ kontrol = `1,91` (`95% CI: 1,49–2,42`)**, dan pengali observasi **$\rho = 0,143$ (`95% CI: 0,110–0,179`)**.
   - Validasi *temporal holdout* (latih 2017–2018 $\to$ uji 2019–Mar 2020) mencapai cakupan **95% PI sebesar `93,33%`** (`RMSE = 249,48`, `sMAPE = 33,11%`).
   - Pada 3 provinsi kontras (`DEC-011`), nilai **$R_c$ konsisten berada di atas 1 (`2,33–2,55`)** meskipun $\rho$ bervariasi tajam antara Aceh (`0,033`) dan DI Yogyakarta/DKI Jakarta (`0,693–0,818`).
4. **`RQ-4` (Sensitivitas & Skenario Intervensi)**:
   - Analisis global LHS-PRCC ($n=1.000$) menetapkan **cakupan MCV1 ($p_1$, $\text{PRCC} = -0,959$)** sebagai pengungkit terkuat terhadap $R_c$, diikuti laju transmisi $\beta_0$ (`+0,914`), laju pemulihan $\gamma$ (`-0,860`), efikasi MCV2 ($\varepsilon_2$, `-0,699`), dan cakupan MCV2 ($p_2$, `-0,619`).
   - Skenario WUENIC 2017–2025 menunjukkan penurunan cakupan pandemi 2020–2021 menggandakan $R_c$ hingga **`3,53`**, dan pemulihan hingga 2025 ($p_1=85\%$, $p_2=78\%$) masih menyisakan **$R_c \approx 2,14 > 1$**.

---

## 5. Interpretation (Perbandingan Kritis dengan Literatur Terverifikasi)

1. **Konsistensi $R_0$ Intrinsik dan $R_c$ terhadap Literatur Global & LMIC**:
   - Estimasi $R_0$ intrinsik M1 Indonesia (`10,34`; `95% CI: 8,05–13,09`) — serta pembanding M2/M3 (`12,97–13,01`) — berada tepat di perbatasan bawah hingga tengah rentang klasik campak (`12–18`, `LIT-014`) dan sangat konsisten dengan bukti empiris LMIC (`LIT-025`, Fu et al., 2026; `LIT-032`, Guerra et al., 2017) bahwa $R_0$ efektif sangat bergantung pada konteks demografi dan pelaporan.
   - Nilai $R_c$ nasional Indonesia (`1,91`) dan provinsi (`2,33–2,55`) berada di atas estimasi $R_c$ Ethiopia (`1,397`, `LIT-022`, Berhe et al., 2024) dan China (`1,008`, `LIT-023`, Xue et al., 2020), serta kontras dengan estimasi lokal kabupaten Sidoarjo (`0,668`, `LIT-040`, Ainishafa et al., 2026). Perbedaan tajam Sidoarjo vs Lamongan (`LIT-011`, Ua et al., 2025) dan Aceh (`LIT-012`, Murphy et al., 2025) mempertegas bahwa angka nasional menyembunyikan kantong-kantong kerentanan sub-nasional.
2. **Makna Epidemiologis Pengali Observasi $\rho \approx 0{,}143$**:
   - Nilai $\rho \approx 14{,}3\%$ jauh lebih rendah dibanding Inggris & Wales pra-vaksinasi (`~52%`, `LIT-036`, Bjørnstad et al., 2002), namun sangat selaras dengan temuan surveilans Indonesia (`LIT-009`, Setiawaty et al., 2024: hanya `16%–37%` suspek diuji lab; `LIT-010`, Gusrina et al., 2024: lemahnya pelaporan faskes swasta).
   - **Penjelasan Alternatif Penting**: Karena data kita adalah *suspek campak* (bukan IgM+ terkonfirmasi) — dan data KLB Stage 2 menunjukkan proporsi positif campak turun dari `55,7%` (2017) ke `29,3%` (2019) — maka $\rho = 0{,}143$ merepresentasikan *rasio neto* antara dua gaya berlawanan: *under-reporting* kasus campak sejati (menekan $\rho$ turun) dan inklusi kasus non-campak seperti rubela (mendorong $\rho$ naik).
3. **Paradoks Korelasi Ekologis Provinsi & Celah Imunitas Pasca-Pandemi**:
   - Tidak adanya korelasi negatif signifikan antara MCV1/MCV2 administratif provinsi dan IR suspek campak (`Stage 3`) dijelaskan oleh **bias kapasitas surveilans** (`LIT-010`, `LIT-013`) dan **bias denominator administratif** (cakupan admin $>100\%$ di beberapa provinsi). DI Yogyakarta dan DKI Jakarta memiliki sistem deteksi tinggi ($\rho \approx 0{,}69\text{–}0{,}82$), sedangkan Aceh memiliki cakupan MCV1/MCV2 rendah akibat keraguan vaksin (`LIT-012`) sekaligus pelaporan sangat rendah ($\rho \approx 0{,}033$).
   - Lonjakan proyeksi $R_c \to 3{,}53$ pada 2021 memberikan penjelasan mekanistik langsung bagi resurgensi campak Indonesia tahun 2022 yang dilaporkan CDC *MMWR* (`LIT-007`, Chacko et al., 2023: insidensi melonjak 20× lipat dari `1,4` ke `29` per juta).

---

## 6. Limitations

1. **Kasus *Suspek* vs Terkonfirmasi Laboratorium**: Seluruh kalibrasi memakai kasus suspek klinis; perubahan proporsi rubela dari tahun ke tahun dapat memengaruhi kestabilan $\rho$ meskipun tidak teramati langsung di level bulanan.
2. **Aproksimasi SIR (M1) vs SEIR dan Pencampuran Homogen**: Meskipun M1 unggul secara parsimoni (`AIC`), pengabaian masa laten (~9 hari) cenderung sedikit mengecilkan estimasi $R_0$ dibanding M2/M3 (`10,34` vs `13,0`). Selain itu, model homogen mengabaikan struktur usia (kerentanan khusus anak <9 bulan dan 1–4 tahun, `LIT-024`, `LIT-026`).
3. **Autokorelasi Residual Lag 3–6 & Cakupan Waktu 2017–2021**: Model satu-harmonik tidak menangkap seluruh fluktuasi KLB multi-bulan, dan data kasus lokal 2022–2025 belum diaudit (`DEC-008`) sehingga proyeksi 2022–2025 bersifat skenario berbasis WUENIC.

---

## 7. Research Decisions Required

Sebelum menyetujui Stage 7 dan melangkah ke **Stage 8 — Manuscript Development**, peneliti dimohon mengonfirmasi:
1. **Persetujuan Sintesis Diskusi & Implikasi Stage 7**: Apakah interpretasi, perbandingan literatur, penjelasan alternatif, dan batasan pada laporan ini disetujui sebagai dasar bagian *Discussion* dan *Conclusion* manuskrip?
2. **Format & Struktur Manuskrip Stage 8**: Apakah peneliti menyetujui penyusunan draf manuskrip ilmiah lengkap dalam **bahasa Inggris akademik formal** (`AGENTS.md` Bagian 8 & `research_config.yaml`) dengan struktur IMRaD (*Abstract, Introduction, Methods, Results, Discussion, Conclusion, References*) di `08_MANUSCRIPT/`?

---

## 8. Files Created or Modified

| Status | Jalur Berkas | Keterangan |
| :--- | :--- | :--- |
| **Dibuat** | `07_DISCUSSION/stage_7_report.md` | Laporan Stage 7 lengkap (format 10 bagian baku). |
| **Dimodifikasi** | `06_VALIDATION/stage_6_report.md`, `approval_history.md`, `decisions.md`, `research_config.yaml`, `progress.md` | Mencatat persetujuan Stage 6 (`DEC-014`), penyelesaian Stage 7 $\to$ `PENDING APPROVAL`; Stage 8 tetap `LOCKED`. |

---

## 9. Recommendation for Next Stage

Apabila laporan Stage 7 disetujui (`APPROVE`), tahap akhir yang direkomendasikan adalah **STAGE 8 — MANUSCRIPT DEVELOPMENT (`08_MANUSCRIPT/`)** untuk menyusun manuskrip ilmiah lengkap dalam bahasa Inggris akademik formal, menyinkronkan seluruh angka, persamaan, figur (ke `08_MANUSCRIPT/figures/`), dan daftar pustaka terverifikasi (ke `08_MANUSCRIPT/references/`).

---

## 10. Approval Status

**APPROVED**

*(Disetujui oleh peneliti pada 2026-12-22 [`DEC-015`] beserta perintah langsung untuk melanjutkan ke **Stage 8 — Manuscript Development**.)*
