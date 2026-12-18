export type Detection = {
  class_id: number;
  class_name: string;
  confidence: number;
  bbox_xyxy: [number, number, number, number];
};

export type FrameDetections = {
  frame_index: number;
  image_width: number;
  image_height: number;
  detections: Detection[];
};

export type ModelInfo = { id: string; name: string; file_available: boolean };
export type ModelRegistry = { models: ModelInfo[]; configured_model_id: string | null };

export type JobStatus = {
  job_id: string;
  job_type: "video";
  status: "queued" | "processing" | "completed" | "failed";
  model_id: string | null;
  line_y: number;
  frames_processed: number;
  frames_total: number | null;
  created_at: string;
  completed_at: string | null;
  error: string | null;
};

export type VideoJobMetrics = {
  frames_processed: number;
  detections_count: number;
  unique_tracks: number;
  line_crossings_up: number;
  line_crossings_down: number;
  class_counts: Record<string, number>;
  processing_seconds: number | null;
  processing_fps: number | null;
};

export type VideoJobResult = {
  job_id: string;
  status: "completed";
  video_url: string;
  metrics: VideoJobMetrics;
};

export type ClassMetrics = {
  class_name: string;
  precision: number;
  recall: number;
  f1: number;
};

export type ExperimentInfo = {
  experiment_id: string;
  name: string;
  model_id: string;
  dataset: string;
  evaluation_split: string;
  test_images: number;
  map50: number;
  map50_95: number;
  confidence: number;
  precision: number;
  recall: number;
  f1: number;
  per_class: ClassMetrics[];
  known_limitations: string[];
};

export type ExperimentRegistry = { experiments: ExperimentInfo[] };
