"""Check the local Python stack without starting CARLA or fetching weights."""

import argparse
from importlib.metadata import version

import carla
import cv2
import matplotlib
import numpy as np
import scipy
import torch
import torchvision
from torchvision.models.optical_flow import raft_small


def check_stack(backend: str) -> None:
    print(f"CARLA client {version('carla')}, OpenCV {cv2.__version__}, "
          f"NumPy {np.__version__}, SciPy {scipy.__version__}, "
          f"Matplotlib {matplotlib.__version__}")
    print(f"PyTorch {torch.__version__}, torchvision {torchvision.__version__}")
    if not callable(raft_small) or not callable(cv2.solvePnPRansac):
        raise RuntimeError("RAFT or PnP is unavailable")
    cv2.ORB_create()
    if backend == "cu128":
        if torch.version.cuda != "12.8" or not torch.cuda.is_available():
            raise RuntimeError("Expected CUDA 12.8 build and a visible NVIDIA GPU")
        print(torch.cuda.get_device_name(0))
        device = "cuda"
    else:
        if torch.version.cuda is not None:
            raise RuntimeError("Expected CPU-only PyTorch")
        device = "cpu"
    x = torch.tensor([2.0, 3.0], device=device)
    if x.dot(x).item() != 13:
        raise RuntimeError("Tensor computation failed")
    print(f"Python stack OK ({device})")


def check_server() -> None:
    client = carla.Client("127.0.0.1", 2000)
    client.set_timeout(10.0)
    local, remote = client.get_client_version(), client.get_server_version()
    print(f"CARLA client {local}, server {remote}")
    if local != remote:
        raise RuntimeError("CARLA client and server versions differ")
    world = client.get_world()
    if world.get_settings().no_rendering_mode:
        raise RuntimeError("Rendering disabled. Camera sensors need rendering.")
    library = world.get_blueprint_library()
    for name in ("rgb", "depth", "instance_segmentation"):
        library.find(f"sensor.camera.{name}")
    print("Server connected. RGB, depth and instance camera blueprints available.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("cpu", "cu128", "server"))
    mode = parser.parse_args().mode
    if mode == "server":
        check_server()
    else:
        check_stack(mode)
