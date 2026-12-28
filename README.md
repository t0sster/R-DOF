# R-DOF — Robust Optical Odometry with Dynamic Objects Filtering

ITMO master's course project in Machine Learning in Robotics.

**When does filtering out moving objects improve camera motion estimates?**
R-DOF investigates how the share of feature matches on moving objects affects
trajectory error and tracking failures in CARLA.

The planned comparison uses the same camera sequences for three methods.

| Method | How it estimates camera motion |
| --- | --- |
| ORB + PnP/RANSAC | Estimates pose from matched features and depth. |
| ORB + RAFT + PnP/RANSAC | Rejects matches where optical flow disagrees with the predicted motion of a static scene, then runs the same pose estimator. |
| DeepVO | Estimates motion directly from RGB sequences. |

## Environment

Linux x86-64 with [uv](https://docs.astral.sh/uv/getting-started/installation/).
Run from the repository root.

```bash
bash scripts/setup.sh cu128 --shared
```

- `cu128` — PyTorch with CUDA 12.8 for NVIDIA GPUs (default).
- `cpu` — replace `cu128` for CPU-only tests and analysis of recorded data.
- `--shared` — add Hugging Face Hub and Trackio.
- `--dry-run` — preview dependencies without installing them.

The [CARLA 0.9.16 server](https://github.com/carla-simulator/carla/releases/tag/0.9.16)
is only needed to generate new recordings.

| Task | Command |
| --- | --- |
| Install the simulator | `bash scripts/carla.sh install` |
| Start the server | `bash scripts/carla.sh start` |
| Check the connection from another terminal | `bash scripts/carla.sh check` |

## Authors

| Student | ISU | GitHub |
| --- | --- | --- |
| Petrekeev | 505881 | [t0sster](https://github.com/t0sster) |
| Kovylin | 506696 | [etrnlcoma](https://github.com/etrnlcoma) |
