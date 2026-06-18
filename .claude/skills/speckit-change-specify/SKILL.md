---
name: "speckit-change-specify"
description: "Record changes to an existing feature by incrementally modifying its spec.md — no new branches or directories."
argument-hint: "Describe the change you want to make"
compatibility: "Requires spec-kit project structure with .specify/ directory"
metadata:
  author: "github-spec-kit"
  source: "derived from templates/commands/change-specify.md"
user-invocable: true
disable-model-invocation: false
---


## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## Outline

The text the user typed after `/speckit-change-specify` in the triggering message **is** the change description. Assume you always have it available in this conversation even if `$ARGUMENTS` appears literally below. Do not ask the user to repeat it unless they provided an empty command.

If the change description appears empty from `$ARGUMENTS`, attempt to extract it from the current conversation context (recent user messages, ongoing work topic). Only if no meaningful change description can be inferred from any source: ERROR "No change description provided"

Given that change description, do this:

### Step 1: Identify the Target Feature

**Goal**: Determine which existing feature this change belongs to.

1. Scan the `specs/` directory and list all existing feature directories.

2. **Auto-detect**: Extract characteristics from the current git branch name and attempt to match an existing feature directory:
   - Extract numeric prefix from the branch name (e.g., `003-user-auth` → prefix `003`)
   - Extract short-name keywords (e.g., `user-auth`)
   - Match against directory names under `specs/`
   - If a single unique match is found, use it directly and report the match basis in the output
   - If multiple matches or no match, fall through to manual selection

