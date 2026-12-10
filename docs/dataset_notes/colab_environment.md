# Colab environment

Measured with [`notebooks/00_colab_gpu_smoke_test.ipynb`](../../notebooks/00_colab_gpu_smoke_test.ipynb). Re-run it whenever the runtime type changes, and add a new entry here.

## 2026-12-10: free Colab, T4 GPU

| Item | Value |
|---|---|
| GPU | Tesla T4, 14.6 GB VRAM |
| CUDA | 13.0 |
| Python | 3.13.18 |
| torch | 2.14.1+cu130 |
| Ultralytics | 8.4.229 (matches the pin in `requirements-training.txt`) |
| Local disk free | 112.5 GB |
| Peak GPU memory, YOLO11n, imgsz 640, batch 16 | **0.65 GB** |
| `coco8`, 3 epochs (mostly start-up time) | 28.6 s |

Raw output, also saved on Drive as `MyDrive/VisionTrack-AI/env_checks/gpu_smoke_2026-12-10.json`:

```json
{
  "checked_at": "2026-12-10T06:01:17+00:00",
  "gpu": "Tesla T4",
  "vram_gb": 14.6,
  "peak_mem_gb_yolo11n_640_b16": 0.65,
  "coco8_3_epochs_seconds": 28.6,
  "torch": "2.14.1+cu130",
  "cuda": "13.0",
  "ultralytics": "8.4.229",
  "python": "3.13.18",
  "local_disk_free_gb": 112.5
}
```

### What it means for training

- YOLO11n at batch 16 uses under 5% of the T4's memory. During the full E1 run it peaked at 3.3 GB with 7,560 training images.
- A larger model (YOLO11s) or batch size fits easily. The decision to keep E1 at YOLO11n / batch 16 is DEC-008.
- On Colab the 2 CPU cores that load and augment images are the likelier bottleneck (E1 ran at about 4.3 it/s, about 1:50 per epoch), so a bigger batch alone is not expected to shorten training much.
