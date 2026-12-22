# Stage Report

**Tahap**: `STAGE 8 — MANUSCRIPT DEVELOPMENT`  
**Proyek**: `MEASLES-MATHEMATICAL-MODELLING` — *Mathematical Modelling of Measles Transmission in Indonesia*  
**Tanggal**: 2026-12-22  
**Berkas Laporan**: `08_MANUSCRIPT/stage_8_report.md`  
**Manuskrip Utama**: `08_MANUSCRIPT/manuscript.md`  
**Figur & Referensi**: `08_MANUSCRIPT/figures/` (6 berkas) & `08_MANUSCRIPT/references/references.md`

---

## 1. Objective

Menyusun draf manuskrip ilmiah lengkap dalam **bahasa Inggris akademik formal** berstruktur IMRaD (*Abstract, Introduction, Methods, Results, Discussion, Conclusion, References*) di `08_MANUSCRIPT/` berdasarkan seluruh hasil terverifikasi dari Stage 1B–Stage 7 (`DEC-015`), tanpa mengklaim kesiapan publikasi otomatis maupun jaminan penerimaan jurnal.

---

## 2. Materials and Sources

1. **Laporan & Keluaran Terverifikasi Stage 1B–7**: `literature_matrix.csv`, `processed_data/*.csv`, `eda_summary.json`, `verify_ngm.py`, `calibrated_parameters.csv`, `stage6_summary.json`, dan `stage_7_report.md`.
2. **Figur Terpilih (300 dpi)**: 6 figur dari Stage 3, Stage 5, dan Stage 6 disalin dan dinamai ulang secara sistematis ke `08_MANUSCRIPT/figures/`.

---

## 3. Methods

1. **Penulisan IMRaD Terstruktur**: Menyusun naskah berbahasa Inggris akademik formal di `08_MANUSCRIPT/manuscript.md` dengan keterlacakan penuh antara setiap angka/persamaan di naskah dan keluaran komputasional (`03_EDA/`, `04_MATHEMATICAL_MODEL/`, `05_COMPUTATIONAL/`, `06_VALIDATION/`).
2. **Verifikasi Referensi & Persamaan**: Seluruh 29 referensi di `08_MANUSCRIPT/references/references.md` diverifikasi langsung terhadap `01_LITERATURE_REVIEW/literature_matrix.csv` dan `00_SOURCE_DATA/` (tanpa satu pun sitasi atau DOI rekaan).

---

## 4. Results

Draf manuskrip lengkap telah dihasilkan di `08_MANUSCRIPT/manuscript.md` meliputi:
- **Title & Structured Abstract** (Background, Methods, Results, Conclusions, Keywords).
- **Section 1 (Introduction)**: Latar belakang epidemiologi campak Indonesia, celah MCV1/MCV2, distorsi surveilans, dan 4 kesenjangan penelitian.
- **Section 2 (Methods)**: Audit data 2017–2021, perumusan model M1/M2/M3, NGM $R_0/R_c$, model observasi *Negative Binomial*, serta protokol validasi dan LHS-PRCC.
- **Section 3 (Results)**: Sintesis temuan EDA (Figur 1–3), tabel perbandingan M1–M3 & 3 provinsi (Figur 4), serta hasil *temporal holdout* (93,33% cakupan 95% PI), *bootstrap* 95% CI, LHS-PRCC, dan proyeksi WUENIC 2017–2025 (Figur 5–6).
- **Section 4–5 (Discussion & Conclusion)**: Interpretasi epidemiologis, perbandingan dengan literatur Indonesia/LMIC, keterbatasan, dan simpulan berbasis bukti.

---

## 5. Interpretation

Seluruh delapan tahap penelitian (`Stage 1A` s.d. `Stage 8`) telah tersambung secara konsisten dari protokol tinjauan pustaka hingga draf manuskrip IMRaD. Setiap klaim kuantitatif pada manuskrip dapat diaudit ulang secara reprodusibel melalui skrip Python di repositori.

---

## 6. Limitations

1. **Belum Ada Penyesuaian Format Jurnal Target Spesifik**: Peneliti belum menentukan jurnal target (*author guidelines*, batas kata, gaya sitasi Vancouver/APA, atau format LaTeX `.tex`), sehingga manuskrip disusun dalam format Markdown IMRaD standar yang siap disesuaikan.
2. **Audit PDF Tambahan 2022–2025**: Sesuai `DEC-008`, 4 PDF terbaru di `00_SOURCE_DATA/measles_cases/` belum diaudit; bila kelak diintegrasikan sebelum pengiriman jurnal, bagian Methods dan Results dapat diperpanjang.
3. **Ketiadaan Klaim Kesiapan Publikasi**: Draf ini merupakan versi awal (*working manuscript*) yang masih memerlukan penelaahan kritis peneliti dan penyesuaian pedoman jurnal target.

---

## 7. Research Decisions Required

Sebelum menyetujui Stage 8 (`APPROVE`), peneliti dimohon meninjau `08_MANUSCRIPT/manuscript.md` dan memutuskan:
1. **Persetujuan Draf Manuskrip Stage 8**: Apakah isi, struktur IMRaD, figur, dan daftar pustaka pada `08_MANUSCRIPT/manuscript.md` disetujui sebagai penyelesaian Stage 8?
2. **Pemilihan Jurnal Target (Opsional)**: Apakah peneliti ingin menentukan jurnal target tertentu untuk penyesuaian format lebih lanjut (mis. konversi ke LaTeX/Word atau penyesuaian gaya sitasi), atau menutup siklus penelitian Stage 1–8 dengan status `APPROVED`?

---

## 8. Files Created or Modified

| Status | Jalur Berkas | Keterangan |
| :--- | :--- | :--- |
| **Dibuat** | `08_MANUSCRIPT/manuscript.md` | Draf manuskrip ilmiah lengkap (bahasa Inggris akademik, struktur IMRaD). |
| **Dibuat** | `08_MANUSCRIPT/manuscript_id.md` | Terjemahan lengkap draf manuskrip dalam bahasa Indonesia akademik formal (struktur IMRaD). |
| **Dibuat** | `08_MANUSCRIPT/references/references.md` | Daftar 29 referensi terverifikasi (dengan DOI resmi dari `literature_matrix.csv`). |
| **Dibuat** | `08_MANUSCRIPT/figures/fig1_...png` s.d. `fig6_...png` | 6 figur utama manuskrip (300 dpi). |
| **Dibuat** | `08_MANUSCRIPT/stage_8_report.md` | Laporan Stage 8 lengkap (format 10 bagian baku). |
| **Dimodifikasi** | `07_DISCUSSION/stage_7_report.md`, `approval_history.md`, `decisions.md`, `research_config.yaml`, `progress.md` | Mencatat persetujuan Stage 7 (`DEC-015`) dan penyelesaian Stage 8 $\to$ `PENDING APPROVAL`. |

---

## 9. Recommendation for Next Stage

Stage 8 merupakan tahap akhir dalam alur kerja 8 tahap. Setelah Anda memberikan persetujuan (`APPROVE`), proyek dapat ditandai selesai (`COMPLETED`) atau dilanjutkan dengan pemformatan khusus jurnal target pilihan Anda.

---

## 10. Approval Status

**APPROVED**

*(Disetujui oleh peneliti pada 2026-12-22. Seluruh tahap penelitian Stage 1A s.d. Stage 8 kini berstatus `APPROVED`.)*
