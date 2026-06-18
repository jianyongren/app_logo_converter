---
name: "speckit-change-plan"
description: "Incrementally update an existing plan.md to align with current spec and design artifacts."
argument-hint: "Optional guidance for the plan update"
compatibility: "Requires spec-kit project structure with .specify/ directory and an existing plan.md"
metadata:
  author: "github-spec-kit"
  source: "derived from speckit-plan incremental update workflow"
user-invocable: true
disable-model-invocation: false
---


## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## Workflow

1. **Setup**: Run `.specify/scripts/bash/setup-plan.sh --json` from repo root and parse JSON for FEATURE_SPEC, IMPL_PLAN, SPECS_DIR, BRANCH. For single quotes in args like "I'm Groot", use escape syntax: e.g 'I'\''m Groot' (or double-quote if possible: "I'm Groot").

2. **Load context**: Read FEATURE_SPEC (spec.md), IMPL_PLAN (plan.md), and `.specify/memory/constitution.md` (if exists). Also read any available Phase 0/1 artifacts (research.md, data-model.md, contracts/, quickstart.md).

3. **Load plan template**: Resolve the active `plan-template` through the Spec Kit preset/template resolution stack (equivalent to `specify preset resolve plan-template`). Load the resolved template file to understand the required section structure, order, and headings. All modifications must preserve the template's section order and headings — do not reorder, rename, or remove mandatory sections.

4. **Update plan.md to align with current spec.md**:
   - Compare each section of spec.md (User Scenarios, Functional Requirements, Key Entities, Success Criteria, Assumptions) against the corresponding content in plan.md to identify drift
   - The `## Change Log` section in spec.md can serve as a **hint** for what changed, but the primary signal is the actual content mismatch between the two files
   - If plan.md fully aligns with spec.md → proceed directly to Step 5 (Constitution Check) and Step 6 (Phase 0/1 artifacts), which will determine if those need updates
   - Otherwise, modify, add, or remove content so plan.md accurately reflects the current spec's technical requirements
   - Key principle: **Plan should best fit the current spec** — rewrite, remove, add, or restructure as needed for accuracy
   - Mark unknowns in Technical Context as "NEEDS CLARIFICATION" where the change introduces new technical decisions that cannot be resolved without research

5. **Regenerate design artifacts**: Compare each artifact against the current spec.md and plan.md. Where content no longer aligns, regenerate the artifact from scratch.

   **research.md** — Research and resolve all unknowns:
   - For each NEEDS CLARIFICATION in Technical Context → create a research task
   - For each new dependency → research best practices
   - For each new integration → research patterns
   - Consolidate all findings using this format for each entry:
     - Decision: [what was chosen]
     - Rationale: [why chosen]
     - Alternatives considered: [what else was evaluated]
   - All NEEDS CLARIFICATION markers must be resolved — no unresolved clarifications may remain
   - Remove outdated research entries that no longer apply to the current spec
   - If the existing research.md already fully aligns → skip regeneration

   **data-model.md** — Entity definitions extracted from current spec:
   - Entity name, fields, relationships
   - Validation rules derived from requirements
   - State transitions if applicable
   - If the existing data-model.md already fully aligns → skip regeneration

   **contracts/** — Interface contracts for external-facing interfaces:
   - Identify what interfaces the project exposes to users or other systems
   - Document the contract format appropriate for the project type
   - Examples: public APIs for libraries, command schemas for CLI tools, endpoints for web services, grammars for parsers, UI contracts for applications
   - Skip if project is purely internal (build scripts, one-off tools, etc.)
   - If the existing contracts/ already fully aligns → skip regeneration

   **quickstart.md** — Runnable end-to-end validation guide:
   - Document runnable validation scenarios that prove the feature works end-to-end
   - Include prerequisites, setup commands, test/run commands, and expected outcomes
   - Use links or references to contracts and data model details instead of duplicating them
   - Do not include full implementation code, model/service/controller bodies, migrations, or complete test suites
   - Keep this artifact as a validation/run guide; implementation details belong in `tasks.md` and the implementation phase
   - If the existing quickstart.md already fully aligns → skip regeneration

6. **Update agent context**:
   - Update the plan reference between the `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` markers in `CLAUDE.md` to ensure it points to the current IMPL_PLAN path
   - If the markers don't exist, skip this step

7. **Append a plan change record** at the end of plan.md:
    ```markdown
    ### YYYY-MM-DD — Incremental update
    Updated [section names] in plan.md to align with spec.md changes.
    ```

8. **Re-evaluate Constitution Check** (after all artifacts are updated):
   - Re-read `.specify/memory/constitution.md` (if exists) and re-check each principle/gate against the current plan.md and regenerated artifacts
   - Update the Constitution Check table in plan.md with pass/fail for each gate
   - If any gate fails without justification → ERROR

## Completion Report

Report to the user with:
- `BRANCH` — the current branch
- `IMPL_PLAN` — the plan file path
- Sections updated in plan.md
- Artifacts regenerated (research.md, data-model.md, contracts/, quickstart.md)
- Drift summary (what was detected and resolved)
- Constitution check result (pass/fail, any new violations)
- Readiness for the next phase (`/speckit-change-tasks`)

## Key rules

- Use absolute paths for filesystem operations; use project-relative paths for references in documentation and agent context files
- ERROR on unresolved clarifications — all NEEDS CLARIFICATION markers must be resolved before proceeding
- ERROR on unjustified Constitution violations
- Plan should best fit the current spec — no append-only restriction: rewrite, remove, add, or restructure sections as needed for accuracy
- All modifications must preserve the plan template's section order and headings
- Regenerated artifacts must meet the same quality standards as newly created ones — no lower standards for incremental updates

## Done When

- [ ] plan.md updated to align with current spec.md
- [ ] Phase 0/1 artifacts regenerated where drift was detected
- [ ] Constitution Check re-evaluated and updated
- [ ] Agent context updated (CLAUDE.md SPECKIT markers)
- [ ] Plan change record appended
- [ ] Completion reported to user
