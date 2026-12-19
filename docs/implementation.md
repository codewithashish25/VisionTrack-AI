# VisionTrack AI --- One-Month Implementation Plan

**Project:** Multi-Dataset Object Detection & Intelligent Tracking
System\
**Duration:** 4 weeks (1 month)\
**Team:** 3 developers\
**Document version:** 1.0\
**Status:** Execution plan\
**Architecture reference:** `docs/architecture.md`\
**Team agent instructions:** `docs/AGENT.md`

------------------------------------------------------------------------

## 1. Delivery Goal

Deliver a working, demonstrable VisionTrack AI MVP in one month, with a
clear path to extend it into a larger portfolio project.

The one-month target is **not** to train on every large dataset listed
in `docs/architecture.md` or to implement every proposed feature. The target
is a reproducible end-to-end pipeline with:

1.  At least two labelled dataset sources inspected and prepared using
    documented class mappings.
2.  One trained YOLO detection baseline using Google Colab.
3.  A second controlled training experiment on a different dataset or a
    documented compatible subset.
4.  Image and video detection.
5.  ByteTrack-based object tracking on video.
6.  Basic object counting / line-crossing analytics.
7.  A small React + TypeScript interface connected to a FastAPI backend.
8.  Evaluation results, setup instructions, and a demo.

The scope must be reduced rather than delivering a fragile system.
Advanced speed estimation, large-scale training, cloud deployment, and
sophisticated congestion prediction are stretch goals.

## 2. Team and Responsibilities

There are three developers. Dev A is the technical lead and integration
owner. Dev B and Dev C own separate workstreams.

### Dev A --- Lead Developer / System Integration

**Primary ownership** - Technical direction and architecture
decisions. - Repository setup, branch strategy, coding standards, and
shared configuration. - Define and approve the common data contract and
class taxonomy. - Own backend structure and API contracts. - Integrate
detection, tracking, analytics, and frontend. - Review pull requests and
resolve cross-workstream conflicts. - Maintain project status, risks,
and final release.

**Implementation tasks** - Create repository skeleton and Python
environment. - Define `class_map.yaml`, dataset manifest schema, API
response schemas. - Create FastAPI app and health/model/job endpoints. -
Integrate detector and tracker service interfaces. - Coordinate Colab
training and checkpoint handoff. - Ensure the final application can run
from documented instructions. - Own final report architecture and
integration sections.

**Must not** - Rewrite another developer's module without
coordinating. - silently change class IDs, API schemas, or folder
conventions. - accept an untested integration merely to meet a date.

### Dev B --- Dataset and Model Training Engineer

**Primary ownership** - Dataset research, acquisition, annotation
inspection, preprocessing, and validation. - Dataset adapters and class
harmonisation. - Colab training notebooks/scripts. - YOLO training
experiments and checkpoint packaging. - Detection evaluation and
experiment reports.

**Implementation tasks** - Verify access, licences/terms, annotation
formats, and splits for selected datasets. - Start with a manageable
COCO subset and BDD100K detection subset, subject to availability. -
Implement conversion into the project's canonical annotation format and
YOLO format. - Generate class counts and annotation visualisations. -
Train baseline YOLO model in Colab. - Run a second controlled experiment
on another compatible dataset. - Export model checkpoint, training
config, metrics, package versions, and run notes. - Document known class
omissions and dataset limitations.

**Must not** - claim all datasets share the same classes. - merge labels
based only on similar names. - use test data for training or tuning. -
commit large datasets or checkpoints to ordinary Git.

### Dev C --- Tracking, Analytics, and Frontend Engineer

**Primary ownership** - Video processing and tracking integration. -
Basic analytics. - React + TypeScript dashboard. - Frontend-backend
integration support. - Demo preparation for user-facing features.

**Implementation tasks** - Implement video input/output utilities or
coordinate the service interface with Dev A. - Integrate ByteTrack
through the selected supported library/API. - Render persistent track
IDs and optional trails. - Implement class counts and configurable
line-crossing counts. - Build React pages for image detection, video
analysis, tracking results, and experiment metrics. - Connect the
frontend to the agreed FastAPI endpoints. - Create a short demo flow and
capture screenshots/video.

