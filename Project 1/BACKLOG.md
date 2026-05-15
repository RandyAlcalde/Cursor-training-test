# Charter to Kickoff POC — BACKLOG

> Single source of truth for this project. Cursor must read this file before implementing any feature.

Implement Feature 0: repository foundation, test harness, fixtures, and CI.

Goal:
Create the minimum project structure needed to build this POC safely with TDD.

Requirements:
- If the repo already has a stack, keep it
- If the repo is empty, use a practical split:
  - frontend: React + TypeScript
  - backend/document service: Python + FastAPI
  - frontend tests: Vitest + Testing Library
  - backend tests: pytest
  - end-to-end tests: Playwright
- Add fixture folders for:
  - fixtures/source/
  - fixtures/output/
  - fixtures/generated/
- Add a CI workflow that runs all tests on each push/PR
- Add a basic health endpoint and one frontend smoke test
- Add README notes for how to run tests and where fixtures live

Tests first:
- backend health endpoint test
- frontend app renders test
- fixture files can be loaded without errors
- CI config references the test commands

Constraints:
- Do not implement business logic yet
- Do not add AI provider code yet
- Keep the structure small and easy to extend

Deliverables:
- project structure
- test runners configured
- CI workflow
- passing smoke tests

## Context
- **Problem:** Users need a POC app that reads one official Project Charter Excel file and helps generate initial project documents with AI-assisted review.
- **Primary User:** Project Manager / PMO user
- **POC Goal:** Prove that the app can ingest the official charter, guide the user through missing information, and generate two editable outputs:
  1. Kickoff deck from template
  2. Detailed timeline Excel from template
- **Working Style:** Test-driven development, feature-by-feature delivery, minimal hallucination risk

## Scope
- **In Scope**
  - Upload one official `.xlsx` Project Charter workbook
  - Parse fixed workbook layout, including merged cells
  - Show extracted facts, gaps, and warnings
  - AI-assisted chat for missing information
  - Section-by-section user approval
  - Generate:
    - Kickoff deck (`.pptx`)
    - Detailed timeline (`.xlsx`)
  - ZIP download of active outputs
  - Final confidence % and assumption count

- **Out of Scope**
  - MS Project export
  - Funding allocation engine
  - Forecast hours workbook
  - Comms workbook
  - RACI workbook
  - Purchase Orders tracker
  - Direct integration with Jira / MS Project / SharePoint / other PM tools
  - Multi-user collaboration
  - Long-term file storage

## Boundaries
- **Always**
  - Preserve source workbook facts exactly
  - Use TDD for each feature
  - Use real fixture templates in tests
  - Label AI-generated content as assumptions until user-approved
  - Use `TBD` for missing named-person fields
  - Show final confidence as numeric % plus assumption count

- **Ask First**
  - Any change to workbook mappings
  - Any change to template placeholder mappings
  - Any new dependency not required by the current feature
  - Any change to output file formats
  - Any decision about ambiguous budget/funding mapping

- **Never**
  - Never invent named people
  - Never invent vendor names
  - Never invent approvals or PO numbers
  - Never overwrite source workbook values with AI output
  - Never generate inactive POC artifacts
  - Never execute workbook macros, VBA, or external links
  - Never guess missing placeholder mappings

## Current Product Decisions
- Only one official charter workbook template is supported
- English only
- One user per session
- Section-by-section approval
- Files visible only to uploader + admin during active session
- Files deleted after export or inactivity
- Non-POC artifacts remain selectable in UI but are excluded from export
- Final confidence display is numeric percentage + assumption count

## Source Workbook Mapping Contract
- `project_name` -> Sheet1 `B3:D3` merged, anchor `B3`
- `budget_capital_by_fy` -> Sheet1 `B6:D6`
- `budget_expense_by_fy` -> Sheet1 `B7:D7`
- `budget_year0_by_fy` -> Sheet1 `B8:D8`
- `budget_investments_by_fy` -> Sheet1 `B9:D9`
- `project_npv` -> Sheet1 `G5`
- `five_year_rm_impact` -> Sheet1 `G6`
- `irr` -> Sheet1 `G7`
- `payback_years` -> Sheet1 `G8`
- `portfolio` -> Sheet1 `B11`
- `submitted_by` -> Sheet1 `D11`
- `solution_owner` -> Sheet1 `F11`
- `eit_vp` -> Sheet1 `H11`
- `project_start_date` -> Sheet1 `B12`
- `project_end_date` -> Sheet1 `D12`
- `health_indicator` -> Sheet1 `F12`
- `category` -> Sheet1 `H12`
- `out_of_support_date` -> Sheet1 `B13`
- `project_description` -> Sheet1 `B16:L16` merged, anchor `B16`
- `risk_of_not_doing` -> Sheet1 `B18:L18` merged, anchor `B18`

## Detailed Timeline Output Contract
- `project_name` -> `C2:E2` anchor `C2`
- `funding_display_value` -> `C3:E3` anchor `C3`
- `project_start_date` -> `C4:E4` anchor `C4`
- `project_end_date` -> `C5:E5` anchor `C5`
- `timeline_rows` -> `B8:F265`
- Preserve numbering in `A8:A265`
- Leave unused rows blank
- Preserve merged cells and formatting

