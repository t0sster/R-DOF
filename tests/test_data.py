from pathlib import Path

import numpy as np
import pytest

from rdof.data.schema import RGBDFrame, SequenceId
from rdof.data.splits import validate_splits


def test_scenarios_are_separate_recordings_of_the_same_route():
    first = SequenceId("Town03", "static", 1, 1)
    second = SequenceId("Town03", "multi_dynamic", 1, 2)
    assert first.relative_path == Path("sequences/Town03/static/route_001_take_01")
    assert second.relative_path == Path("sequences/Town03/multi_dynamic/route_001_take_02")
    validate_splits({
        "train": [first, second],
        "test": [SequenceId("Town05", "static", 1, 1)],
    })


@pytest.mark.parametrize("scenario,take", [("single_dynamic", 1), ("static", 2)])
def test_route_cannot_cross_split_boundaries(scenario, take):
    with pytest.raises(ValueError, match="both train and test"):
        validate_splits({
            "train": [SequenceId("Town03", "static", 1, 1)],
            "test": [SequenceId("Town03", scenario, 1, take)],
        })


def test_duplicate_take_and_unsafe_path_are_rejected():
    seq = SequenceId("Town03", "static", 1, 1)
    with pytest.raises(ValueError, match="Duplicate sequence"):
        validate_splits({"val": [seq, seq]})
    with pytest.raises(ValueError, match="Invalid map"):
        SequenceId("../Town03", "static", 1, 1)


def test_depth_must_align_with_rgb_and_focal_length_must_be_positive():
    seq = SequenceId("Town03", "static", 1, 1)
    rgb = np.zeros((3, 5, 3), dtype=np.uint8)
    depth = np.full((3, 5), 2.5, dtype=np.float32)
    K = np.array([[4., 0., 2.], [0., 4., 1.], [0., 0., 1.]])
    frame = RGBDFrame(seq, 5, 0.25, rgb, depth, K)
    assert frame.depth_m[1, 2] == 2.5
    with pytest.raises(ValueError, match="aligned"):
        RGBDFrame(seq, 5, 0.25, rgb, depth.T, K)
    with pytest.raises(ValueError, match="intrinsics"):
        RGBDFrame(seq, 5, 0.25, rgb, depth, np.diag([0., 4., 1.]))
