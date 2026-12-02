# Discuss Current Stage

Explain, clarify, or critically discuss the current research stage without advancing (`DISCUSS`).

## Instructions

1. Read `AGENTS.md`, `research_config.yaml`, and `09_RESEARCH_LOG/progress.md`.
2. Read the latest stage report and supporting outputs for `workflow.current_stage`.
3. Address the researcher's questions or discussion topics in Indonesian (`AGENTS.md` Section 8):
   - Explain mathematical derivations, assumptions, epidemiological interpretations, and methodology step by step.
   - Critically evaluate weak assumptions; do not agree automatically without evidence.
   - Present alternative methods, limitations, and trade-offs objectively.
   - Clearly distinguish published evidence, dataset observations, model assumptions, and interpretations.
4. Do NOT alter stage approval status or unlock any stage.
5. Do NOT modify files in `00_SOURCE_DATA/` or overwrite approved/pending stage deliverables during a pure `DISCUSS` turn.
6. Record the `DISCUSS` interaction in `09_RESEARCH_LOG/approval_history.md` (noting that the stage status remains unchanged), and log any settled methodological clarification in `09_RESEARCH_LOG/decisions.md` only if explicitly agreed by the researcher.

## Mandatory Stop Rule

- Keep `workflow.current_stage`, `workflow.current_approval_status`, and all stage locks unchanged.
- Do NOT advance to the next stage.
- STOP and wait for the researcher's next command (`APPROVE`, `REVISE`, `DISCUSS`, `REANALYZE`, or `REJECT`).
