import { useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";
import { ApiError, getJobResult, getJobStatus, getModels, getVideoUrl, submitVideo } from "./api";
import type { JobStatus, ModelInfo, VideoJobResult } from "./types";

const MAX_VIDEO_BYTES = 500 * 1024 * 1024;
const VIDEO_NAME = /\.(avi|mkv|mov|mp4|mpeg|mpg|webm)$/i;
const SAVED_JOB_KEY = "visiontrack.activeVideoJob";

function restoreActiveJob(): JobStatus | null {
  try {
    const stored: unknown = JSON.parse(window.localStorage.getItem(SAVED_JOB_KEY) ?? "null");
    if (typeof stored !== "object" || stored === null) return null;
    const value = stored as Partial<JobStatus>;
    const jobId = value.job_id;
    const status = value.status;
    const createdAt = value.created_at;
    const processedFrames = value.frames_processed;
    const totalFrames = value.frames_total;
    if (typeof jobId !== "string" || !/^[0-9a-f]{32}$/i.test(jobId)
      || value.job_type !== "video"
      || (status !== "queued" && status !== "processing" && status !== "completed")
      || typeof createdAt !== "string") return null;
    return {
      job_id: jobId,
      job_type: "video",
      status,
      model_id: typeof value.model_id === "string" ? value.model_id : null,
      line_y: typeof value.line_y === "number" ? value.line_y : 0.5,
      frames_processed: typeof processedFrames === "number" && Number.isInteger(processedFrames) && processedFrames >= 0 ? processedFrames : 0,
      frames_total: typeof totalFrames === "number" && Number.isInteger(totalFrames) && totalFrames >= 0 ? totalFrames : null,
      created_at: createdAt,
      completed_at: null,
      error: null,
    };
  } catch {
    return null;
  }
}

function persistRecoverableJob(job: JobStatus | null) {
  try {
    if (job && job.status !== "failed") {
      window.localStorage.setItem(SAVED_JOB_KEY, JSON.stringify(job));
    } else {
      window.localStorage.removeItem(SAVED_JOB_KEY);
    }
  } catch {
    // Browser storage can be disabled; live job polling still works for this session.
  }
}

function getErrorMessage(error: unknown): string {
  if (!(error instanceof ApiError)) return "Something went wrong while processing this video.";
  if (error.status === 0) return error.message;
  if (error.status === 413) return "This video is larger than the 500 MiB upload limit.";
  if (error.status === 415) return "Choose an AVI, MKV, MOV, MP4, MPEG, MPG, or WebM video.";
  if (error.status === 422) return error.message;
  if (error.status === 503) return "The video worker or its model is unavailable. Check the backend worker and model configuration.";
  return error.message;
}

function formatBytes(bytes: number): string {
  return bytes < 1024 * 1024 ? `${Math.max(1, Math.round(bytes / 1024))} KB` : `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function statusLabel(status: JobStatus["status"]): string {
  if (status === "queued") return "QUEUED";
  if (status === "processing") return "PROCESSING VIDEO";
  if (status === "completed") return "COMPLETE";
  return "FAILED";
}

export default function VideoLab() {
  const inputRef = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [job, setJob] = useState<JobStatus | null>(() => restoreActiveJob());
  const [result, setResult] = useState<VideoJobResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [dragging, setDragging] = useState(false);
  const [lineY, setLineY] = useState(0.5);
  const [models, setModels] = useState<ModelInfo[]>([]);
  const [selectedModelId, setSelectedModelId] = useState("");
  const [modelsLoading, setModelsLoading] = useState(true);
  const jobId = job?.job_id;
  const busy = submitting || job?.status === "queued" || job?.status === "processing"
    || (job?.status === "completed" && !result);

  useEffect(() => {
    let active = true;
    getModels().then((registry) => {
      if (!active) return;
      const available = registry.models.filter((model) => model.file_available);
      setModels(available);
      const defaultModel = available.find((model) => model.id === registry.configured_model_id) ?? available[0];
      setSelectedModelId(defaultModel?.id ?? "");
    }).catch((modelsError) => {
      if (active) setError(getErrorMessage(modelsError));
    }).finally(() => {
      if (active) setModelsLoading(false);
    });
    return () => { active = false; };
  }, []);

  useEffect(() => {
    if (!file) {
      setPreviewUrl(null);
      return;
    }
    const url = URL.createObjectURL(file);
    setPreviewUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  useEffect(() => {
    const activeJobId: string = jobId ?? "";
    if (!activeJobId) return;
    let active = true;
    let timer = 0;
    let consecutiveFailures = 0;

    async function poll() {
      try {
        const latest = await getJobStatus(activeJobId);
        if (!active) return;
        setJob(latest);
        persistRecoverableJob(latest);
        if (latest.status === "failed") {
          setError(latest.error || "Video processing failed.");
          return;
        }
        if (latest.status === "completed") {
          const completedResult = await getJobResult(activeJobId);
          if (active) {
            consecutiveFailures = 0;
            persistRecoverableJob(null);
            setError(null);
            setResult(completedResult);
          }
          return;
        }
        consecutiveFailures = 0;
        setError(null);
        timer = window.setTimeout(poll, 1500);
      } catch (pollError) {
        if (!active) return;
        consecutiveFailures += 1;
        const transient = pollError instanceof ApiError
          && (pollError.status === 0 || pollError.status >= 500);
        if (!transient || consecutiveFailures >= 6) {
          const jobMissing = pollError instanceof ApiError && pollError.status === 404;
          if (jobMissing) persistRecoverableJob(null);
          setJob(null);
          const recoveryHint = !jobMissing && transient
            ? " The server job may still be running; refresh to resume tracking."
            : "";
          setError(`${getErrorMessage(pollError)}${recoveryHint}`);
          return;
        }
        timer = window.setTimeout(poll, Math.min(10000, 1000 * 2 ** (consecutiveFailures - 1)));
      }
    }

    timer = window.setTimeout(poll, 1000);
    return () => {
      active = false;
      window.clearTimeout(timer);
    };
  }, [jobId]);

  function chooseFile(candidate?: File) {
    if (!candidate || busy) return;
    persistRecoverableJob(null);
    setError(null);
    setJob(null);
    setResult(null);
    if (!VIDEO_NAME.test(candidate.name)) {
      setFile(null);
      setError("Choose an AVI, MKV, MOV, MP4, MPEG, MPG, or WebM video.");
      if (inputRef.current) inputRef.current.value = "";
      return;
    }
    if (candidate.size > MAX_VIDEO_BYTES) {
      setFile(null);
      setError("This video is larger than the 500 MiB upload limit.");
      if (inputRef.current) inputRef.current.value = "";
      return;
    }
    setFile(candidate);
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!file || !selectedModelId || submitting) return;
    setSubmitting(true);
    setError(null);
    setJob(null);
    setResult(null);
    try {
      const submittedJob = await submitVideo(file, lineY, selectedModelId);
      persistRecoverableJob(submittedJob);
      setJob(submittedJob);
    } catch (submitError) {
      setError(getErrorMessage(submitError));
    } finally {
      setSubmitting(false);
    }
  }

  function clearVideo() {
    persistRecoverableJob(null);
    setFile(null);
    setJob(null);
    setResult(null);
    setError(null);
    if (inputRef.current) inputRef.current.value = "";
  }

  return (
    <>
      <section className="intro video-intro">
        <div className="eyebrow"><span>02</span> / VIDEO TRACKING</div>
        <h1>Follow what<br /><em>moves through.</em></h1>
        <p>Upload a clip to detect objects, track IDs across frames, and create an annotated video.</p>
      </section>

      <section className="workspace" aria-label="Video tracking workspace">
        <aside className="control-panel">
          <div className="panel-heading">
            <div><span className="section-kicker">INPUT</span><h2>Video source</h2></div>
            <span className="step-badge">01</span>
          </div>
          <form onSubmit={handleSubmit}>
            <label className="model-select">
              <span>TRACKING MODEL</span>
              <select value={selectedModelId} disabled={modelsLoading || models.length === 0 || Boolean(busy)} onChange={(event) => setSelectedModelId(event.currentTarget.value)}>
                {models.length === 0 ? <option value="">{modelsLoading ? "Loading models…" : "No model available"}</option> : models.map((model) => <option key={model.id} value={model.id}>{model.id === "configured" ? model.name : `${model.id} · ${model.name}`}</option>)}
              </select>
            </label>
            <input
              ref={inputRef}
              className="visually-hidden"
              type="file"
              disabled={Boolean(busy)}
              accept=".avi,.mkv,.mov,.mp4,.mpeg,.mpg,.webm,video/*"
              aria-label="Choose a video"
              onChange={(event) => chooseFile(event.currentTarget.files?.[0])}
            />
            <button
              className={`dropzone${dragging ? " is-dragging" : ""}`}
              type="button"
              disabled={Boolean(busy)}
              onClick={() => inputRef.current?.click()}
              onDragOver={(event) => { event.preventDefault(); setDragging(true); }}
              onDragLeave={() => setDragging(false)}
              onDrop={(event) => { event.preventDefault(); setDragging(false); if (!busy) chooseFile(event.dataTransfer.files[0]); }}
            >
              <span className="upload-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none"><rect x="3" y="5" width="18" height="14" rx="2" stroke="currentColor" strokeWidth="1.5" /><path d="m10 9 5 3-5 3V9Z" fill="currentColor" /></svg>
              </span>
              <strong>{file ? "Replace video" : "Drop a video here"}</strong>
              <span className="drop-hint">or <u>browse files</u></span>
              <span className="file-types">MP4 · MOV · AVI · WEBM <b>UP TO 500 MB</b></span>
            </button>

            {file && (
              <div className="file-card">
                <span className="file-thumbnail">VID</span>
                <span className="file-copy"><strong>{file.name}</strong><small>{formatBytes(file.size)}</small></span>
                <button className="icon-button" type="button" onClick={clearVideo} disabled={Boolean(busy)} aria-label="Remove video">×</button>
              </div>
            )}

            <label className="line-position">
              <span>COUNTING LINE <b>{Math.round(lineY * 100)}%</b></span>
              <input type="range" min="10" max="90" step="1" value={Math.round(lineY * 100)} disabled={Boolean(busy)} onChange={(event) => setLineY(Number(event.currentTarget.value) / 100)} />
              <small>Horizontal line position · top to bottom</small>
            </label>

            <button className="analyze-button" type="submit" disabled={!file || !selectedModelId || modelsLoading || Boolean(busy)}>
              {busy ? <><span className="spinner" /> {submitting ? "UPLOADING VIDEO" : statusLabel(job?.status ?? "queued")}</> : <>RUN TRACKING <span>↗</span></>}
            </button>
          </form>
          {!modelsLoading && models.length === 0 && <p className="model-help">Add checkpoints under <code>artifacts/checkpoints/&lt;model&gt;/</code> or set <code>VISIONTRACK_MODEL_PATH</code>.</p>}
          <div className="panel-note"><span>i</span><p>Keep the backend API and video worker running. Video processing requires a configured model checkpoint.</p></div>
        </aside>

        <section className="result-panel" aria-label="Video tracking results" aria-live="polite">
          <div className="panel-heading">
            <div><span className="section-kicker">OUTPUT</span><h2>{result ? "Tracked video" : "Video monitor"}</h2></div>
            {job ? <span className={`job-state job-${job.status}`}>{statusLabel(job.status)}</span> : <span className="step-badge">02</span>}
          </div>

          <div className={`canvas video-canvas${previewUrl ? " canvas-filled" : ""}`}>
            {result ? (
              <>
                <video className="tracked-video" src={getVideoUrl(result.video_url)} controls aria-label="Annotated video with tracked objects" />
                <a className="download-video-link" href={getVideoUrl(result.video_url)} download={`visiontrack-${result.job_id}.mp4`}>Download annotated MP4 ↓</a>
              </>
            ) : previewUrl ? (
              <video className="tracked-video" src={previewUrl} controls aria-label="Selected source video preview" />
            ) : (
              <div className="empty-canvas">
                <div className="empty-target" aria-hidden="true"><span /><span /><span /><span /><i>+</i></div>
                <p>Processed video and track summary will appear here.</p>
              </div>
            )}
          </div>

          {job && <p className="job-message" role="status">Job <code>{job.job_id}</code> · {job.status === "failed" ? job.error : statusLabel(job.status)}{job.status === "processing" && ` · ${job.frames_processed.toLocaleString()}${job.frames_total ? ` / ${job.frames_total.toLocaleString()} frames` : " frames"}`}</p>}
          {job?.status === "processing" && job.frames_total !== null && job.frames_total > 0 && (
            <progress className="video-progress" value={Math.min(job.frames_processed, job.frames_total)} max={job.frames_total} aria-label="Video processing progress" />
          )}
          {error && <p className="error-message" role="alert">{error}</p>}
          {result && (
            <>
              <p className="video-model-used">MODEL <code>{job?.model_id ?? "Unknown"}</code></p>
              <div className="video-metrics" aria-label="Video metrics">
                <div><span>FRAMES</span><strong>{result.metrics.frames_processed.toLocaleString()}</strong></div>
                <div><span>DETECTIONS</span><strong>{result.metrics.detections_count.toLocaleString()}</strong></div>
                <div><span>TRACK IDS</span><strong>{result.metrics.unique_tracks.toLocaleString()}</strong></div>
                <div><span>CROSSED DOWN</span><strong>{result.metrics.line_crossings_down.toLocaleString()}</strong></div>
                <div><span>CROSSED UP</span><strong>{result.metrics.line_crossings_up.toLocaleString()}</strong></div>
                <div><span>COUNT LINE</span><strong>{Math.round((job?.line_y ?? lineY) * 100)}%</strong></div>
                {result.metrics.processing_fps !== null && <div><span>WORKER FPS</span><strong>{result.metrics.processing_fps.toFixed(1)}</strong></div>}
                {result.metrics.processing_seconds !== null && <div><span>WORKER TIME</span><strong>{result.metrics.processing_seconds.toFixed(1)}s</strong></div>}
              </div>
              {Object.keys(result.metrics.class_counts).length > 0 && (
                <div className="video-class-counts" aria-label="Detections by class">
                  <span className="section-kicker">DETECTIONS BY CLASS</span>
                  <div>{Object.entries(result.metrics.class_counts).sort(([left], [right]) => left.localeCompare(right)).map(([name, count]) => <span className="class-chip" key={name}><i />{name}<b>{count.toLocaleString()}</b></span>)}</div>
                </div>
              )}
            </>
          )}
        </section>
      </section>
    </>
  );
}