3. **Manual selection (fallback)**: Use the **AskUserQuestion tool** to present the available feature directories and let the user choose. Build one option per feature directory found under `specs/`, using the directory name as the label and a brief summary (from the feature's spec.md title or directory name) as the description. Example:

   ```
   Question: Which feature does this change belong to?
   Header: Feature
   Options:
     - specs/003-user-auth (User Authentication)
     - specs/010-guide-audio (Guide Audio Synthesis)
   ```

   The built-in "Other" option allows users to specify a feature not in the list.

4. Once the target feature is confirmed (auto-detected or user-selected), set:
   - `FEATURE_DIR` = `specs/<selected-dir>`
   - `SPEC_FILE` = `FEATURE_DIR/spec.md`
   - Extract the numeric prefix and short-name from the directory name (e.g., `003-user-auth` → number `3`, short-name `user-auth`)

5. **Branch strategy (when on a non-feature branch)**:

   Check whether the current git branch follows the feature branch naming convention — must match either a sequential prefix (3+ digits + `-`, e.g., `001-`) or a timestamp prefix (`YYYYMMDD-HHMMSS-`).

   - **Already on a feature branch** → skip branch creation, proceed directly to Step 2.
   - **On a non-feature branch** (e.g., `main`, `dev`, `master`) → **automatically create or switch to the target feature branch** (downstream commands like `/speckit-plan` and `/speckit-implement` require a feature branch via `check-prerequisites.sh`):
     1. Run the branch creation script with the target feature's number and short-name:
        ```bash
        .specify/extensions/git/scripts/bash/create-new-feature.sh \
          --json \
          --number <N> \
          --short-name "<short-name>" \
          --allow-existing-branch \
          "<change description>"
        ```
        - `--number` and `--short-name` are derived from the target `FEATURE_DIR` in Step 1.4
        - `--allow-existing-branch` ensures the script switches to the branch if it already exists instead of failing
        - `--json` for parseable output containing `BRANCH_NAME` and `FEATURE_NUM`
     2. The script handles both cases safely:
        - Branch exists → switches to it
        - Branch doesn't exist → creates a new one based on current branch
        - Spec directory and spec.md already exist → `mkdir -p` and `[ ! -f "$SPEC_FILE" ]` guard skip harmlessly
     3. Parse `BRANCH_NAME` from the JSON output
     4. **Persist the feature directory link**: Write `.specify/feature.json` to bridge the new branch to the existing spec directory:
        ```json
        {
          "feature_directory": "<FEATURE_DIR>"
        }
        ```
        Write the actual resolved directory path value (for example, `specs/003-user-auth`), not the literal string `FEATURE_DIR`. This allows downstream commands (`/speckit-change-plan`, `/speckit-change-tasks`, etc.) to locate the feature directory without relying on git branch name conventions.
     5. Report: `已基于 <current-branch> 创建/切换到分支: <BRANCH_NAME>（spec 目录: <FEATURE_DIR>）`

### Step 2: Read the Existing spec.md

- Read `SPEC_FILE`
- Understand the full picture of the existing feature: user stories, functional requirements, success criteria, scope boundaries, etc.
- If spec.md does not exist, error and prompt the user to run `/speckit-specify` first to create the feature specification

### Step 3: Load Spec Template

- Resolve the active `spec-template` through the Spec Kit preset/template resolution stack (equivalent to `specify preset resolve spec-template`)
- Load the resolved template file to understand the required section structure, order, and headings
- All modifications in Step 5 must preserve the template's section order and headings — do not reorder, rename, or remove mandatory sections

### Step 4: Load Constitution

**IF EXISTS**: Load `.specify/memory/constitution.md` for project principles and governance constraints. These principles must be respected when modifying the spec — any changes that conflict with constitution rules should be flagged or adjusted accordingly.

### Step 5: Update spec.md

The real modifications happen in the spec body — the change log is only a brief summary. AI should directly analyze the impact scope and apply the most appropriate modifications without asking the user to classify the change as minor or major.

Follow this execution flow:

1. **Parse change description**: Extract key concepts from the change description
   - Identify: affected actors, actions, data, constraints
   - Map each concept to the corresponding section(s) in the existing spec

2. **Handle unclear aspects**:
   - Make informed guesses based on context, the existing spec content, and industry standards
   - Only mark with [NEEDS CLARIFICATION: specific question] if:
     - The choice significantly impacts feature scope or user experience
     - Multiple reasonable interpretations exist with different implications
     - No reasonable default exists
   - **LIMIT: Maximum 3 [NEEDS CLARIFICATION] markers total**
   - Prioritize clarifications by impact: scope > security/privacy > user experience > technical details

3. **Determine affected sections**: Based on the analysis, identify which sections need modification:
   - User Scenarios & Testing → if user stories or acceptance scenarios change
   - Functional Requirements → if capabilities change or new ones are added
   - Key Entities → if data entities are added or modified
   - Success Criteria → if measurable outcomes change
   - Assumptions → if scope boundaries or dependencies change

4. **Apply modifications**: Locate the sections that need modification, matching the spec template structure. Modify the relevant content directly, preserving section order and headings:
   - New user story → append to the `## User Scenarios & Testing` section, following the existing user story format (including priority, independent testability, and acceptance scenarios)
   - Modified acceptance scenarios → update within the existing user story
   - Modified functional requirements → update FR-xxx entries in the `### Functional Requirements` subsection; each requirement must be testable
   - New functional requirements → add new FR-xxx entries
   - New/modified key entities → update the `### 关键实体` subsection
   - Modified/added success criteria → update the `### Measurable Outcomes` subsection; include both quantitative metrics (time, performance, volume) and qualitative measures (user satisfaction, task completion); each criterion must be measurable, technology-agnostic, user-focused, and verifiable
   - Adjusted assumptions/scope → update the `## Assumptions` section

5. **Append a change log entry** (MUST brief summary only — details live in the modified spec sections above):

   Check whether spec.md already has a `## Change Log` section:
   - If not: append a `## Change Log` heading at the end of the file, then append the entry
   - If yes: append the entry directly at the end of the existing Change Log section

   Entry format:

   ```markdown
   ### YYYY-MM-DD — [Short Change Title]

   [1–2 sentences describing what changed and why]

   **Modified Sections**: [e.g., User Story 2 acceptance scenario, FR-003, Assumptions]
   ```

### Step 6: Specification Quality Validation

After updating spec.md, validate the modified spec against quality criteria:

a. **Regenerate Spec Quality Checklist**: Replace any existing checklist at `FEATURE_DIR/checklists/requirements.md` with a fresh one using the checklist template structure. Since the spec was just modified, previous checklist states are no longer valid — always regenerate and re-validate from scratch:

   ```markdown
   # Specification Quality Checklist: [FEATURE NAME]

   **Purpose**: Validate specification completeness and quality after change
   **Updated**: [DATE]
   **Feature**: [Link to spec.md]

   ## Content Quality

   - [ ] No implementation details (languages, frameworks, APIs)
   - [ ] Focused on user value and business needs
   - [ ] Written for non-technical stakeholders
   - [ ] All mandatory sections completed

   ## Requirement Completeness

   - [ ] No [NEEDS CLARIFICATION] markers remain
   - [ ] Requirements are testable and unambiguous
   - [ ] Success criteria are measurable
   - [ ] Success criteria are technology-agnostic (no implementation details)
   - [ ] All acceptance scenarios are defined
   - [ ] Edge cases are identified
   - [ ] Scope is clearly bounded
   - [ ] Dependencies and assumptions identified

   ## Change Quality

   - [ ] Change is consistent with existing spec structure
   - [ ] Change does not contradict unmodified sections
   - [ ] Change log entry accurately summarizes modifications
   - [ ] Modified sections remain internally consistent
   - [ ] New/modified requirements are testable and unambiguous
   - [ ] New/modified success criteria are measurable and technology-agnostic
   - [ ] No implementation details introduced in modifications

   ## Feature Readiness

   - [ ] All functional requirements have clear acceptance criteria
   - [ ] User scenarios cover primary flows
   - [ ] Feature meets measurable outcomes defined in Success Criteria
   - [ ] No implementation details leak into specification

   ## Notes

   - Items marked incomplete require spec updates before `/speckit-clarify` or `/speckit-change-plan`
   ```

b. **Run Validation Check**: Review the modified spec against each checklist item:
   - For each item, determine if it passes or fails
   - Document specific issues found (quote relevant spec sections)

c. **Handle Validation Results**:

   - **If all items pass**: Mark checklist complete and proceed to the Completion Report

   - **If items fail (excluding [NEEDS CLARIFICATION])**:
     1. List the failing items and specific issues
     2. Update the spec to address each issue
     3. Re-run validation until all items pass (max 3 iterations)
     4. If still failing after 3 iterations, document remaining issues in checklist notes and warn user

   - **If [NEEDS CLARIFICATION] markers remain**:
     1. Extract all [NEEDS CLARIFICATION: ...] markers from the spec
     2. **LIMIT CHECK**: If more than 3 markers exist, keep only the 3 most critical (by scope/security/UX impact) and make informed guesses for the rest
     3. For each clarification needed (max 3), present options to user in this format:

        ```markdown
        ## Question [N]: [Topic]

        **Context**: [Quote relevant spec section]

        **What we need to know**: [Specific question from NEEDS CLARIFICATION marker]

        **Suggested Answers**:

        | Option | Answer | Implications |
        |--------|--------|--------------|
        | A      | [First suggested answer] | [What this means for the feature] |
        | B      | [Second suggested answer] | [What this means for the feature] |
        | C      | [Third suggested answer] | [What this means for the feature] |
        | Custom | Provide your own answer | [Explain how to provide custom input] |

        **Your choice**: _[Wait for user response]_
        ```

     4. **CRITICAL - Table Formatting**: Ensure markdown tables are properly formatted:
        - Use consistent spacing with pipes aligned
        - Each cell should have spaces around content: `| Content |` not `|Content|`
        - Header separator must have at least 3 dashes: `|--------|`
        - Test that the table renders correctly in markdown preview
     5. Number questions sequentially (Q1, Q2, Q3 - max 3 total)
     6. Present all questions together before waiting for responses
     7. Wait for user to respond with their choices for all questions (e.g., "Q1: A, Q2: Custom - [details], Q3: B")
     8. Update the spec by replacing each [NEEDS CLARIFICATION] marker with the user's selected or provided answer
     9. Re-run validation after all clarifications are resolved

d. **Update Checklist**: After each validation iteration, update the checklist file with current pass/fail status

## Completion Report

Report completion to the user with:
- `FEATURE_DIR` — the feature directory path
- `SPEC_FILE` — the spec file path
- A summary of what was modified and which sections were affected
- Checklist results summary
- Readiness for the next phase (`/speckit-clarify` or `/speckit-change-plan`)

**NOTE**: This command does **not create a new spec directory**. All changes are recorded in the existing feature spec. When on a non-feature branch, a new git branch is automatically created (without a matching spec directory — `.specify/feature.json` keeps the link to the original `FEATURE_DIR`). Git history will track every modification to spec.md.

## Quick Guidelines

- This command is an **incremental modification** tool, not a **new feature** tool
- The output is a modification to spec.md, not a new file
- When on a non-feature branch, a new feature branch is automatically created to isolate the change
- No new spec directory is created — `.specify/feature.json` bridges the new branch to the existing spec directory
- All changes modify the spec body directly; the Change Log entry is always a brief summary
- Always fully understand the existing spec.md content before making modifications
- Change descriptions should be written within the context of the existing feature — do not repeat what's already documented

### Writing Principles

- Focus on **WHAT** users need and **WHY**
- Avoid HOW to implement (no tech stack, APIs, code structure)
- Written for business stakeholders, not developers
- DO NOT create any checklists that are embedded in the spec. That will be a separate command

### Section Requirements

- **Mandatory sections**: Must be completed for every feature
- **Optional sections**: Include only when relevant to the feature
- When a section doesn't apply, remove it entirely (don't leave as "N/A")
- All modifications must preserve the spec template's section order and headings

