import { useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";
import { ApiError, detectImage, getModels } from "./api";
import type { FrameDetections, ModelInfo } from "./types";
import VideoLab from "./VideoLab";
import ExperimentLab from "./ExperimentLab";

const MAX_IMAGE_BYTES = 10 * 1024 * 1024;
const boxColors = ["#83ddc9", "#d3a8ff", "#ffd078", "#82c8ff", "#ff9f9a", "#c6e988"];

function getErrorMessage(error: unknown): string {
  if (!(error instanceof ApiError)) return "Something went wrong while analyzing this image.";
  if (error.status === 503) return "The API is running, but no usable model checkpoint is available.";
  if (error.status === 413) return "This image is larger than the 10 MiB upload limit.";
  if (error.status === 422) return error.message;
  return error.message;
}

function formatBytes(bytes: number): string {
  return bytes < 1024 * 1024 ? `${Math.max(1, Math.round(bytes / 1024))} KB` : `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export default function App() {
  const [activeLab, setActiveLab] = useState<"image" | "video" | "experiments">("image");
  const inputRef = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [result, setResult] = useState<FrameDetections | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [dragging, setDragging] = useState(false);
  const [models, setModels] = useState<ModelInfo[]>([]);
  const [selectedModelId, setSelectedModelId] = useState("");
  const [modelsLoading, setModelsLoading] = useState(true);
  const [modelsError, setModelsError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    getModels().then((registry) => {
      if (!active) return;
      const available = registry.models.filter((model) => model.file_available);
      setModels(available);
      const defaultModel = available.find((model) => model.id === registry.configured_model_id) ?? available[0];
      setSelectedModelId(defaultModel?.id ?? "");
    }).catch((requestError: unknown) => {
      if (active) setModelsError(getErrorMessage(requestError));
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

  function selectFile(candidate?: File) {
    if (!candidate) return;
    setResult(null);
    setError(null);
    if (candidate.type && !candidate.type.startsWith("image/")) {
      setFile(null);
      setError("Choose an image file such as JPG, PNG, or WebP.");
      if (inputRef.current) inputRef.current.value = "";
      return;
    }
    if (candidate.size > MAX_IMAGE_BYTES) {
      setFile(null);
      setError("This image is larger than the 10 MiB upload limit.");
      if (inputRef.current) inputRef.current.value = "";
      return;
    }
    setFile(candidate);
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!file || busy || !selectedModelId) return;
    setBusy(true);
    setError(null);
    setResult(null);
    try {
      setResult(await detectImage(file, selectedModelId));
    } catch (requestError) {
      setError(getErrorMessage(requestError));
    } finally {
      setBusy(false);
    }
  }

  function clearImage() {
    setFile(null);
    setResult(null);
    setError(null);
    if (inputRef.current) inputRef.current.value = "";
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <a className="brand" href="#top" aria-label="VisionTrack AI home">
          <span className="brand-mark" aria-hidden="true"><i /><i /><i /><i /></span>
          <span className="brand-name">VISIONTRACK<span>AI</span></span>
        </a>
        <nav className="lab-tabs" aria-label="Detection workspace">
          <button className={activeLab === "image" ? "is-active" : ""} type="button" onClick={() => setActiveLab("image")}>IMAGE LAB</button>
          <button className={activeLab === "video" ? "is-active" : ""} type="button" onClick={() => setActiveLab("video")}>VIDEO LAB</button>
          <button className={activeLab === "experiments" ? "is-active" : ""} type="button" onClick={() => setActiveLab("experiments")}>EVALUATION</button>
        </nav>
      </header>

      <div hidden={activeLab !== "image"}>
      <section className="intro" id="top">
        <div className="eyebrow"><span>01</span> / OBJECT DETECTION</div>
        <h1>See what’s<br /><em>in the frame.</em></h1>
        <p>Drop in an image. VisionTrack will locate and label each detected object.</p>
      </section>

      <section className="workspace" aria-label="Image detection workspace">
        <aside className="control-panel">
          <div className="panel-heading">
            <div><span className="section-kicker">INPUT</span><h2>Image source</h2></div>
            <span className="step-badge">01</span>
          </div>
          <form onSubmit={handleSubmit}>
            <label className="model-select">
              <span>DETECTION MODEL</span>
              <select value={selectedModelId} disabled={modelsLoading || models.length === 0 || busy} onChange={(event) => setSelectedModelId(event.currentTarget.value)}>
                {models.length === 0 ? <option value="">{modelsLoading ? "Loading models…" : "No model available"}</option> : models.map((model) => <option key={model.id} value={model.id}>{model.id === "configured" ? model.name : `${model.id} · ${model.name}`}</option>)}
              </select>
            </label>
            <input
              ref={inputRef}
              className="visually-hidden"
              type="file"
              accept="image/*"
              aria-label="Choose an image"
              onChange={(event) => selectFile(event.currentTarget.files?.[0])}
            />
            <button
              className={`dropzone${dragging ? " is-dragging" : ""}`}
              type="button"
              onClick={() => inputRef.current?.click()}
              onDragOver={(event) => { event.preventDefault(); setDragging(true); }}
              onDragLeave={() => setDragging(false)}
              onDrop={(event) => { event.preventDefault(); setDragging(false); selectFile(event.dataTransfer.files[0]); }}
            >
              <span className="upload-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="none"><path d="M12 16V4m0 0L7.5 8.5M12 4l4.5 4.5M4.5 15.5v3A2.5 2.5 0 0 0 7 21h10a2.5 2.5 0 0 0 2.5-2.5v-3" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" /></svg>
              </span>
              <strong>{file ? "Replace image" : "Drop an image here"}</strong>
              <span className="drop-hint">or <u>browse files</u></span>
              <span className="file-types">JPG · PNG · WEBP <b>UP TO 10 MB</b></span>
            </button>

            {file && (
              <div className="file-card">
                <span className="file-thumbnail">IMG</span>
                <span className="file-copy"><strong>{file.name}</strong><small>{formatBytes(file.size)}</small></span>
                <button className="icon-button" type="button" onClick={clearImage} aria-label="Remove image">×</button>
              </div>
            )}

            <button className="analyze-button" type="submit" disabled={!file || !selectedModelId || modelsLoading || busy}>
              {busy ? <><span className="spinner" /> ANALYZING IMAGE</> : <>RUN DETECTION <span>↗</span></>}
            </button>
          </form>
          {modelsError && <p className="error-message" role="alert">{modelsError}</p>}
          {!modelsLoading && models.length === 0 && !modelsError && <p className="model-help">Add checkpoints under <code>artifacts/checkpoints/&lt;model&gt;/</code> or set <code>VISIONTRACK_MODEL_PATH</code>.</p>}
          <div className="panel-note"><span>i</span><p>Images are processed by your local VisionTrack API and are not stored by this interface.</p></div>
        </aside>

        <section className="result-panel" aria-label="Detection results" aria-live="polite">
          <div className="panel-heading">
            <div><span className="section-kicker">OUTPUT</span><h2>Detection canvas</h2></div>
            {result ? <span className="result-count"><b>{String(result.detections.length).padStart(2, "0")}</b> OBJECTS</span> : <span className="step-badge">02</span>}
          </div>

          <div className={`canvas${previewUrl ? " canvas-filled" : ""}`}>
            {previewUrl ? (
              <div className="image-frame">
                <img src={previewUrl} alt="Selected image for object detection" />
                {result && (
                  <svg className="detection-overlay" viewBox={`0 0 ${result.image_width} ${result.image_height}`} preserveAspectRatio="none" aria-label={`${result.detections.length} detections overlaid on image`}>
                    {result.detections.map((detection, index) => {
                      const [x1, y1, x2, y2] = detection.bbox_xyxy;
                      const color = boxColors[detection.class_id % boxColors.length];
                      return <g key={`${detection.class_id}-${index}`} style={{ color }}>
                        <rect className="box-outline" x={x1} y={y1} width={Math.max(0, x2 - x1)} height={Math.max(0, y2 - y1)} />
                        <text className="box-label" x={x1} y={Math.max(24, y1 - 6)}>{detection.class_name} · {Math.round(detection.confidence * 100)}%</text>
                      </g>;
                    })}
                  </svg>
                )}
                {busy && <div className="image-loading"><span className="spinner" /> SCANNING FRAME</div>}
              </div>
            ) : (
              <div className="empty-canvas">
                <div className="empty-target" aria-hidden="true"><span /><span /><span /><span /><i>+</i></div>
                <strong>Your canvas is waiting</strong>
                <span>Choose an image to preview detection output</span>
                <div className="empty-meta">NO INPUT <i /> NO OUTPUT</div>
              </div>
            )}
          </div>

          {error && <div className="error-banner" role="alert"><b>!</b><p>{error}</p></div>}
          {result && <div className="result-footer">
            <div className="dimensions"><span>FRAME SIZE</span><strong>{result.image_width} <i>×</i> {result.image_height}</strong></div>
            <div className="detection-list">
              <span className="section-kicker">DETECTED CLASSES</span>
              {result.detections.length ? <div className="class-chips">{Array.from(new Set(result.detections.map((item) => item.class_name))).map((name) => <span className="class-chip" key={name}><i />{name}</span>)}</div> : <p className="no-detections">No objects found in this image.</p>}
            </div>
          </div>}
        </section>
      </section>

      <footer className="footer-bar"><span>VISIONTRACK AI <i>·</i> MULTI-DATASET OBJECT DETECTION &amp; TRACKING</span><span>LOCAL INFERENCE WORKSPACE <b>●</b></span></footer>
      </div>
      <div hidden={activeLab !== "video"}>
        <VideoLab />
      </div>
      <div hidden={activeLab !== "experiments"}>
        <ExperimentLab />
      </div>
    </main>
  );
}
