# Stage Handoff Contract

Each stage must be able to restart from files in the project folder alone. Chat
history is not a design source, approval source, or production source.

## Approved-Artifact Rule

- A downstream stage may read only approved handoff files, project references,
  and approved local artifacts from the project folder.
- Drafts, rejected candidates, temporary screenshots, chat-only corrections,
  and unapproved generated images are trace records only. They must not become
  design input for the next stage.
- If a decision exists only in chat, write it to the current stage's approved
  handoff file after explicit user confirmation before continuing.
- If a required approved handoff file is missing, stale, blank, contradictory,
  or still a template, stop and ask for confirmation or recreate that stage.
- A new Codex thread on another computer must be able to continue from the
  folder without reading prior conversation.

## Required Handoff Chain

| Target stage | Required approved input | Current stage writes | Next stage may read |
| --- | --- | --- | --- |
| Stage 0 material reading | User material and reference files | `brief/stage0_material_reading.md` | Stage 0 approval |
| Stage 1 concepts | `brief/stage0_material_reading.md` plus `brief/stage0_material_reading_approval.json` | `concept/stage1_three_concepts.md`; after selection, `brief/stage1_selected_concept.json` | Stage 1.5 |
| Stage 1.5 approved plan | `brief/stage1_selected_concept.json` with `status: approved` | `brief/approved_design_plan.md` | Stage 2 |
| Stage 2 CMYK candidates | `brief/approved_design_plan.md` verified from disk | `production/stage2_cmyk_ai_prompt.md`, candidate manifest, pending raw candidates | User raw-candidate approval |
| Stage 3 CMYK production | `qa/approved_raw_cmyk_*/approval_record.json` plus approved raw PNGs | final CMYK PNGs, `production/cmyk_source_manifest.json`, `qa/uv_layer_qa_report_cmyk.json`, `qa/stage3_cmyk_manual_approval.json` | Stage 4 |
| Stage 4 white/factory handoff | `qa/stage3_cmyk_manual_approval.json` plus passed CMYK QA | `delivery/stage4_white_channel_decision.json`, final white channels, full QA, delivery notes | Final delivery or series |
| Series conversion | Finished approved source folder and confirmed variable zone | `brief/series_variant.json`, variant production files, series QA | Variant delivery |

## Approval Record Shapes

### `brief/stage0_material_reading_approval.json`

```json
{
  "stage": "stage0_material_reading",
  "status": "approved",
  "confirmed_at": "YYYY-MM-DDTHH:MM:SS",
  "confirmation_source": "user confirmation",
  "approved_material_reading": "brief/stage0_material_reading.md",
  "notes": "Corrections, exclusions, or open items approved by the user"
}
```

### `brief/stage1_selected_concept.json`

```json
{
  "stage": "stage1_selected_concept",
  "status": "approved",
  "selected_concept_id": "1",
  "selected_concept_name": "Concept name",
  "confirmed_at": "YYYY-MM-DDTHH:MM:SS",
  "confirmation_source": "user confirmation",
  "notes": "Any user corrections or required changes"
}
```

### `qa/approved_raw_cmyk_*/approval_record.json`

This record must prove that the user approved the raw CMYK candidate image
before background removal, normalization, ring cleanup, production writes, or
CMYK QA.

### `qa/stage3_cmyk_manual_approval.json`

```json
{
  "stage": "stage3_cmyk_manual_approval",
  "status": "approved",
  "confirmed_at": "YYYY-MM-DDTHH:MM:SS",
  "cmyk_qa_report": "qa/uv_layer_qa_report_cmyk.json",
  "checks": {
    "design_matches_plan": true,
    "text_correct": true,
    "border_identity_clear": true,
    "actual_size_readability_checked": true,
    "uv_color_risk_recorded": true
  },
  "notes": "Any unresolved risk or user confirmation"
}
```

### `delivery/stage4_white_channel_decision.json`

```json
{
  "stage": "stage4_white_channel_decision",
  "status": "approved",
  "white_channel_mode": "flat_white_support",
  "confirmed_at": "YYYY-MM-DDTHH:MM:SS",
  "strategy_file": "delivery/white_channel_strategy.md",
  "notes": "Coverage intent and factory assumptions"
}
```

## Verification

Run the stage verifier before a downstream stage:

```bash
python scripts/verify_stage_handoff.py <project-folder> --to-stage stage1
python scripts/verify_stage_handoff.py <project-folder> --to-stage stage2
python scripts/verify_stage_handoff.py <project-folder> --to-stage stage3
python scripts/verify_stage_handoff.py <project-folder> --to-stage stage4
```

The verifier checks only the fixed approved artifacts. It does not inspect chat
history and must not accept chat memory as a substitute.
