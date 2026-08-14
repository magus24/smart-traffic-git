import sys
import os

print(f"Python Version: {sys.version}")

try:
    import cv2
    print(f"OpenCV Version: {cv2.__version__}")
except ImportError:
    print("OpenCV not found")

try:
    import numpy as np
    print(f"Numpy Version: {np.__version__}")
except ImportError:
    print("Numpy not found")

try:
    import tflite_runtime.interpreter as tflite
    print("tflite-runtime found")
except ImportError:
    print("tflite-runtime NOT found")

try:
    import tensorflow as tf
    print(f"TensorFlow Version: {tf.__version__}")
except ImportError:
    print("TensorFlow NOT found")

try:
    import mediapipe as mp
    print(f"MediaPipe Version: {mp.__version__}")
except ImportError:
    print("MediaPipe NOT found")

# Проверка файлов моделей
model_path = "assets/models/efficientdet_lite0.tflite"
if os.path.exists(model_path):
    print(f"Model found: {model_path} ({os.path.getsize(model_path)} bytes)")
else:
    print(f"Model NOT found at: {model_path}")