**Must not** - invent backend endpoints or response fields. - build UI
around mock data without clearly labelling it as mock. - claim tracking
evaluation results without compatible ground-truth IDs.

### Shared responsibilities

All developers: - Follow `docs/AGENT.md`. - Keep their branch updated with
`main`. - Add or update tests for their changes. - Update documentation
when contracts or setup change. - Report blockers early. - Review at
least one other developer's work each week. - Never commit secrets,
private videos, datasets, or generated model weights unless explicitly
approved.

------------------------------------------------------------------------

## 3. Scope and Priority

### P0 --- Required for the one-month MVP

-   Repository and environment setup.
-   Versioned six-class taxonomy, with only verified mappings populated.
-   At least two dataset sources inspected; at least one converted
    dataset usable for training.
-   Dataset validation report and visual annotation check.
-   One YOLO baseline checkpoint trained in Colab.
-   One additional controlled training run or fine-tuning experiment.
-   Image inference.
-   Video inference.
-   ByteTrack tracking demo.
-   Basic object counts and line crossing.
-   FastAPI backend.
-   React + TypeScript interface.
-   Evaluation report and demo.

### P1 --- Complete if P0 is stable

-   Combined-dataset training experiment.
-   Experiment comparison charts.
-   Dataset Manager page.
-   Persistent processing-job history.
-   Better error handling and progress feedback.
-   Tracking metric evaluation on a suitable tracking dataset.

### P2 --- Stretch goals; do not block MVP

-   Open Images or Objects365 at large scale.
-   Multiple camera streams.
-   Calibrated speed estimation.
-   Advanced congestion modelling.
-   Authentication and multi-user support.
-   Cloud deployment.
-   PostgreSQL migration.
-   Dockerised production deployment.

------------------------------------------------------------------------

## 4. Four-Week Schedule

### Week 1 --- Foundation, contracts, and dataset feasibility

**Goal:** Everyone can work in parallel against agreed interfaces; first
labelled sample data is understood.

  -----------------------------------------------------------------------
  Owner                   Tasks                   Deliverable
  ----------------------- ----------------------- -----------------------
  Dev A                   Create repository,      Working repo,
                          branch rules, folder    `class_map.yaml`,
                          skeleton, environment   schema docs, API
                          instructions; define    skeleton
                          taxonomy and canonical  
                          schemas; create FastAPI 
                          skeleton and health     
                          endpoint                

  Dev B                   Inspect COCO and        Dataset feasibility
                          BDD100K annotation      report, sample
                          formats; verify         annotation
                          download/access terms;  visualisations
                          obtain small samples;   
                          build dataset audit     
                          notebook/script         

  Dev C                   Scaffold React +        Running frontend shell,
                          TypeScript + Vite app;  tracker integration
                          create page layout and  note
                          API client placeholder; 
                          investigate video       
                          processing/tracker      
                          integration options     
  -----------------------------------------------------------------------

**Week 1 acceptance criteria** - All developers can clone and run the
repository. - Main branch is protected by review where platform settings
allow. - The class taxonomy and canonical annotation schema are
agreed. - Source labels are not mapped until inspected. - At least one
dataset sample can be loaded and visualised. - Frontend starts
locally. - Backend health endpoint responds. - Colab GPU availability
has been checked and recorded.

**Gate 1 decision:** If full dataset downloads are impractical, use
documented subsets. Do not delay the project waiting for a large
download.

### Week 2 --- Dataset pipeline and baseline detector

**Goal:** Produce a valid training dataset and a first working detection
model.

  -----------------------------------------------------------------------
  Owner                   Tasks                   Deliverable
  ----------------------- ----------------------- -----------------------
  Dev A                   Finalise API schemas;   Agreed API contract,
                          implement model         image inference
                          registry/loading        integration
                          interface; review       
                          dataset contract; add   
                          basic image inference   
                          endpoint once model is  
                          available               

  Dev B                   Implement dataset       Processed dataset
                          adapter/conversion;     manifest, validation
                          filter verified         report, baseline
                          classes; validate boxes checkpoint and metrics
                          and splits; train first 
                          YOLO baseline in Colab  

  Dev C                   Implement image         Image detection UI,
                          upload/results UI;      tracker service
                          prepare video display   prototype
                          component; implement    
                          initial tracking        
                          service wrapper against 
                          agreed detector output  
                          contract                
  -----------------------------------------------------------------------

