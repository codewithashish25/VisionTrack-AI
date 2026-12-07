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
