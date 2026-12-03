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
