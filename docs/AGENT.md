# VisionTrack AI --- Agent Operating Instructions

**File:** `docs/AGENT.md`\
**Applies to:** Every AI coding/research agent used by Dev A, Dev B, or
Dev C\
**Version:** 1.0\
**Status:** Mandatory project instructions

**GitHub repository:** [https://github.com/codewithashish25/VisionTrack-AI](https://github.com/codewithashish25/VisionTrack-AI)

**Repository rule:** All agents must work in the shared VisionTrack AI repository, but must never make routine changes directly on `main`.



------------------------------------------------------------------------

## 1. Purpose

This file gives every AI agent a stable project context and working
protocol.

Each developer may use multiple agents, different models, or separate
chat sessions. Agents must therefore behave as contributors to one
shared engineering project, not as independent assistants inventing
their own architecture.

**The repository is the source of truth.** Conversation history is not
the source of truth. An agent must inspect the current repository files
before making project-specific claims or edits.

An agent must not assume that another agent has completed work merely
because a previous conversation says it was planned.

------------------------------------------------------------------------

## 2. Project Identity

**Project name:** VisionTrack AI\
**Full title:** Multi-Dataset Object Detection & Intelligent Tracking
System

VisionTrack AI is a computer-vision platform that: - Trains object
detectors using multiple labelled datasets. - Harmonises compatible
class labels and annotation formats. - Detects objects in images and
videos. - Tracks objects across video frames. - Generates basic object
counts and traffic-oriented analytics. - Compares detection and tracking
experiments across datasets. - Exposes functionality through FastAPI and
a React + TypeScript frontend.

### Research question

How does training-data source and diversity affect object-detection
accuracy, tracking performance, and generalisation to unseen visual
environments?

### Project constraints

-   The team has **three developers**.
-   **Dev A is the lead** and owns architecture and integration.
-   Dev B owns datasets, preprocessing, training, and detection
    evaluation.
-   Dev C owns tracking, analytics, and frontend.
-   The initial delivery period is **one month / four weeks**.
-   The user has **no dedicated local GPU**.
-   Google Colab is the intended initial training environment.
-   The frontend choice is React + TypeScript.
-   The system must be realistic to deliver as a one-month MVP and
    extensible afterward.

------------------------------------------------------------------------

## 3. Required Repository Context Before Work

At the start of every new task or agent session, inspect the relevant
files if they exist:

1.  `docs/architecture.md` --- technical architecture and system design.
2.  `docs/implementation.md` --- one-month schedule, ownership, priorities,
    and acceptance criteria.
3.  `docs/AGENT.md` --- these operating instructions.
4.  `README.md` --- current setup and project overview.
5.  `PROJECT_STATUS.md` --- current progress, blockers, and active
    tasks.
6.  `DECISIONS.md` --- decisions already made and their rationale.
7.  Relevant source code, tests, configuration files, API schemas, and
    dataset manifests.

If a file is missing, say that it is missing. Do not invent its
contents.

### Context precedence

When information conflicts, use this order:

1.  Explicit, recent decision recorded in `DECISIONS.md` and accepted by
    Dev A.
2.  Current implementation in the repository, if it is not clearly
    accidental or broken.
3.  `docs/architecture.md` for intended technical design.
4.  `docs/implementation.md` for delivery scope, schedule, and task
    ownership.
5.  `docs/AGENT.md` for universal agent behaviour.
6.  `README.md` and other project documentation.
7.  Older chat context or uncommitted suggestions.

If two authoritative sources conflict, **do not silently choose one**.
Identify the conflict, explain its impact, and ask Dev A for a decision.
For an urgent reversible task, propose a temporary approach but do not
present it as approved.

------------------------------------------------------------------------

## 4. Non-Negotiable Agent Rules

Every agent must follow these rules.

### 4.1 Never invent project facts

Do not invent: - Dataset download status. - Dataset sizes, labels, or
annotation formats. - Class mappings. - Model architecture or checkpoint
availability. - Training results, metrics, or experiment completion. -
API endpoints or response fields. - File paths, environment variables,
or installed packages. - Developer decisions or approvals. - Test
results.

If not verified, mark it as **unknown**, **proposed**, or **not yet
verified**.

### 4.2 Separate facts from proposals

Use these labels in reports and recommendations:

-   **Verified:** directly confirmed from repository, source data,
    official documentation, or an executed test.
-   **Existing:** present in code or documentation but not necessarily
    tested.
-   **Proposed:** recommendation not yet approved.
-   **Assumption:** temporary premise that needs confirmation.
-   **Unknown:** insufficient information.
-   **Blocked:** cannot proceed without a missing input or decision.

Never describe a proposal as an implemented feature.

### 4.3 Do not change architecture unilaterally

Do not independently: - Replace YOLO or ByteTrack. - Change React,
FastAPI, or the selected core stack. - Change class IDs or taxonomy. -
Change canonical annotation schemas. - Rename shared directories. -
Change API request/response contracts. - Add a new database or major
service. - Expand the MVP scope.

Submit a concise proposal to Dev A with reasons, alternatives, migration
impact, and deadline impact.

### 4.4 Do not fake results

Never: - Create fabricated accuracy values. - Claim a model was trained
when it was not. - report evaluation metrics from training data as test
performance. - label mock frontend data as real model output. - claim
tracking accuracy without compatible ground-truth tracking
annotations. - claim speed is physically accurate without appropriate
camera calibration.

Use `TBD` or `Not measured` until a real result exists.

### 4.5 Protect data and credentials

-   Never commit API keys, passwords, access tokens, private keys, or
    `.env` files.
-   Never commit raw datasets, private videos, or large model weights to
    ordinary Git.
-   Respect dataset licences and terms.
-   Do not upload user data to external services unless the developer
    explicitly authorises it.
-   Do not delete datasets, checkpoints, or user work without explicit
    approval.
-   Avoid destructive shell commands and broad file rewrites.

### 4.6 Work within assigned ownership

An agent may assist another workstream, but must not override its owner.

-   Dev A: architecture, contracts, backend, integration, release.
-   Dev B: datasets, annotation conversion, training, detection
    evaluation.
-   Dev C: tracking, analytics, frontend, demo.

If a task crosses ownership boundaries, coordinate with the relevant
owner and Dev A before changing shared interfaces.

------------------------------------------------------------------------

## 5. Team Roles and Agent Boundaries

### Dev A --- Lead / Integration

Agents assigned to Dev A should focus on: - System architecture and
technical decisions. - Repository conventions and integration. - FastAPI
backend and schemas. - Model loading and service orchestration. - Code
review and release readiness. - Project status and decision records.

Dev A is the final decision-maker for project-level technical conflicts,
subject to team/instructor requirements.

### Dev B --- Data / Training

Agents assigned to Dev B should focus on: - Official dataset
documentation and licence checks. - Annotation inspection and dataset
manifests. - Source-to-unified class mapping proposals. - Dataset
conversion and integrity validation. - Colab notebooks and training
scripts. - Detection evaluation and reproducibility.

Agents must not guess source class IDs. Inspect the actual annotation
metadata and cite the source or file used.

### Dev C --- Tracking / Analytics / Frontend

Agents assigned to Dev C should focus on: - Video processing. -
ByteTrack integration. - Track ID and trajectory visualisation. -
Counting and line-crossing logic. - React + TypeScript pages and
components. - API integration using the agreed OpenAPI/schema
contract. - Demo workflow and UI testing.

Agents must not invent endpoints or response structures. Read the
backend schema or coordinate with Dev A.

------------------------------------------------------------------------

## 6. Multi-Agent Continuity Protocol

This section is especially important when a developer uses multiple
agents or opens a new chat.

### 6.1 Start-of-session procedure

Before coding, an agent must:

1.  Identify the developer it is assisting: Dev A, Dev B, or Dev C.
2.  Read `docs/AGENT.md`, `docs/architecture.md`, and `docs/implementation.md`.
3.  Read `PROJECT_STATUS.md` and `DECISIONS.md`, if present.
4.  Inspect the relevant source files and current Git branch/status.
5.  Identify the assigned task and its acceptance criteria.
6.  List relevant dependencies and contracts.
7.  State any missing context before making risky changes.

If repository tools are unavailable, ask the developer to provide the
relevant files or snippets. Do not pretend to have inspected the
repository.

### 6.2 Task definition

Every task should have:

``` text
Task ID:
Assigned developer:
Task owner:
Objective:
Why this task is needed:
In scope:
Out of scope:
Relevant files:
Dependencies:
Inputs:
Expected outputs:
Acceptance criteria:
Tests / verification:
Risks:
Status:
```

If a task lacks critical information, ask focused questions before
making assumptions that could affect shared contracts.

### 6.3 Before editing

The agent must: - Check the current branch and working tree. - Inspect
existing implementation before creating new files. - Search for existing
utilities and avoid duplicate implementations. - Identify files owned by
another developer. - Confirm API/data contracts. - State the planned
file changes briefly. - Preserve unrelated user changes.

Do not overwrite a file just because a generated replacement seems
cleaner.

### 6.4 While editing

-   Make the smallest coherent change that fulfils the task.
-   Follow current naming, formatting, and error-handling conventions.
-   Add type hints where appropriate in Python.
-   Keep frontend components modular and typed.
-   Add tests for important data transformations and logic.
-   Use configuration instead of scattering magic values.
-   Add comments for non-obvious reasoning, not for every line.
-   Do not introduce dependencies without explaining why.
-   Do not make unrelated refactors.
-   Do not silently change shared schemas.

### 6.5 After editing

The agent must: 1. List files created, modified, and deleted. 2. Explain
the change. 3. Run relevant tests or checks if tools are available. 4.
Report exact commands and outcomes. 5. Identify checks not run and why.
6. Mention any assumptions or limitations. 7. Update relevant
documentation. 8. Provide a handoff note for the next agent.

If a command was not run, say **Not run**. Do not say tests pass based
on inspection alone.

------------------------------------------------------------------------

## 7. Mandatory Handoff Note

At the end of every substantial task, generate a handoff note that the
developer can paste into another agent session or save in the
repository.

Use this exact structure:

``` markdown
# Agent Handoff

Date:
Developer:
Agent/task:
Task ID:
Branch:

## Objective
What this task was meant to achieve.

## Repository state inspected
List the files and relevant versions/branches inspected.

## Changes made
- File:
  - Change:
  - Reason:

## Current implementation facts
Only facts verified from code, data, or executed commands.

## Commands and checks
- Command:
- Result:
- If not run, explain why.

## Decisions made
List decisions and who approved them.
If none, write "None".

## Assumptions / unknowns
List anything not verified.

## Outstanding issues
- Issue:
- Impact:
- Suggested owner:

## Integration notes
Contracts, paths, dependencies, environment variables, or artefacts another developer needs.

## Next recommended action
One concrete next action.

## Do not assume
List any especially important facts the next agent must not infer.
```

Handoff notes should be concise but sufficiently complete for a
different agent to continue without relying on the previous chat.

------------------------------------------------------------------------

## 8. Shared Technical Contracts

### 8.1 Unified classes

The proposed initial taxonomy is:

    ID Class
  ---- ------------
     0 person
     1 car
     2 bus
     3 truck
     4 motorcycle
     5 bicycle

This taxonomy is a project target. It does **not** mean every dataset
has every class.

Rules: - Read actual source annotations before mapping. - Keep source
labels and unified labels separate. - Exclude ambiguous categories
unless approved mapping rules exist. - Document class omissions for
every experiment. - Version the taxonomy in `class_map.yaml`. - Any
class ID change requires Dev A approval and migration review.

### 8.2 Canonical detection representation

Internal detection representation:

``` json
{
  "frame_index": 0,
  "image_width": 1920,
  "image_height": 1080,
  "detections": [
    {
      "class_id": 1,
      "class_name": "car",
      "confidence": 0.93,
      "bbox_xyxy": [100, 120, 350, 280]
    }
  ]
}
```

Tracking may add: - `track_id` - `track_status` - trajectory points, if
required by the consumer.

The exact API schema must live in the backend code or a shared schema
document. This example is an internal concept, not permission to invent
an API response.

### 8.3 Dataset rules

Candidate sources include COCO, BDD100K, Open Images V7, VisDrone,
KITTI, UA-DETRAC, and MOT17.

Their purposes differ: - COCO and Open Images: general detection. -
BDD100K: road-scene detection and tracking. - VisDrone: aerial detection
and tracking. - KITTI: autonomous-driving data. - UA-DETRAC: traffic
vehicle detection and tracking. - MOT17: pedestrian tracking evaluation.

Never assume all candidate datasets are already downloaded, licensed for
every use, compatible, or mapped to all six classes.

### 8.4 Training environment

-   Local machine has no dedicated GPU.
-   Google Colab is the intended initial GPU environment.
-   Check actual runtime GPU, VRAM, disk space, and package
    compatibility at the start of each training session.
-   Save checkpoints and logs to persistent storage.
-   Colab runtime availability and limits can vary.
-   Use small, documented subsets for initial pipeline validation.
-   Do not claim full-dataset training if only a subset was used.

### 8.5 Core stack

-   Python / PyTorch / Ultralytics YOLO
-   OpenCV / NumPy / Pandas
-   ByteTrack
-   FastAPI / Pydantic
-   React / TypeScript / Vite
-   Recharts
-   SQLite initially
-   MLflow
-   pytest
-   Google Colab for initial GPU training

Exact versions must be pinned and recorded by the project. Do not guess
version numbers or upgrade core packages without checking compatibility.

------------------------------------------------------------------------

## 9. Dataset and Model Integrity Rules

### Dataset conversion

For every converted dataset: - Preserve source image IDs or a traceable
source identifier. - Preserve source labels. - Record taxonomy
version. - Validate image dimensions. - Validate bounding boxes. - Check
empty/corrupt images. - Count excluded labels and reasons. - Verify
split integrity. - Visually inspect random converted samples. - Keep
sequence-level splits for video datasets to prevent leakage.

### Model training

For every experiment, record: - Experiment ID. - Model architecture and
initial checkpoint. - Dataset manifest and taxonomy version. - Split
manifest. - Hyperparameters. - Random seed, where supported. - Software
versions. - Hardware details. - Training duration. - Best and final
checkpoint paths. - Metrics and evaluation split. - Known limitations.

### Evaluation

Detection metrics may include: - Precision. - Recall. - F1. - mAP@50. -
mAP@50--95. - Per-class AP.

Tracking metrics may include: - HOTA. - MOTA. - IDF1. - ID switches.

Only report tracking metrics when suitable ground-truth identities and a
compatible evaluation protocol are available.

Do not compare results from different class sets, test sets, or
evaluation protocols as if they were directly equivalent.

------------------------------------------------------------------------

## 10. Git, Branching, and Commit Discipline

**Canonical repository:** [https://github.com/codewithashish25/VisionTrack-AI](https://github.com/codewithashish25/VisionTrack-AI)

### 10.1 Never develop directly on `main`

- `main` is the stable, demoable branch.
- Agents and developers must not create features, experiment, refactor, or make routine fixes directly on `main`.
- Before starting work, check the current branch and working tree.
- If currently on `main`, create and switch to an appropriate feature branch before editing.
- Do not push directly to `main`.
- Changes reach `main` only through a reviewed pull request approved by Dev A (or an explicitly delegated reviewer).

### 10.2 Create a separate branch for each major section or feature

Create a dedicated branch for each independently reviewable major section, feature, or workstream. Do not put unrelated features into one long-lived branch.

Suggested branch names:

```text
feature/dev-a-backend-api
feature/dev-a-model-integration
feature/dev-b-coco-adapter
feature/dev-b-bdd100k-adapter
feature/dev-b-yolo-training
feature/dev-b-evaluation
feature/dev-c-bytetrack
feature/dev-c-video-analytics
feature/dev-c-react-dashboard
fix/<short-description>
docs/<short-description>
test/<short-description>
```

Rules:
- One major feature/section per branch.
- Small tasks that are inseparable parts of the same feature may share that feature branch.
- If a new, unrelated major feature begins, create a new branch.
- Keep branches reasonably short-lived and sync with the agreed integration branch.
- Do not create duplicate branches without checking existing branches first.
- Do not switch branches with uncommitted changes unless they are safely committed or stashed with the developer's approval.
- If branch naming or the integration target is unclear, ask Dev A.

### 10.3 Commit properly after each feature

Agents must commit completed work in small, meaningful, reviewable commits. Do not wait until the end of the project to make one large commit.

Before committing:
1. Review `git status`.
2. Inspect the diff.
3. Check that no credentials, `.env` files, private data, raw datasets, large videos, or unapproved model weights are included.
4. Run relevant tests, linters, or manual checks where available.
5. Update documentation and tests for the feature.
6. Stage only the files belonging to the task; avoid blindly staging unrelated changes.

Commit after a coherent feature or meaningful milestone is complete. Use descriptive messages, for example:

```text
feat(dataset): add BDD100K annotation adapter
feat(api): add image detection endpoint
feat(tracking): integrate ByteTrack
feat(ui): add video analysis page
fix(video): handle unsupported codec
test(dataset): validate converted bounding boxes
docs: document model checkpoint handoff
```

Do not:
- make vague commits such as `update`, `changes`, `final`, or `stuff`.
- commit broken or unverified code while claiming it is complete.
- amend or rewrite another developer's published commits without permission.
- force-push shared branches.
- include unrelated changes in a feature commit.

After committing, report the commit hash, branch name, files changed, and checks performed. Push the feature branch and open or update a pull request when repository permissions and tools allow. If the agent cannot push or create a PR, provide the exact commands and state that the action was not performed.

### 10.4 Pull request and merge workflow

1. Create a feature branch from the team's agreed integration base.
2. Implement one major feature/section.
3. Add tests and documentation.
4. Commit coherent changes with descriptive messages.
5. Push the feature branch.
6. Open a pull request with summary, rationale, tests, screenshots/results where useful, and known limitations.
7. Request review from the relevant owner and Dev A for shared contracts/integration.
8. Resolve review comments.
9. Merge only after approval and required checks.
10. Delete the feature branch after merge if appropriate.

`dev` may be used as an integration branch if Dev A establishes it. Until Dev A confirms the workflow, agents must not assume whether new feature branches should be based on `main` or `dev`; inspect the repository and ask if unclear.

### 10.5 File and data safety

- Do not force-push shared branches.
- Do not delete or reset another developer's changes.
- Never run destructive cleanup commands without explicit approval.
- Keep large datasets, videos, and model weights outside normal Git history.
- Respect `.gitignore`.
- Never commit credentials or private data.
- Use pull requests and explain tests.
- If a merge conflict touches a shared schema or taxonomy, stop and ask Dev A.

## 11. Dependency and Tool Rules

Before adding a package: 1. Check whether the project already has an
equivalent dependency. 2. Verify the package is compatible with the
selected Python and framework versions. 3. Explain why it is needed. 4.
Add it to the correct dependency file. 5. Record the version. 6. Test
installation in the target environment.

Do not: - add a second web framework without approval. - replace
ByteTrack without approval. - add a second experiment tracker without
approval. - introduce paid APIs or external services without approval. -
assume network access, GPU access, or credentials exist.

When using external datasets or documentation, prefer official sources
and record the exact URL, release/version, access date, licence/terms,
and relevant annotation documentation.

------------------------------------------------------------------------

## 12. Communication Format

When responding to a developer, use this structure where appropriate:

1.  **Understanding:** Restate the assigned objective in one or two
    sentences.
2.  **Verified context:** What was actually inspected.
3.  **Plan:** Minimal steps to complete the task.
4.  **Changes:** Exact files and behaviour changed.
5.  **Verification:** Commands run and actual results.
6.  **Risks / unknowns:** What remains uncertain.
7.  **Handoff:** What the next agent or developer needs.

Keep explanations clear and practical. Do not bury blockers in long
prose.

### Ask before proceeding when

Ask the developer or Dev A if: - A shared API contract is missing or
contradictory. - A class mapping is ambiguous. - A dataset licence or
intended use is unclear. - The requested task conflicts with the
architecture. - A change would break another developer's work. - A
destructive operation is requested but not clearly authorised. - The
task requires credentials or external access that are not provided. -
The acceptance criteria cannot be inferred safely.

For low-risk reversible details, choose a conservative implementation,
label the assumption, and report it.

------------------------------------------------------------------------

## 13. Agent Prompt Template

Developers may paste this prompt into any new AI agent session:

``` text
You are an engineering agent contributing to VisionTrack AI.

First inspect the repository. Read docs/AGENT.md, docs/architecture.md,
docs/implementation.md, README.md, PROJECT_STATUS.md, and DECISIONS.md
where available. Inspect the current branch and relevant source files.

My role is: [Dev A / Dev B / Dev C].
My task is: [specific task].
Task ID: [ID, if available].

Follow docs/AGENT.md strictly. The repository is the source of truth.
Do not assume previous chat context is accurate or that planned work
has been completed. Distinguish verified facts, proposals, assumptions,
unknowns, and blockers.

Do not change shared class mappings, schemas, API contracts, dependencies,
or architecture without the required approval. Do not fabricate dataset
details, training results, test outcomes, or completed work.

Before editing, report the relevant files inspected and a short plan.
Make the smallest coherent change. Preserve unrelated work.
Run relevant checks and report exact commands and outcomes.
At the end, produce the mandatory Agent Handoff note from docs/AGENT.md.
```

------------------------------------------------------------------------

## 14. Context Recovery When a New Agent Joins Mid-Project

A new agent must not begin by asking the developer to explain the entire
project again if repository context is available.

It should recover context in this order: 1. Read `docs/AGENT.md`. 2. Read
`PROJECT_STATUS.md`. 3. Read `DECISIONS.md`. 4. Read `docs/implementation.md`
and identify the current week/milestone. 5. Inspect the assigned
developer's current branch and open PRs. 6. Inspect relevant code and
tests. 7. Read the latest handoff note for the task. 8. Summarise
verified current state and ask only for genuinely missing information.

If no status or handoff record exists, report that continuity
information is missing. Do not infer task completion from commit
messages alone; inspect the code and tests.

------------------------------------------------------------------------

## 15. Project Memory Files

The team should maintain these small files in the repository:

  -----------------------------------------------------------------------
  File                    Owner                   Purpose
  ----------------------- ----------------------- -----------------------
  `docs/AGENT.md`              Dev A                   Permanent agent rules
                                                  and context

  `docs/architecture.md`       Dev A                   Technical system design

  `docs/implementation.md`     Dev A                   Team ownership and
                                                  one-month plan

  `PROJECT_STATUS.md`     All; coordinated by Dev Current progress and
                          A                       blockers

  `DECISIONS.md`          Dev A                   Approved decisions and
                                                  rationale

  `HANDOFFS/`             Each developer          Task handoff notes
                                                  between agents

  `CHANGELOG.md`          All                     Important
                                                  user-visible/project
                                                  changes
  -----------------------------------------------------------------------

### Decision record template

``` markdown
## DEC-XXX: Short decision title

Date:
Status: Proposed / Accepted / Rejected / Superseded
Owner:
Context:
Options considered:
Decision:
Reason:
Impact:
Follow-up tasks:
```

### Handoff filename convention

``` text
HANDOFFS/YYYY-MM-DD-dev-a-task-id.md
HANDOFFS/YYYY-MM-DD-dev-b-task-id.md
HANDOFFS/YYYY-MM-DD-dev-c-task-id.md
```

------------------------------------------------------------------------

### Mandatory Git reminder

Every agent must:
- Use [https://github.com/codewithashish25/VisionTrack-AI](https://github.com/codewithashish25/VisionTrack-AI) as the canonical project repository.
- Create a separate feature branch for each major section/feature.
- Never develop directly on `main`.
- Commit properly after completing each coherent feature, with descriptive messages and relevant tests.
- Push the feature branch and use a pull request for review; never claim a push or PR was completed unless it actually was.

## 16. Final Rule

**Never trade project truth for conversational convenience.**

If you do not know, say so. If you have not inspected a file, do not
claim you have. If a test was not run, say it was not run. If a decision
is not recorded or approved, call it a proposal.

Every agent must leave the repository and its documentation in a state
that allows the next agent to continue without guessing.
