import cv2
import numpy as np
import os
from vision.detector_factory import DetectorFactory
from config import DETECTOR_TYPE, MODEL_PATH

def test_detector():
    print(f"--- Testing Detector ---")
    print(f"Backend: {DETECTOR_TYPE}")
    print(f"Model: {MODEL_PATH}")

    if not os.path.exists(MODEL_PATH):
        print(f"ERROR: Model file not found at {MODEL_PATH}")
        return

    try:
        # 1. Initialization
        detector = DetectorFactory.get_detector()
        print("1. Initialization: SUCCESS")

        # 2. Dummy Frame
        dummy_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        # Нарисуем белый прямоугольник, чтобы модель имела хоть какой-то вход
        cv2.rectangle(dummy_frame, (100, 100), (200, 200), (255, 255, 255), -1)
        
        # 3. Detection
        detections = detector.detect(dummy_frame)
        print(f"2. Detection: SUCCESS (found {len(detections)} objects)")

        # 4. Drawing
        annotated_frame, count, persons, emergency = detector.draw_detections(dummy_frame, detections)
        print(f"3. Drawing: SUCCESS (Cars: {count}, Persons: {persons}, Emergency: {emergency})")

        print("--- Final Check: PASSED ---")

    except Exception as e:
        print(f"ERROR: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_detector()