**Week 2 acceptance criteria** - Converted labels visually match source
annotations. - Invalid boxes and unsupported labels are counted and
reported. - Train/validation/test split handling is documented. - At
least one baseline model checkpoint exists. - Image inference works
through a Python service or API. - Frontend can display returned image
detections.

**Gate 2 decision:** If training is blocked by compute or data access,
use a small subset and a suitable pretrained checkpoint for pipeline
integration. Clearly label pretrained-demo results separately from
project-trained results.

### Week 3 --- Tracking, second experiment, and application integration

**Goal:** Complete the end-to-end detection and tracking workflow and
obtain comparable experiments.

  -----------------------------------------------------------------------
  Owner                   Tasks                   Deliverable
  ----------------------- ----------------------- -----------------------
  Dev A                   Integrate backend       Integrated FastAPI
                          services; implement     image/video pipeline
                          video job lifecycle;    
                          add validation/error    
                          handling; coordinate    
                          checkpoint packaging    

  Dev B                   Run second              Second checkpoint/run,
                          dataset-specific        comparison table and
                          experiment or           plots
                          controlled fine-tuning; 
                          evaluate on fixed       
                          validation/test data;   
                          prepare metrics and     
                          experiment metadata     

  Dev C                   Integrate ByteTrack;    Working video tracking
                          show track IDs/trails;  and analytics UI
                          implement class counts  
                          and line-crossing;      
                          connect video workflow  
                          to React                
  -----------------------------------------------------------------------

**Week 3 acceptance criteria** - Uploaded video can be processed
end-to-end. - Track IDs are shown on annotated output. - Counts are
derived from detections/tracks and their limitations are documented. -
At least two runs have saved configurations and metrics. - Frontend can
submit a video job and show its status/result. - Integration issues are
logged and assigned.

**Gate 3 decision:** Prioritise reliable video processing and one
tracking demonstration over adding more model architectures or datasets.

### Week 4 --- Evaluation, polish, release, and presentation

**Goal:** Freeze scope, verify the complete workflow, and produce
portfolio-ready evidence.

  -----------------------------------------------------------------------
  Owner                   Tasks                   Deliverable
  ----------------------- ----------------------- -----------------------
  Dev A                   Final integration, bug  Stable MVP release and
                          triage, release tag,    reproducible run
                          setup docs,             instructions
                          architecture/report     
                          review                  

  Dev B                   Final detection         Detection evaluation
                          evaluation, per-class   report and plots
                          metrics, experiment     
                          methodology,            
                          limitations and dataset 
                          attribution             

  Dev C                   UI polish, demo         Demo video,
                          recording, frontend     screenshots, tracking
                          checks, tracking        demonstration
                          examples and            
                          screenshots             
  -----------------------------------------------------------------------

**Week 4 acceptance criteria** - Clean setup instructions are tested by
another team member. - Image and video workflows run from the UI. -
Tracking IDs and analytics are visible. - Detection metrics and
experiment configurations are documented. - Dataset sources and terms
are attributed. - Known limitations are stated honestly. - Final
presentation and demo are ready. - No unresolved P0 bugs remain.

------------------------------------------------------------------------

## 5. Required Interfaces and Contracts

These contracts must be agreed by Dev A and reviewed by Dev B and Dev C
before parallel implementation.

### 5.1 Unified detection output

Use a consistent internal representation regardless of detector library:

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

Tracking adds:

``` json
{
  "track_id": 12,
  "track_status": "active"
}
```

Do not assume that a tracker always returns a valid ID for every
detection. Represent unavailable IDs explicitly.

### 5.2 API contract

Initial endpoints:

  Method   Endpoint                      Owner
  -------- ----------------------------- ---------------
  GET      `/api/health`                 Dev A
  GET      `/api/models`                 Dev A
  POST     `/api/detect/image`           Dev A + Dev B
  POST     `/api/jobs/video`             Dev A + Dev C
  GET      `/api/jobs/{job_id}`          Dev A
  GET      `/api/jobs/{job_id}/result`   Dev A + Dev C
  GET      `/api/experiments`            Dev A + Dev B

