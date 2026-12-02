# Reject Current Stage

Reject the current stage output based on the researcher's explicit `REJECT` command and await further direction.

## Instructions

1. Read `AGENTS.md`, `research_config.yaml`, and `09_RESEARCH_LOG/progress.md`.
2. Inspect the latest stage report for `workflow.current_stage`.
3. Confirm that the researcher explicitly issued `REJECT` and capture their stated rationale or concerns.
   - If the rejection intent is ambiguous, ask the researcher for clarification before changing status.
4. Record the `REJECT` decision and researcher notes in `09_RESEARCH_LOG/approval_history.md` (with `Next Unlocked Stage` set to `None (Locked)`).
5. Update `research_config.yaml`:
   - Set the current stage `status: "REJECTED"`.
   - Set `workflow.current_approval_status: "REJECTED"`.
   - Ensure all downstream stages remain `LOCKED` (`unlocked: false`).
   - Do NOT advance `workflow.next_unlocked_stage`.
6. Update `09_RESEARCH_LOG/progress.md` to reflect the `REJECTED` status and log the rejection in the Activity Log.
7. Update the Approval Status section of the rejected stage report to `REJECTED` without deleting the file (preserve full audit trail).
8. Never modify any original files in `00_SOURCE_DATA/`.

## Mandatory Stop Rule

- Do NOT automatically revise, re-execute, or advance to any stage.
- Summarize why the stage was rejected and clearly list what researcher direction is needed to proceed (e.g., redesign scope, revise methodology, or re-run the stage under new constraints).
- STOP and wait for further direction from the researcher.
