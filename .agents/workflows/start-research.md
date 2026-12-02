# Start Research

Initialize or resume the Integrated Research Agent workflow.

## Instructions

1. Read `AGENTS.md` completely.
2. Read `research_config.yaml`.
3. Inspect the current project structure.
4. Inspect `09_RESEARCH_LOG/progress.md` and `09_RESEARCH_LOG/approval_history.md`.
5. Determine the current approved research stage and `next_unlocked_stage`.

## Execution Rules

- Never modify any original files inside `00_SOURCE_DATA/`.
- Store all extracted or transformed datasets exclusively inside `02_DATA_AUDIT/processed_data/` (when executing data stages).
- If this is a new project (`current_stage: "NOT_STARTED"`), begin ONLY with **Stage 1A — Literature Review Protocol** (`stage_1a_literature_review_protocol`).
- If any stage is currently `PENDING APPROVAL`, `REVISION REQUIRED`, or `REJECTED`, do NOT start a new stage.
- If a stage has been approved and the next stage is unlocked, instruct the researcher or follow `.agents/workflows/run-stage.md` only upon explicit researcher command.
- Never skip a stage.
- Never automatically approve a stage.
- Never unlock or start Stage 2 after approving Stage 1A; Stage 1A approval unlocks **Stage 1B — Full Literature Review** only.

## First Execution (Stage 1A — Literature Review Protocol)

For a new project:

1. Inventory available literature files in `00_SOURCE_DATA/literature/` (read-only).
2. Identify the research themes and literature search requirements.
3. Propose a literature search protocol.
4. Define inclusion and exclusion criteria.
5. Propose a literature matrix structure.

Do NOT conduct the full literature review (Stage 1B) until the researcher explicitly approves Stage 1A.

## Output

1. Create the Stage 1A report (using the 10-section Stage Report format in `AGENTS.md` Section 6) in:
   `01_LITERATURE_REVIEW/review_protocol.md`
2. Update `research_config.yaml`:
   - `workflow.current_stage`: `"STAGE_1A_LITERATURE_REVIEW_PROTOCOL"`
   - `workflow.current_approval_status`: `"PENDING APPROVAL"`
   - `stages.stage_1a_literature_review_protocol.status`: `"PENDING APPROVAL"`
3. Update `09_RESEARCH_LOG/progress.md` to reflect Stage 1A `PENDING APPROVAL`.

STOP and wait for explicit researcher approval (`APPROVE`, `REVISE`, `DISCUSS`, `REANALYZE`, or `REJECT`).
