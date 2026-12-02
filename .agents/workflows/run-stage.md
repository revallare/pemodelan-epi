# Run Unlocked Stage

Execute the single currently unlocked research stage upon explicit researcher authorization.

## Instructions

1. Read `AGENTS.md`, `research_config.yaml`, and `09_RESEARCH_LOG/progress.md`.
2. Check `workflow.current_stage`, `workflow.current_approval_status`, and `workflow.next_unlocked_stage`.
3. Validate preconditions BEFORE executing any work:
   - Confirm that no stage is currently `PENDING APPROVAL`, `REVISION REQUIRED`, or `REJECTED`. If one exists, STOP and inform the researcher.
   - Confirm that the target stage has `unlocked: true` and `status: "NOT_STARTED"` in `research_config.yaml`.
   - Confirm that the stage listed in `requires_approved` (if not `null`) has `status: "APPROVED"`:
     - Stage 1B (`stage_1b_full_literature_review`) CANNOT run unless Stage 1A (`stage_1a_literature_review_protocol`) is `APPROVED`.
     - Stage 2 (`stage_2_data_audit`) CANNOT run unless Stage 1B (`stage_1b_full_literature_review`) is `APPROVED`.
     - Stage `N` CANNOT run unless its predecessor is `APPROVED`.
   - If the target stage is `LOCKED` (`unlocked: false`), REFUSE to execute it, report the lock status, and STOP.
4. Execute ONLY that single unlocked stage according to `AGENTS.md` Section 4:
   - Maintain strict evidence-based, mathematical, and scientific integrity (`AGENTS.md` Section 3).
   - Never modify, rename, move, or delete any original file in `00_SOURCE_DATA/`.
   - Store any extracted, cleaned, or transformed datasets separately in `02_DATA_AUDIT/processed_data/`.
   - Save scripts, notebooks, figures, and outputs strictly in the designated directories from `research_config.yaml`.
   - Communicate with the researcher in Indonesian (`AGENTS.md` Section 8).
5. Produce a complete Stage Report following the mandatory 10-section structure (`AGENTS.md` Section 6) in the stage's designated folder, with Section 10 set to `PENDING APPROVAL`.
6. Update `research_config.yaml`:
   - Set `workflow.current_stage` to the executed stage identifier.
   - Set `workflow.current_approval_status` to `"PENDING APPROVAL"`.
   - Set the executed stage's `status` to `"PENDING APPROVAL"`.
   - Keep all subsequent stages `LOCKED` (`unlocked: false`).
7. Update `09_RESEARCH_LOG/progress.md` (and `09_RESEARCH_LOG/decisions.md` if methodological decisions were made).

## Mandatory Stop Rule

- Never automatically approve the stage.
- Never automatically unlock or execute the next stage.
- STOP at `PENDING APPROVAL` and wait for an explicit researcher command (`APPROVE`, `REVISE`, `DISCUSS`, `REANALYZE`, or `REJECT`).
