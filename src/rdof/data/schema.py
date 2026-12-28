"""Shared input types for recorded sequences and RGB-D odometry."""

import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True)
class SequenceId:
    """One take of a route under a particular traffic scenario."""

    map_name: str
    scenario: str
    route_id: int
    take: int

    def __post_init__(self) -> None:
        for name in (self.map_name, self.scenario):
            if not re.fullmatch(r"[a-zA-Z0-9_-]+", name):
                raise ValueError(f"Invalid map or scenario name: {name!r}")
        for number in (self.route_id, self.take):
            if type(number) is not int or number < 0:
                raise ValueError("Route and take must be non-negative integers")

    @property
    def relative_path(self) -> Path:
        name = f"route_{self.route_id:03d}_take_{self.take:02d}"
        return Path("sequences", self.map_name, self.scenario, name)


@dataclass(frozen=True, eq=False)
class RGBDFrame:
    """Aligned RGB and optical-axis depth in metres, with intrinsics in pixels."""

    sequence: SequenceId
    frame_id: int
    timestamp_s: float
    rgb: NDArray[np.uint8]
    depth_m: NDArray[np.float32]
    K: NDArray[np.float64]

    def __post_init__(self) -> None:
        if type(self.frame_id) is not int or self.frame_id < 0 or not np.isfinite(self.timestamp_s):
            raise ValueError("Invalid frame ID or timestamp")
        if (
            self.rgb.ndim != 3
            or self.rgb.shape[2] != 3
            or self.rgb.dtype != np.uint8
            or self.rgb.size == 0
        ):
            raise ValueError("Expected a non-empty H x W x 3 uint8 RGB image")
        if self.depth_m.shape != self.rgb.shape[:2] or self.depth_m.dtype != np.float32:
            raise ValueError("Expected an aligned H x W float32 depth map")
        if (
            self.K.shape != (3, 3)
            or not np.isfinite(self.K).all()
            or self.K[0, 0] <= 0
            or self.K[1, 1] <= 0
            or self.K[1, 0] != 0
            or not np.array_equal(self.K[2], [0, 0, 1])
        ):
            raise ValueError("Invalid pinhole camera intrinsics")
