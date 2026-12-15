# VisionTrack AI --- Technical Architecture

**Project:** Multi-Dataset Object Detection & Intelligent Tracking
System\
**Document:** `docs/architecture.md`\
**Version:** 1.0\
**Status:** Proposed architecture\
**Last updated:** 6 December 2026

**GitHub repository:** [https://github.com/codewithashish25/VisionTrack-AI](https://github.com/codewithashish25/VisionTrack-AI)

> **Source repository:** All project source code, documentation, configuration, tests, and approved lightweight examples belong in the VisionTrack AI GitHub repository. Follow the branch and commit workflow described in `docs/AGENT.md`.



------------------------------------------------------------------------

## 1. Project Overview

VisionTrack AI is a computer-vision platform for detecting objects in
images and videos, tracking detected objects across video frames, and
analysing model performance across multiple labelled datasets and
environments.

The project begins as a Computer Vision subject mini-project and is
designed to grow into a portfolio-quality major project.

### 1.1 Primary objectives

1.  Build a reproducible object-detection pipeline using labelled open
    datasets.
2.  Harmonise compatible object categories and annotation formats.
3.  Train and compare models on individual and combined datasets.
4.  Detect objects in images, uploaded videos, and webcam streams.
5.  Track objects across video frames using persistent track IDs.
6.  Produce object counts, trajectories, and traffic-oriented analytics.
7.  Evaluate detection, tracking, and cross-domain generalisation with
    standard metrics.
8.  Present results through a React web application backed by a Python
    API.

### 1.2 Research question

> How does training-data source and diversity affect object-detection
> accuracy, tracking performance, and generalisation to unseen visual
> environments?

The project must distinguish between: - **Detection:** locating and
classifying objects in individual images or frames. - **Tracking:**
associating detections of the same object across successive video
frames. - **Analytics:** deriving counts, trajectories, and other
summaries from detections and tracks.

------------------------------------------------------------------------

## 2. Scope

### 2.1 Initial supported classes

The initial unified detection taxonomy is:

    Unified ID Class
  ------------ ------------
             0 person
             1 car
             2 bus
             3 truck
             4 motorcycle
             5 bicycle

This is a proposed common taxonomy, not a claim that every source
dataset contains all six classes. Each dataset adapter must explicitly
map source labels to supported unified labels. Unsupported and ambiguous
labels must be excluded or retained separately; they must not be
silently relabelled.

### 2.2 Core features

**Detection** - Image upload and inference. - Video upload and
frame-by-frame inference. - Bounding boxes, class labels, and confidence
scores. - Configurable confidence and IoU thresholds.

**Tracking** - ByteTrack as the initial tracking algorithm. - Persistent
track IDs within a video. - Track trails / trajectories. - Track
lifecycle handling and lost-track handling.

**Analytics** - Per-class object counts. - Configurable line-crossing
counts. - Region-of-interest counts. - Frame-level and video-level
summaries. - Optional congestion indicators based on documented
heuristics. - Optional speed estimation only when camera geometry and
calibration are available.

**Experiments** - Dataset and dataset-version records. - Training
configuration records. - Checkpoint and metric tracking. - Side-by-side
model comparison. - Cross-dataset evaluation.

### 2.3 Out of scope for the first release

-   Face recognition or identity recognition.
-   Person re-identification across separate cameras.
-   Automatic law-enforcement decisions.
-   Guaranteed speed measurement without camera calibration.
-   Production-scale multi-tenant deployment.
-   Training on every image in every large dataset.

------------------------------------------------------------------------

## 3. System Architecture

### 3.1 High-level architecture

``` text
                   USER
                    |
                    v
          React + TypeScript UI
                    |
              HTTP / REST
                    |
                    v
             FastAPI Backend
             /      |       \
            /       |        \
           v        v         v
      Inference  Dataset   Experiment
      Service    Service   / Metrics
           |        |         |
           v        v         v
       PyTorch   Dataset    MLflow
       + YOLO    Metadata   Tracking
           |
           v
      OpenCV Video
       Processing
           |
           v
       ByteTrack
           |
           v
    Analytics / Results
           |
      -----------------
      |               |
      v               v
  SQLite DB      File Storage
                  (videos,
                checkpoints,
                 outputs)
```

### 3.2 Main components

  -----------------------------------------------------------------------
  Component                           Responsibility
  ----------------------------------- -----------------------------------
  React frontend                      User interface, upload flows,
                                      result visualisation

  FastAPI backend                     API endpoints, validation,
                                      orchestration

  Detection service                   Loads YOLO checkpoint and performs
                                      inference

  Tracking service                    Associates detections across frames
                                      using ByteTrack

  Video service                       Decodes frames, runs pipeline,
                                      encodes annotated output

  Dataset service                     Dataset manifests, class mapping,
                                      split validation

  Training pipeline                   Reproducible model training jobs

  Evaluation service                  Detection and tracking metrics

  MLflow                              Experiment parameters, metrics, and
                                      artefact references

  SQLite                              Local application metadata and job
                                      records

  File storage                        Videos, processed outputs, model
                                      checkpoints, reports
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 4. Technology Stack

### 4.1 Selected stack

  -----------------------------------------------------------------------
  Layer                   Technology              Purpose
  ----------------------- ----------------------- -----------------------
  Language                Python 3.11 (initial    ML and backend
                          target)                 

  Deep learning           PyTorch                 Model training and
                                                  inference

  Detection framework     Ultralytics YOLO        Object-detection model
                                                  and training interface

  Image/video processing  OpenCV                  Frame decoding,
                                                  drawing, video output

  Tracking                ByteTrack               Multi-object tracking

  Data processing         NumPy, Pandas           Arrays, metadata,
                                                  metrics

  API                     FastAPI                 Backend REST API

  Validation              Pydantic                API and configuration
                                                  validation

  Frontend                React + TypeScript      Web dashboard

  Frontend build          Vite                    Development and
                                                  production build

  Charts                  Recharts                Experiment and
                                                  analytics charts

  Database                SQLite initially        Local metadata and job
                                                  records

  ORM / migrations        SQLAlchemy + Alembic    Database access and
                                                  schema migrations

  Experiment tracking     MLflow                  Training runs, metrics,
                                                  artefact references

  Testing                 pytest                  Unit and integration
                                                  tests

  Version control         Git + GitHub            Source control

  Environment             venv or Conda           Python environment
                                                  isolation

  Training compute        Google Colab GPU        Model training without
                          initially               a local GPU

  Local development       Windows PC, CPU-capable Coding, preprocessing
                          workflow                samples, UI and API
                                                  development
  -----------------------------------------------------------------------

**Important:** The user has no dedicated local GPU and intends to use
Google Colab for training. Local development should therefore support
CPU inference on small samples, while full training and heavier
evaluation run in Colab. GPU availability and quotas in Colab are
variable and must be checked at runtime.

### 4.2 Version policy

Do not assume that `latest` is reproducible. At project setup: - Select
compatible package versions. - Record exact versions in
`requirements.txt` or a lock file. - Record Python, PyTorch, CUDA,
Ultralytics, OpenCV, and tracking-library versions for every
experiment. - Save the complete training configuration with each run. -
Re-test compatibility before upgrading core ML packages.

The exact YOLO model variant (for example, a small/nano model for
initial experiments) will be selected after checking the available Colab
GPU memory and the current supported Ultralytics release. Avoid
committing to a model size before a hardware smoke test.

------------------------------------------------------------------------

## 5. Dataset Strategy

### 5.1 Candidate datasets

  ----------------------------------------------------------------------------
  Dataset           Main role            Annotation         Notes
                                         characteristics    
  ----------------- -------------------- ------------------ ------------------
  MS COCO 2017      General detection    Image bounding     Broad object
                    baseline             boxes and          taxonomy; filter
                                         categories         to supported
                                                            classes

  BDD100K           Road-scene detection Detection labels   Strong road-scene
                    and tracking         and video tracking and condition
                                         annotations for    diversity
                                         supported tasks    

  Google Open       Large-scale general  Bounding boxes and Large download;
  Images V7         detection            class hierarchy    filter selected
                                                            classes

  VisDrone          Aerial detection and Bounding boxes and Domain differs
                    tracking             video-sequence     from road-level
                                         annotations        cameras; small
                                                            objects

  KITTI             Autonomous-driving   Detection and      Label set and
                    evaluation           tracking-related   annotation
                                         annotations        conventions differ

  UA-DETRAC         Traffic surveillance Vehicle detection  Vehicle-focused;
                                         and tracking       verify available
                                         annotations        labels and terms

  MOT17             Pedestrian tracking  Frame-level boxes  Primarily
                    benchmark            and identity IDs   pedestrian
                                                            tracking; not a
                                                            six-class detector
                                                            dataset

  Pascal VOC        Smaller baseline /   Image bounding     Smaller, older
                    format practice      boxes              benchmark
  ----------------------------------------------------------------------------

Dataset availability, exact split sizes, annotation details,
licence/terms, and download procedures must be verified from each
official source before use. Public access does not automatically permit
unrestricted redistribution or commercial use.

### 5.2 Recommended initial download order

1.  COCO 2017: filtered sample first, not the entire dataset.
2.  BDD100K: detection subset and, separately, tracking data if access
    and storage permit.
3.  VisDrone: detection subset first; tracking sequences later.
4.  KITTI and UA-DETRAC: specialised evaluation / additional
    experiments.
5.  Open Images: later expansion because of its scale and annotation
    complexity.
6.  MOT17: tracking evaluation, not direct replacement for multi-class
    detection data.

### 5.3 Dataset adapters and canonical format

Each dataset must have its own adapter. The adapter converts source
annotations into a documented canonical representation.

Canonical detection record:

``` json
{
  "image_id": "source_unique_image_id",
  "image_path": "relative/path/to/image.jpg",
  "source_dataset": "dataset_name",
  "source_split": "train",
  "width": 1920,
  "height": 1080,
  "annotations": [
    {
      "class_id": 1,
      "class_name": "car",
      "bbox_xyxy": [100, 120, 350, 280],
      "source_label": "source_dataset_label"
    }
  ]
}
```

Canonical tracking record adds: - `sequence_id` - `frame_id` -
`track_id` - `bbox_xyxy` - `class_id` where the source provides a
compatible class label

The canonical representation is for internal data handling. The YOLO
training adapter converts boxes to normalized centre-width-height
format:

``` text
class_id x_center y_center width height
```

All coordinates must be normalized by image width and height. Conversion
code must check that boxes are valid and remain within image bounds.

### 5.4 Class harmonisation rules

-   Maintain a version-controlled `class_map.yaml`.
-   Keep source class names and unified class names separately.
-   Map only semantically equivalent categories.
-   Do not automatically map `rider` to `person`.
-   Do not merge `people` and `pedestrian` without documenting the
    choice and checking source definitions.
-   Do not assume `motor`, `motorcycle`, and `motor vehicle` always mean
    the same thing.
-   Exclude ambiguous or unsupported classes from a particular
    experiment.
-   Record ignored classes and filtered annotation counts in dataset
    reports.

Example proposed mapping file:

``` yaml
taxonomy_version: "1.0"
classes:
  - {id: 0, name: person}
  - {id: 1, name: car}
  - {id: 2, name: bus}
  - {id: 3, name: truck}
  - {id: 4, name: motorcycle}
  - {id: 5, name: bicycle}

datasets:
  coco:
    # Source category IDs must be verified against official COCO metadata.
    mappings: {}
  bdd100k:
    # Source names must be verified against the selected annotation release.
    mappings: {}
  visdrone:
    # Source names must be verified against the selected annotation release.
    mappings: {}
```

The empty mappings are intentional placeholders. Populate them only
after inspecting the actual annotation metadata.

### 5.5 Dataset integrity checks

Every dataset import must produce a report containing: - Number of
source images and usable images. - Number of annotations before and
after filtering. - Per-class image and annotation counts. - Missing or
unreadable image count. - Invalid bounding-box count. - Duplicate image
/ sequence checks. - Split distribution. - Class mapping version. -
Dataset source, version, licence/terms reference, and download date.

Visualise a random sample of converted annotations before training.

### 5.6 Split and leakage policy

-   Preserve official train/validation/test splits when possible.
-   For video datasets, split by sequence or source video, not randomly
    by individual frames.
-   Never place frames from the same sequence in both training and test
    splits.
-   Use a fixed independent evaluation set for comparisons.
-   Document whether evaluation is in-domain or cross-domain.
-   Avoid tuning thresholds on the final held-out test set.

------------------------------------------------------------------------

## 6. Model and Training Architecture

### 6.1 Initial detection model

Use an Ultralytics YOLO model through PyTorch. Start with a small model
variant to establish a repeatable baseline and fit Colab GPU
constraints. Model architecture and checkpoint must be recorded exactly
for each run.

Initial workflow:

``` text
Dataset
   |
   v
Dataset adapter
   |
   v
Class filtering and harmonisation
   |
   v
YOLO-format export
   |
   v
Dataset validation
   |
   v
YOLO training
   |
   v
Best checkpoint
   |
   v
Validation and test evaluation
   |
   v
MLflow run + result report
```

### 6.2 Training experiments

  -----------------------------------------------------------------------
  Experiment              Training data           Purpose
  ----------------------- ----------------------- -----------------------
  E1                      Filtered COCO           General-purpose
                                                  baseline

  E2                      BDD100K detection       Road-scene-specific
                                                  model

  E3                      VisDrone detection      Aerial-domain model

  E4                      Compatible COCO +       Test benefit of
                          BDD100K subset          mixed-domain training

  E5                      Compatible multi-source Test broader data
                          subset                  diversity

  E6                      Fine-tuning from a      Test domain adaptation
                          selected checkpoint on  
                          a specialised dataset   
  -----------------------------------------------------------------------

Not every experiment will use every class. Every experiment must publish
its actual class list and data counts. Comparisons must use common
classes and an appropriate common test set.

### 6.3 Reproducibility

For every training run, save: - Run ID and experiment name. - Model
architecture and initial checkpoint. - Dataset manifest and taxonomy
version. - Training/validation split manifest. - Image size, batch size,
epochs, optimiser, learning rate and augmentation settings. - Random
seed where supported. - Python and package versions. - Hardware and CUDA
details. - Training duration. - Best and final checkpoints. - Training
curves and validation metrics.

### 6.4 Colab workflow

Because local hardware has no dedicated GPU: 1. Keep source code and
small sample data in the local repository. 2. Run preprocessing and
dataset checks locally on small samples where practical. 3. Mount or
access cloud storage in Colab for datasets and checkpoints. 4. Check GPU
type, available VRAM, disk space and runtime limits at session start. 5.
Train in manageable subsets initially. 6. Save checkpoints and logs to
persistent storage during training. 7. Export final model weights and
experiment reports to the project storage location. 8. Never rely on the
temporary Colab runtime disk as the only copy.

------------------------------------------------------------------------

## 7. Tracking Architecture

### 7.1 Initial tracker

Use ByteTrack as the first multi-object tracking algorithm.

``` text
Video frame
    |
    v
YOLO detector
    |
    v
Bounding boxes + classes + confidence
    |
    v
ByteTrack association
    |
    v
Track IDs and track states
    |
    v
Trajectories / line crossing / counts
```

### 7.2 Tracking considerations

-   Track IDs are generally meaningful within a video or sequence, not
    globally across unrelated videos.
-   Detection confidence thresholds affect tracking quality.
-   Tracking quality depends on frame rate, object overlap, occlusion,
    camera movement, and detector quality.
-   Keep detection and tracking evaluation separate.
-   Use official tracking annotations where available for quantitative
    tracking evaluation.
-   MOT17 is pedestrian-focused; do not present its tracking score as a
    six-class vehicle tracking score.

### 7.3 Tracking metrics

Where ground-truth tracking IDs are available, report appropriate
metrics such as: - HOTA - MOTA - IDF1 - ID switches - Mostly tracked /
mostly lost tracks, where supported by the evaluator

Record the exact evaluation toolkit and version. Do not compare scores
produced by incompatible protocols.

------------------------------------------------------------------------

## 8. Evaluation Plan

### 8.1 Detection metrics

  Metric         Meaning
  -------------- --------------------------------------------------
  Precision      Fraction of predicted positives that are correct
  Recall         Fraction of ground-truth objects detected
  F1-score       Harmonic mean of precision and recall
  mAP@50         Mean average precision at IoU 0.50
  mAP@50--95     Mean AP across IoU thresholds 0.50 to 0.95
  Per-class AP   AP reported separately for each class

### 8.2 Runtime metrics

-   Frames per second (FPS).
-   Per-frame inference latency.
-   Video processing time.
-   Peak GPU memory where available.
-   Model checkpoint size.

Always state the device, image size, batch size, precision mode, and
measurement method alongside runtime results.

### 8.3 Generalisation experiments

Evaluate each model on: 1. A held-out test split from its own source
domain. 2. A common test set containing compatible classes. 3. A
cross-domain test set from a different source dataset.

A model trained on one dataset must not be evaluated only on that same
dataset if the research claim concerns generalisation.

### 8.4 Reporting

Produce: - Per-class precision, recall and AP tables. - Confusion
matrices where meaningful. - Precision-recall curves. - Training and
validation loss curves. - Cross-dataset comparison charts. - Detection
examples and failure cases. - Tracking metric comparison. - FPS and
latency comparison.

------------------------------------------------------------------------

## 9. Application Architecture

### 9.1 Frontend pages

  -----------------------------------------------------------------------
  Page                                Function
  ----------------------------------- -----------------------------------
  Overview                            Project summary, recent runs, key
                                      metrics

  Image Detection                     Upload an image and view annotated
                                      detections

  Video Analysis                      Upload a video and view processed
                                      output

  Live Detection                      Webcam-based inference where
                                      supported

  Tracking                            Track IDs, trails, and
                                      line-crossing counts

  Dataset Manager                     Dataset manifests, versions,
                                      classes, validation reports

  Experiments                         Compare training runs and
                                      checkpoints

  Analytics                           Object counts, time-series charts,
                                      processing metrics
  -----------------------------------------------------------------------

### 9.2 Backend API (implemented and planned)

  Method   Endpoint                               Purpose
  -------- -------------------------------------- ---------------------------------------
  GET      `/api/health`                          Health check
  GET      `/api/models`                          List configured and discovered checkpoints
  POST     `/api/detect/image`                    Run image detection with an optional `model_id`
  POST     `/api/jobs/video`                      Queue video detection and tracking
  GET      `/api/jobs/{job_id}`                   Read job status and frame progress
  GET      `/api/jobs/{job_id}/result`            Retrieve completed metrics and video URL
  GET      `/api/jobs/{job_id}/result/video`      Stream the annotated MP4
  GET      `/api/experiments`                     List validated experiment report cards

`GET /api/datasets`, `GET /api/experiments/{run_id}`, and
`POST /api/track/video` remain proposed; they are not part of the current
backend contract. Model and job responses expose safe IDs and metadata,
not local checkpoint or storage paths. Video jobs persist the selected
`model_id` and normalized horizontal count-line position (`line_y`); job
status includes `frames_processed` and optional `frames_total` for UI
progress. The implementation guide and backend README document upload
limits, result metrics, and status codes.

### 9.3 Processing model

For the initial version: - Use synchronous processing for small
images. - Use background jobs for longer videos. - Store job status and
result metadata in SQLite. - Store uploaded videos and generated outputs
on disk or cloud storage. - Return job IDs so the frontend can poll for
completion.

For later deployment, replace local file storage and SQLite as needed.

------------------------------------------------------------------------

## 10. Proposed Repository Structure

``` text
VisionTrack-AI/
|
|-- docs/architecture.md
|-- README.md
|-- requirements.txt
|-- .gitignore
|
|-- configs/
|   |-- class_map.yaml
|   |-- training/
|   |-- inference/
|   |-- tracking/
|
|-- data/
|   |-- samples/
|   |-- manifests/
|   |-- processed/
|   `-- README.md
|
|-- notebooks/
|   |-- 01_dataset_exploration.ipynb
|   |-- 02_annotation_visualisation.ipynb
|   |-- 03_baseline_training.ipynb
|   `-- 04_model_evaluation.ipynb
|
|-- src/
|   |-- datasets/
|   |   |-- adapters/
|   |   |-- conversion/
|   |   `-- validation/
|   |-- detection/
|   |-- tracking/
|   |-- video/
|   |-- analytics/
|   |-- evaluation/
|   `-- common/
|
|-- backend/
|   |-- app/
|   |   |-- api/
|   |   |-- services/
|   |   |-- schemas/
|   |   `-- main.py
|   `-- tests/
|
|-- frontend/
|
|-- experiments/
|   |-- configs/
|   `-- reports/
|
|-- artifacts/
|   |-- checkpoints/
|   |-- predictions/
|   `-- exports/
|
|-- docs/
|   |-- dataset_notes/
|   |-- experiment_reports/
|   `-- presentation/
|
`-- tests/
```

Large datasets, generated videos, and model weights should not be
committed directly to the normal Git repository. Keep download
instructions, manifests, checksums, and small examples in Git. Use cloud
storage or an appropriate large-file system for artefacts.

------------------------------------------------------------------------

## 11. Database Design (Initial)

Use SQLite for local development. A later deployment may move to
PostgreSQL.

Proposed entities:

**Dataset** - `dataset_id` - `name` - `version` - `source_url` -
`licence_reference` - `taxonomy_version` - `manifest_path` -
`created_at`

**Experiment** - `experiment_id` - `name` - `model_name` -
`model_version` - `dataset_manifest` - `config_path` - `status` -
`created_at`

**Metric** - `metric_id` - `experiment_id` - `split` - `class_name` -
`metric_name` - `metric_value`

**ModelArtifact** - `artifact_id` - `experiment_id` -
`checkpoint_path` - `checkpoint_hash` - `best_or_last` - `created_at`

**ProcessingJob** - `job_id` - `input_path` - `model_artifact_id` -
`job_type` - `status` - `result_path` - `created_at` - `completed_at`

MLflow remains the primary experiment-tracking system; the application
database stores metadata needed by the dashboard.

------------------------------------------------------------------------

## 12. Security, Privacy, and Responsible Use

-   Validate uploaded file type, size, and duration.
-   Generate safe server-side filenames; do not trust uploaded paths.
-   Limit video processing duration and resource consumption.
-   Keep secrets and credentials in environment variables, never in Git.
-   Do not commit private datasets or personal videos.
-   Provide clear deletion controls for uploaded media.
-   Use public datasets according to their licence and terms.
-   Avoid face recognition and identity inference.
-   Describe congestion and speed estimates as algorithmic estimates,
    not ground truth, unless validated.

------------------------------------------------------------------------

## 13. Testing Strategy

**Unit tests** - Annotation coordinate conversions. - Class mapping. -
Bounding-box validity. - Dataset split validation. - Line-crossing
logic. - Metric aggregation.

**Integration tests** - API upload and validation. - Model loading and
inference. - Video decoding and encoding. - Detection-to-tracker
handoff. - Job status and result retrieval.

**Acceptance tests** - A known sample image produces valid detections. -
A sample video produces an annotated output. - Track IDs persist across
adjacent frames when the tracker maintains the association. - Dataset
conversion preserves expected classes and boxes. - Experiment results
can be reproduced from saved configurations. - Dashboard metrics match
the backend result records.

------------------------------------------------------------------------

## 14. Eight-Week Initial Development Schedule

  ------------------------------------------------------------------------
                          Week Milestone             Deliverable
  ---------------------------- --------------------- ---------------------
                             1 Research and setup    Repository,
                                                     environment,
                                                     requirements

                             2 Dataset ingestion     Initial dataset
                                                     adapters and
                                                     validation reports

                             3 Baseline detection    First trained YOLO
                                                     checkpoint and
                                                     evaluation

                             4 Multi-dataset         Individual and
                               experiments           combined dataset runs

                             5 Tracking              ByteTrack video demo
                                                     and tracking
                                                     evaluation

                             6 Analytics             Counting,
                                                     trajectories, region
                                                     and line analysis

                             7 Application           FastAPI backend and
                                                     React dashboard

                             8 Final evaluation      Comparison report,
                                                     demo, documentation
  ------------------------------------------------------------------------

This is an initial target, not a guaranteed deadline. Dataset access,
annotation conversion, Colab GPU availability, and training time may
change the schedule.

------------------------------------------------------------------------

## 15. Development Milestones and Acceptance Criteria

### Milestone 1 --- Environment ready

-   Python environment works.
-   Git repository created.
-   Colab GPU smoke test completed.
-   Package versions recorded.

### Milestone 2 --- Dataset pipeline ready

-   At least two dataset adapters implemented.
-   Class mapping documented.
-   Converted annotations visually verified.
-   Dataset statistics report generated.

### Milestone 3 --- Baseline detector ready

-   YOLO model trained.
-   Checkpoint saved.
-   Validation metrics recorded.
-   Image and video inference demonstrated.

### Milestone 4 --- Comparative experiments ready

-   Multiple training runs completed.
-   Configurations and checkpoints recorded.
-   Fixed evaluation protocol used.
-   Comparison charts generated.

### Milestone 5 --- Tracking ready

-   ByteTrack integrated.
-   Video tracks and IDs displayed.
-   Tracking evaluation completed on a compatible labelled benchmark.

### Milestone 6 --- Application ready

-   API and React UI connected.
-   Image and video processing work.
-   Analytics and experiment results displayed.

### Milestone 7 --- Portfolio release

-   README and architecture documentation complete.
-   Demo video recorded.
-   Results and limitations documented.
-   Reproducible setup instructions published.

------------------------------------------------------------------------

## 16. Key Risks and Mitigations

  -----------------------------------------------------------------------
  Risk                                Mitigation
  ----------------------------------- -----------------------------------
  Dataset class mismatch              Explicit versioned class mapping
                                      and per-experiment class lists

  Different annotation conventions    Dataset-specific adapters and
                                      visual validation

  Large download sizes                Start with filtered subsets and
                                      staged downloads

  Colab runtime interruption          Save checkpoints and logs to
                                      persistent storage

  GPU memory limits                   Start with small models, smaller
                                      batches, and measured image sizes

  Dataset leakage                     Split by sequence and use fixed
                                      independent test sets

  Tracking IDs inconsistent           Evaluate with tracking-specific
                                      metrics and compatible ground truth

  Poor cross-domain performance       Use domain-diverse training and
                                      report per-domain results

  Unclear speed estimates             Require camera calibration and
                                      document assumptions
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 17. Initial Decisions and Open Questions

### Confirmed project decisions

-   Project name: VisionTrack AI.
-   Main domain: general object detection with traffic monitoring as the
    main demonstration.
-   Initial classes: person, car, bus, truck, motorcycle, bicycle.
-   Detection framework: YOLO with PyTorch.
-   Tracking algorithm: ByteTrack initially.
-   Backend: FastAPI.
-   Frontend: React + TypeScript.
-   Experiment tracking: MLflow.
-   Local hardware: no dedicated GPU.
-   Initial training environment: Google Colab.

### Decisions to finalise during setup

-   Exact YOLO model variant and package versions.
-   Exact dataset releases and licences.
-   Final class mappings based on source annotations.
-   Training subset sizes and image resolution.
-   Cloud storage location and capacity.
-   Whether to use a free or paid Colab tier.
-   Deployment target for the final application.

------------------------------------------------------------------------

## 18. Definition of Done

The initial portfolio release is complete when a user can: 1. Open the
web application. 2. Upload an image or video. 3. Select an available
trained model. 4. View object detections and confidence scores. 5. View
tracked IDs and trajectories for supported videos. 6. See object counts
and analytics. 7. Compare documented training experiments. 8. Access
reproducible experiment configurations and evaluation results.

The project must include a clear explanation of dataset sources, class
mappings, evaluation protocols, limitations, and model performance.

**Architecture principle:** Build a reproducible dataset and experiment
pipeline first. Treat the web dashboard as the presentation layer for a
well-tested computer-vision system, not as a substitute for rigorous
model evaluation.
