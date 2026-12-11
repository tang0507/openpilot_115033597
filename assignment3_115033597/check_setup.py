"""Validate Run1 dependencies and assets without opening windows."""
from pathlib import Path
import hashlib
import importlib
import platform
import sys

root = Path(__file__).resolve().parent
print('Python:', platform.python_version())
print('Executable:', sys.executable)
for name in ('numpy', 'onnx', 'onnxruntime', 'cv2', 'matplotlib', 'pygame'):
    module = importlib.import_module(name)
    print(f'{name}: OK ({module.__version__})')
for name in ('YoloPC.py', 'preview.png', 'yolov5n_flat.onnx'):
    path = root / name
    if not path.is_file():
        raise SystemExit(f'Missing: {path}')
    print(f'{name}: {path.stat().st_size} bytes; SHA256={hashlib.sha256(path.read_bytes()).hexdigest()}')
import onnx
import cv2
import onnxruntime as ort
onnx.checker.check_model(str(root / 'yolov5n_flat.onnx'))
image = cv2.imread(str(root / 'preview.png'))
if image is None:
    raise SystemExit('Cannot decode preview.png')
print('Image H,W,C:', image.shape)
print('Available providers:', ort.get_available_providers())
print('ONNX checker: PASS')
