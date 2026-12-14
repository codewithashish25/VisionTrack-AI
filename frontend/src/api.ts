import type { ExperimentRegistry, FrameDetections, JobStatus, ModelRegistry, VideoJobResult } from "./types";

export class ApiError extends Error {
  constructor(message: string, readonly status: number) {
    super(message);
    this.name = "ApiError";
  }
}

const apiBaseUrl = (import.meta.env.VITE_API_BASE_URL ?? "").replace(/\/$/, "");

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${apiBaseUrl}${path}`, init);
  } catch {
    throw new ApiError("Could not reach the VisionTrack API. Check that the backend is running.", 0);
  }

  const payload: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = typeof payload === "object" && payload !== null && "detail" in payload
      ? String(payload.detail)
      : `Request failed with status ${response.status}`;
    throw new ApiError(detail, response.status);
  }
  return payload as T;
}

export async function detectImage(file: File, modelId: string): Promise<FrameDetections> {
  const body = new FormData();
  body.append("file", file);
  body.append("model_id", modelId);
  return requestJson<FrameDetections>("/api/detect/image", { method: "POST", body });
}

export async function submitVideo(file: File, lineY: number, modelId: string): Promise<JobStatus> {
  const body = new FormData();
  body.append("file", file);
  body.append("line_y", String(lineY));
  body.append("model_id", modelId);
  return requestJson<JobStatus>("/api/jobs/video", { method: "POST", body });
}

export function getJobStatus(jobId: string): Promise<JobStatus> {
  return requestJson<JobStatus>(`/api/jobs/${encodeURIComponent(jobId)}`);
}

export function getJobResult(jobId: string): Promise<VideoJobResult> {
  return requestJson<VideoJobResult>(`/api/jobs/${encodeURIComponent(jobId)}/result`);
}

export function getVideoUrl(path: string): string {
  return `${apiBaseUrl}${path}`;
}

export function getExperiments(): Promise<ExperimentRegistry> {
  return requestJson<ExperimentRegistry>("/api/experiments");
}

export function getModels(): Promise<ModelRegistry> {
  return requestJson<ModelRegistry>("/api/models");
}