Response schemas must be written in the backend and shared with the
frontend. Dev C must not infer response fields from screenshots or
assumptions.

`GET /api/jobs/{job_id}` returns the public `JobStatus` schema: `job_id`,
`job_type` (`video`), `status` (`queued`, `processing`, `completed`, or
`failed`), optional `model_id`, normalized `line_y`, `frames_processed`,
optional `frames_total`, `created_at`, optional `completed_at`, and
optional safe `error`. Unknown IDs return 404. Video jobs require an
available checkpoint; an unknown model ID is rejected at submission. The
SQLite-backed job service exposes
`create_job` and `update_job` for the video-job producer/worker. Local
input and output paths stay internal and are never included in the status
response.

`POST /api/jobs/video` accepts a multipart `file` upload with an AVI, MKV,
MOV, MP4, MPEG, MPG, or WebM filename, up to 500 MiB. A successful upload
returns HTTP 202 and the queued `JobStatus`. An optional `model_id` selects
a checkpoint from the local registry; when omitted, the configured default
is selected. An optional `line_y` form field selects the horizontal counting
line as a normalized frame-height fraction from 0.1 through 0.9 (default
0.5). Both settings are stored with the queued job and returned in its
status. The input is atomically placed
at `artifacts/incoming/{job_id}/input.{extension}`; set
`VISIONTRACK_VIDEO_DIR` to change the storage root. The worker claims jobs
with the atomic `claim_next_job()` service helper and resolves the input
using `video_input_path(job_id)`. The original client filename and local
paths are not returned by the API. Upload submission validates the filename
extension and byte limit; the worker must decode each video and fail the job
with a safe error if its contents are invalid. Separate API and worker
processes must share the same job database and video storage mount.

While processing, the worker updates `frames_processed` every ten decoded
frames and on completion. `frames_total` is included when the video
container reports a positive frame count; it may be absent for videos
without a reliable count. For completed jobs, the worker writes a non-empty annotated MP4 to
`artifacts/exports/{job_id}/annotated.mp4` (override the root with
`VISIONTRACK_OUTPUT_DIR`). The worker accepts videos up to five minutes and
does not preserve source audio. It then calls
`complete_video_job(job_id, VideoJobMetrics(...))`. That helper atomically
writes `result.json` with non-negative integer fields
`frames_processed` (decoded frames processed), `detections_count`
(detections across all frames), and `unique_tracks` (distinct non-null track
IDs), `line_crossings_up`, `line_crossings_down`, and `class_counts` (all
detections grouped by model class), `processing_seconds` (worker time from
model load through annotated-video writing), and `processing_fps` (processed
frames divided by that duration). These runtime fields are optional when
reading older result files. A crossing is counted when a tracked box center
changes sides after clearing a deadband of 1% of frame height (at least two
pixels), reducing repeat counts from small detector jitter. The annotated MP4
draws and labels the selected line and includes short colored trails for
active tracks. Then the job is marked completed. Dev A's
`GET /api/jobs/{job_id}/result` returns the metrics plus a relative
`video_url`; the URL streams the MP4 from
`GET /api/jobs/{job_id}/result/video`. The metadata endpoint returns 409
until completion and 503 when completed-job result files are missing or
invalid.

### 5.3 Model handoff package

Dev B must provide Dev A with: - Checkpoint file in approved storage. -
SHA-256 checksum. - Model architecture/name and library version. - Class
names and class IDs. - Training dataset manifest/version. - Inference
image size and confidence defaults. - Training config and run ID. -
Evaluation metrics. - Known limitations.

Dev A confirms the checkpoint loads before integrating it.

------------------------------------------------------------------------

## 6. Git and Collaboration Workflow

### Branch naming

``` text
main
dev
feature/dev-a-api
feature/dev-b-dataset
feature/dev-b-training
feature/dev-c-tracking
feature/dev-c-frontend
fix/<short-description>
```

### Rules

1.  `main` must remain demoable.
2.  Developers work on their own feature branches.
3.  Use pull requests into `dev`; Dev A reviews cross-module changes.
4.  Merge `dev` into `main` at tested milestones.
5.  Do not force-push shared branches.
6.  Keep commits focused and descriptive.
7.  Never commit `.env`, credentials, raw datasets, large videos, or
    model weights.
