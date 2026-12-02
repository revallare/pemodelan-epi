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
| — | — | — | — | *(No stage gate decisions recorded yet)* | — |
