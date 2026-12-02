# Approve Current Stage

The researcher explicitly approves the current pending research stage (`APPROVE`).

## Instructions

1. Read `AGENTS.md` and `research_config.yaml`.
2. Inspect the latest stage report for `workflow.current_stage`.
3. Confirm that the current stage status is `PENDING APPROVAL` (in both the stage report and `research_config.yaml`).
   - If no stage is `PENDING APPROVAL`, or if the researcher's approval is ambiguous, STOP and ask the researcher for clarification.
4. Verify the Stage 1 sub-stage gate rule:
   - Approving **Stage 1A (`stage_1a_literature_review_protocol`)** MUST ONLY unlock **Stage 1B (`stage_1b_full_literature_review`)**. It MUST NEVER unlock Stage 2 (`stage_2_data_audit`).
   - Approving **Stage 1B (`stage_1b_full_literature_review`)** MUST ONLY unlock **Stage 2 (`stage_2_data_audit`)**.
   - For all subsequent stages, approving stage `N` MUST ONLY unlock the single target defined in `unlocks_on_approval` in `research_config.yaml`.
5. Record the researcher's `APPROVE` decision in:
   `09_RESEARCH_LOG/approval_history.md`
6. Update `09_RESEARCH_LOG/progress.md` (stage status `APPROVED`, next stage `NOT STARTED (Unlocked)`, and activity log).
7. Update `research_config.yaml`:
   - Set the approved stage `status: "APPROVED"`.
   - Set `workflow.current_approval_status: "APPROVED"`.
   - Unlock ONLY the single stage specified by `unlocks_on_approval` (`unlocked: true`, `status: "NOT_STARTED"`), keeping all downstream stages `LOCKED` (`unlocked: false`).
   - Update `workflow.next_unlocked_stage` to that newly unlocked stage (or `null` after Stage 8).
8. Update the Approval Status section of the approved stage report to `APPROVED`.

## Mandatory Stop Rule

Do NOT execute the newly unlocked stage automatically.

After recording approval:
- State clearly which stage has been approved.
- State clearly which single stage is now unlocked (confirming downstream stages remain `LOCKED`).
- Wait for a separate explicit researcher command (e.g., via `run-stage`) to begin the newly unlocked stage.