8.  Add generated paths and local data directories to `.gitignore`.
9.  Use Git LFS or external storage only after the team agrees on the
    storage method.
10. Every pull request must state what changed, how it was tested, and
    any contract changes.

### Suggested commit style

``` text
feat(dataset): add BDD annotation adapter
feat(api): add image detection endpoint
feat(tracking): integrate ByteTrack
fix(video): handle unsupported codec
docs: update dataset preparation instructions
test(api): add image upload validation tests
```

------------------------------------------------------------------------

## 7. Weekly Team Rituals

**Daily async update** --- each developer posts: - Completed
yesterday. - Planned today. - Blocker or decision needed. - Branch / PR
/ artefact link.

**Twice-weekly integration check** - Run backend and frontend
together. - Test the latest model checkpoint. - Review API/schema
changes. - Resolve integration blockers.

**End-of-week review** - Demonstrate working deliverables. - Review
acceptance criteria. - Update risks and next-week tasks. - Update
`PROJECT_STATUS.md` and `DECISIONS.md`.

------------------------------------------------------------------------

## 8. Risk Register

  -----------------------------------------------------------------------
  Risk                    Owner                   Mitigation
  ----------------------- ----------------------- -----------------------
  Dataset download/access Dev B                   Use small samples and
  delay                                           alternate approved
                                                  dataset

  Labels are not          Dev A + Dev B           Explicit mapping
  semantically equivalent                         review; exclude
                                                  ambiguous labels

  Colab GPU unavailable   Dev B                   Small model/subset,
  or session ends                                 persistent checkpoints,
                                                  resume plan

  Model too slow for demo Dev B + Dev A           Use smaller checkpoint,
                                                  lower input size,
                                                  measure FPS

  Tracker API             Dev C                   Validate a minimal
  incompatibility                                 tracker prototype in
                                                  Week 1

  Frontend/backend        Dev A + Dev C           OpenAPI schema and
  contract drift                                  contract review

  Integration delayed     All                     Integrate continuously
  until final week                                from Week 2

  Scope expansion         Dev A                   P0/P1/P2 priority;
                                                  defer stretch goals

  Results not             Dev B                   Save configs, seeds,
  reproducible                                    versions, manifests and
                                                  checkpoints
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 9. Definition of Done

A task is done only when: - Its acceptance criteria are met. - Code is
committed to a feature branch. - Relevant tests or manual verification
are recorded. - Documentation is updated. - Inputs, outputs,
assumptions, and limitations are clear. - A pull request has been
reviewed and merged.

The MVP is done when a fresh checkout can be configured using the
README, the backend and frontend can be started, a supported image and
video can be processed, tracked output can be viewed, and the documented
experiments and metrics can be inspected.

------------------------------------------------------------------------

## 10. Project Status Template

Maintain `PROJECT_STATUS.md` in the repository. Update it at least at
the end of each workday.

``` markdown
# VisionTrack AI — Project Status

Last updated:
Current week:
Overall status: Green / Amber / Red

## Completed
- [ ]

## In progress
- [ ]

## Blocked
- [ ]

## Decisions required
- [ ]

## Current branches / PRs
- Dev A:
- Dev B:
- Dev C:

## Latest working artefacts
- Dataset manifest:
- Model checkpoint:
- Experiment report:
- Demo:

## Next milestone
- Target date:
- Acceptance criteria:
```

## 11. First-Day Checklist

-   [ ] Create `VisionTrack-AI` GitHub repository.
-   [ ] Add `docs/architecture.md`, `docs/implementation.md`, and `docs/AGENT.md`.
-   [ ] Create `dev` branch and developer feature branches.
-   [ ] Create repository folder skeleton.
-   [ ] Confirm Python version and local environment.
-   [ ] Run a Colab GPU availability smoke test.
-   [ ] Agree the initial six-class taxonomy.
-   [ ] Inspect one small COCO and BDD100K sample.
-   [ ] Create and test the frontend scaffold.
-   [ ] Start FastAPI and verify `/api/health`.
-   [ ] Create `PROJECT_STATUS.md` and `DECISIONS.md`.

**Execution principle:** Ship a small, verified end-to-end system first.
Expand datasets and features only after the baseline pipeline is
reproducible.