## Kickoff Deck Output Contract
Slides to populate:
1. Title slide
2. Agenda slide
3. Project overview
4. High level schedule
5. Budget overview
6. Key risks
7. Project organization
8. Project cadences
9. Key next steps
10. Closing slide

Rules:
- Preserve slide structure and static template text
- Do not create new slides
- Do not silently truncate content
- Detect overflow before export
- Use `TBD` for unknown named roles
- Do not auto-map ambiguous budget values

## Feature Plan
### F-00 Foundation and test harness
- Set up repo structure, tests, fixtures, CI

### F-01 Canonical schema and manifests
- Add typed models and manifest files for source/output mappings

### F-02 Charter parser
- Parse the official workbook deterministically with provenance

### F-03 Upload and artifact selection page
- Upload UI + checklist of outputs

### F-04 Parse preview and shared review state
- Show extracted facts, gaps, warnings, and shared session state

### F-05 AI adapter and guardrails
- Add provider abstraction, confidence logic, assumption model, and hallucination controls

### F-06 Chat workspace and approvals
- Split-pane UI, section review, regenerate-one-section, approve-one-section

### F-07 Timeline content generator
- Generate structured timeline rows before file export
- Implemented: `charter_poc.timeline.generate_timeline_content`, `TimelineContentRow` / `DetailedTimelineContent` in `schema/timeline_content.py`, row cap 258, confirmed date bounds, assignee name policy (charter name fields + user-confirmed only), `build_schedule_summary_from_approved_rows`. Excel export remains F-09.

### F-08 Kickoff content generator
- Generate deck-ready structured content before file export
- Implemented: `charter_poc.kickoff.generate_kickoff_deck_content`, `KickoffGenerationContext` / `KickoffDeckGenerationResult`, all `KickoffSectionId` bodies with template-preserved headings, deck table caps (9 rows) for schedule / risks / cadences, `TBD` roles, budget ambiguity policy (`budget_policy.resolve_budget_overview_markdown`). PPTX export remains F-10.

### F-09 Timeline Excel export
- Write approved content into the real timeline template
- Implemented: `charter_poc.export.export_detailed_timeline_workbook` loads `fixtures/output/detailed_timeline_template.xlsx` (or any path), writes manifest anchors C2–C5 and band `B8:F265` (task, duration, start, end, comments), clears unused B–F rows, leaves column A untouched. ZIP packaging remains F-11.

### F-10 Kickoff PowerPoint export
- Write approved content into the real kickoff template
- Implemented: `charter_poc.export.export_kickoff_deck_workbook` + `KickoffExportOverflowError`, F-08 markdown extractors in `kickoff/markdown_extract.py`, template hook names in `kickoff/pptx_contract.py` (`EXPORT_*_TABLE`). Official `fixtures/output/kickoff_deck_template.pptx` must match that contract (10 slides, manifest order); tests build a minimal template. Table overflow (>9 data rows) aborts before write. `python-pptx` is a runtime dependency.

### F-11 Results page and ZIP export
- Package outputs, show confidence %, show excluded selected artifacts, cleanup temp files
- Implemented: `POST /api/sessions` + `POST /api/export/package` (zip only active POC outputs), `TransientSessionStore` TTL + destroy after export, `run_poc_export` / `export_gate` (Python mirror of frontend gate), safe parse logging via `logging_utils.log_charter_upload_parsed` (filename/size/sha256 prefix only). Frontend: `SessionProvider` session id, `ResultsPage`, `postExportPackage`, workspace **Download POC package** → results + ZIP download. Tests: `tests/test_f11_package_and_export.py`, MSW handlers, `WorkspacePage`/`ResultsPage` tests. Set `CHARTER_POC_KICKOFF_TEMPLATE` / `CHARTER_POC_TIMELINE_TEMPLATE` for real templates when not using test-built files.

## Definition of Done for Every Feature
A feature is done only if:
- tests were written first
- tests pass
- no unrelated refactor was introduced
- fixture files are used where applicable
- no missing mappings were guessed
- logs do not expose sensitive raw workbook content
- feature notes are added back to this file if scope changed

## Prompt Rule for Cursor
Every implementation prompt must start with:
"Read BACKLOG.md first. Work only on the requested feature. Do not guess missing mappings, placeholders, or business rules. Write failing tests first, then implement the minimum code to pass."

## Open Questions
- Which backend and frontend stacks are already fixed in the repo?
- Which library will be used to write `.pptx` safely?
- Which library will be used to read/write `.xlsx` while preserving merges/styles as needed?
- How should long-text overflow in the kickoff deck be surfaced in UI before export?

## Decision Log
- POC outputs are limited to Kickoff deck and Detailed timeline
- Non-POC outputs remain visible/selectable but are excluded from export
- Confidence display is numeric % + assumption count
- Files are transient only
- Merged-cell read rule: use anchor cell
- Missing named roles must be `TBD`
- Budget mapping must not be guessed automatically