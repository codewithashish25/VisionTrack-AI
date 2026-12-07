import type { FrameDetections } from "./types";

export class ApiError extends Error {
  constructor(message: string, readonly status: number) {
    super(message);
    this.name = "ApiError";
  }
}

const apiBaseUrl = (import.meta.env.VITE_API_BASE_URL ?? "").replace(/\/$/, "");

export async function detectImage(file: File): Promise<FrameDetections> {
  const body = new FormData();
  body.append("file", file);

  let response: Response;
  try {
    response = await fetch(`${apiBaseUrl}/api/detect/image`, { method: "POST", body });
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
  return payload as FrameDetections;
}
