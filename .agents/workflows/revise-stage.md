# Revise Current Stage

Revise the current research stage based on the researcher's explicit `REVISE` feedback.

## Instructions

1. Read `AGENTS.md` and `research_config.yaml`.
2. Read the latest report for `workflow.current_stage`.
3. Read the researcher's revision instructions carefully.
4. Record the `REVISE` gate decision in `09_RESEARCH_LOG/approval_history.md`.
5. Temporarily mark the stage status as `REVISION REQUIRED` while applying revisions if tracked mid-work, then identify which findings, methods, or outputs need revision.
6. Revise ONLY the current stage.
   - Never modify files in `00_SOURCE_DATA/`.
   - Never advance to or unlock the next stage.
7. Preserve previous versions when changes are substantial.
8. Document clearly what changed and why inside the revised stage report (and in `09_RESEARCH_LOG/decisions.md` if a methodological decision changed).
9. Re-evaluate the stage against all quality and integrity requirements in `AGENTS.md`.
10. Update the stage report, `research_config.yaml`, and `09_RESEARCH_LOG/progress.md`.

## Mandatory Stop Rule

- The final status of the revised stage MUST remain `PENDING APPROVAL`.
- All downstream stages MUST remain `LOCKED` (`unlocked: false`).
- STOP and wait for explicit researcher approval (`APPROVE`, `REVISE`, `DISCUSS`, `REANALYZE`, or `REJECT`).
