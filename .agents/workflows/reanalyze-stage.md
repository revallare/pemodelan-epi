# Reanalyze Current Stage

Recheck and verify the current research stage using existing evidence without advancing (`REANALYZE`).

## Instructions

1. Read `AGENTS.md`, `research_config.yaml`, and `09_RESEARCH_LOG/progress.md`.
2. Read the latest report and all existing evidence, scripts, and outputs belonging to `workflow.current_stage`.
3. Confirm the researcher's scope or specific concerns for reanalysis (if specified).
4. Record the `REANALYZE` command in `09_RESEARCH_LOG/approval_history.md`.
5. Re-examine the current stage strictly using existing evidence:
   - Verify calculations, dimensional consistency, derivations, statistical outputs, and citations.
   - Check for silent data drops, implicit assumptions, overlooked limitations, or alternative interpretations.
   - Never fabricate new evidence or modify any original files in `00_SOURCE_DATA/`.
   - Restrict all work strictly to the current stage; never begin or unlock subsequent stages.
6. Preserve previous versions of outputs/reports if reanalysis produces substantial updates.
7. Update the current stage report with a clear summary of what was rechecked, what was confirmed, and what (if anything) changed, keeping the 10-section Stage Report structure (`AGENTS.md` Section 6).
8. Update `09_RESEARCH_LOG/progress.md` and `research_config.yaml` (keeping `status: "PENDING APPROVAL"`).

## Mandatory Stop Rule

- The final status MUST remain `PENDING APPROVAL`.
- All downstream stages MUST remain `LOCKED` (`unlocked: false`).
- STOP and wait for explicit researcher approval (`APPROVE`, `REVISE`, `DISCUSS`, `REANALYZE`, or `REJECT`).