### For AI Generation

When modifying this spec from a change description:

1. **Make informed guesses**: Use context, the existing spec content, and industry standards to fill gaps
2. **Document assumptions**: Record reasonable defaults in the Assumptions section
3. **Limit clarifications**: Maximum 3 [NEEDS CLARIFICATION] markers - use only for critical decisions that:
   - Significantly impact feature scope or user experience
   - Have multiple reasonable interpretations with different implications
   - Lack any reasonable default
4. **Prioritize clarifications**: scope > security/privacy > user experience > technical details
5. **Think like a tester**: Every vague requirement should fail the "testable and unambiguous" checklist item
6. **Common areas needing clarification** (only if no reasonable default exists):
   - Feature scope and boundaries (include/exclude specific use cases)
   - User types and permissions (if multiple conflicting interpretations possible)
   - Security/compliance requirements (when legally/financially significant)

**Examples of reasonable defaults** (don't ask about these):

- Data retention: Industry-standard practices for the domain
- Performance targets: Standard web/mobile app expectations unless specified
- Error handling: User-friendly messages with appropriate fallbacks
- Authentication method: Standard session-based or OAuth2 for web apps
- Integration patterns: Use project-appropriate patterns (REST/GraphQL for web services, function calls for libraries, CLI args for tools, etc.)

### Success Criteria Guidelines (for changes that add/modify success criteria)

Success criteria must be:

1. **Measurable**: Include specific metrics (time, percentage, count, rate)
2. **Technology-agnostic**: No mention of frameworks, languages, databases, or tools
3. **User-focused**: Describe outcomes from user/business perspective, not system internals
4. **Verifiable**: Can be tested/validated without knowing implementation details

Include both quantitative metrics (time, performance, volume) and qualitative measures (user satisfaction, task completion).

**Good examples**:

- "Users can complete checkout in under 3 minutes"
- "System supports 10,000 concurrent users"
- "95% of searches return results in under 1 second"
- "Task completion rate improves by 40%"

**Bad examples** (implementation-focused):

- "API response time is under 200ms" (too technical, use "Users see results instantly")
- "Database can handle 1000 TPS" (implementation detail, use user-facing metric)
- "React components render efficiently" (framework-specific)
- "Redis cache hit rate above 80%" (technology-specific)

## Done When

- [ ] spec.md updated with change modifications and Change Log entry appended
- [ ] Specification validated against quality checklist
- [ ] Checklist file updated with pass/fail status
- [ ] Completion reported to user with feature directory, spec file path, modification summary, and checklist results

## Relationship to Other Commands

| Command | Purpose | Relationship |
|---------|---------|--------------|
| `/speckit-specify` | Create a new feature with a full spec suite | Complementary: use specify for new features, change-specify for modifications |
| `/speckit-change-plan` | Incrementally update an existing plan.md | Run after change-specify to update the implementation plan |
| `/speckit-change-tasks` | Incrementally update an existing tasks.md | Run after change-plan to update the task list |
| `/speckit-implement` | Execute the task list | Run after change-tasks to implement per the updated tasks.md |