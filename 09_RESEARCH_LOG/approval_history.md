# Approval History

Record every researcher gate command and decision for each research stage.

## Recognized Gate Commands (`AGENTS.md` Section 5)

- `APPROVE`: Approve the current `PENDING APPROVAL` stage and unlock ONLY the single next stage (Stage 1A -> Stage 1B; Stage 1B -> Stage 2; never unlock Stage 2 after Stage 1A).
- `REVISE`: Request revisions to the current stage; final status remains `PENDING APPROVAL` and downstream stages stay `LOCKED`.
- `DISCUSS`: Discuss or clarify the current stage without changing approval status or unlocking any stage.
- `REANALYZE`: Recheck the current stage using existing evidence; final status remains `PENDING APPROVAL` and downstream stages stay `LOCKED`.
- `REJECT`: Reject the current stage output; set status to `REJECTED`, keep downstream stages `LOCKED`, and await researcher direction.

## Gate Decision Log

| Date | Stage | Command / Decision | Resulting Stage Status | Researcher Notes | Next Unlocked Stage |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-02 | Stage 1A — Literature Review Protocol | `APPROVE` | `APPROVED` | Peneliti menyetujui protokol tinjauan pustaka dengan 4 keputusan: (1) pencarian suplementer terarah diaktifkan; (2) tidak ada PDF berbayar lokal, fokus teks penuh Open Access (artikel paywalled dicatat transparan); (3) model fraksional murni tanpa kalibrasi data nyata dieksklusi dari matriks inti; (4) target 25–40 artikel inti berteks penuh lintas tema T1–T5 disetujui. | `STAGE_1B_FULL_LITERATURE_REVIEW` (Stage 2–8 tetap `LOCKED`) |
| 2026-12-02 | Stage 1B — Full Literature Review | `APPROVE` | `APPROVED` | Peneliti menyetujui laporan Stage 1B (40 studi matriks inti + 2 dokumen WHO, 5 research gaps, dan kerangka kandidat RQ-1 s.d. RQ-4 sementara) serta memerintahkan langsung pelaksanaan Stage 2 — Data Audit. | `STAGE_2_DATA_AUDIT` (Stage 3–8 tetap `LOCKED`) |
| 2026-12-22 | Stage 2 — Data Audit | `APPROVE` | `APPROVED` | Peneliti menyetujui laporan Stage 2 (audit korpus 2017–2021) beserta 4 keputusan Bagian 7: otorisasi ekstraksi `processed_data/`, eksklusi `360_Indonesia/` dari inti pemodelan, cakupan waktu kasus 2017–2021, dan penanganan anomali berbasis *quality flag*. (Catatan: 4 berkas PDF 2022–2025 yang ada di `00_SOURCE_DATA/measles_cases/` belum diaudit pada cakupan Stage 2 yang disetujui ini.) | `STAGE_3_EXPLORATORY_DATA_ANALYSIS` (Stage 4–8 tetap `LOCKED`) |
| 2026-12-22 | Stage 3 — Exploratory Data Analysis | `APPROVE` | `APPROVED` | Peneliti menyetujui laporan Stage 3 beserta 2 keputusan Bagian 7 (`DEC-010` jendela kalibrasi utama Jan 2017–Mar 2020; `DEC-011` model tingkat Nasional berbasis WUENIC dengan uji sensitivitas 2–3 provinsi konsisten). | `STAGE_4_MATHEMATICAL_MODEL` (Stage 5–8 tetap `LOCKED`) |
| 2026-12-22 | Stage 4 — Mathematical Model Development | `APPROVE` | `APPROVED` | Peneliti menyetujui Stage 4 dengan fokus pada **Model M1 (Seasonal SIR)** (`DEC-012`) dan memerintahkan langsung pelaksanaan **Stage 5 — Computational Implementation**. | `STAGE_5_COMPUTATIONAL` (Stage 6–8 tetap `LOCKED`) |
| 2026-12-22 | Stage 5 — Computational Implementation | `APPROVE` | `APPROVED` | Peneliti menyetujui hasil implementasi komputasional fokus M1 serta rencana validasi & analisis sensitivitas Stage 6 (`DEC-013`), dan memerintahkan langsung pelaksanaan **Stage 6 — Validation and Sensitivity Analysis**. | `STAGE_6_VALIDATION` (Stage 7–8 tetap `LOCKED`) |
| 2026-12-22 | Stage 6 — Validation & Sensitivity Analysis | `APPROVE` | `APPROVED` | Peneliti menerima hasil validasi & sensitivitas Stage 6 serta menyetujui arah pembahasan Stage 7 (`DEC-014`), dan memerintahkan langsung pelaksanaan **Stage 7 — Discussion**. | `STAGE_7_DISCUSSION` (Stage 8 tetap `LOCKED`) |
| 2026-12-22 | Stage 7 — Discussion | `APPROVE` | `APPROVED` | Peneliti menyetujui sintesis diskusi Stage 7 serta penyusunan draf manuskrip IMRaD berbahasa Inggris akademik formal (`DEC-015`), dan memerintahkan langsung pelaksanaan **Stage 8 — Manuscript Development**. | `STAGE_8_MANUSCRIPT` |
| 2026-12-22 | Stage 8 — Manuscript Development | `APPROVE` | `APPROVED` | Peneliti menyetujui draf manuskrip lengkap (`manuscript.md` & terjemahan `manuscript_id.md`), 6 figur, dan 29 referensi terverifikasi pada Stage 8. | `None (Seluruh Stage 1A–8 APPROVED)` |
