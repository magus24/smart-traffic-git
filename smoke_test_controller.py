import cv2
import numpy as np
from unittest.mock import MagicMock

# Заглушки для функций OpenCV GUI для предотвращения открытия окон в headless окружении
cv2.namedWindow = MagicMock()
cv2.resizeWindow = MagicMock()
cv2.imshow = MagicMock()
cv2.waitKey = MagicMock(return_value=-1)
cv2.getWindowImageRect = MagicMock(return_value=(0, 0, 1000, 800))
cv2.setMouseCallback = MagicMock()


from models.lane import Lane
from models.phase import Phase
from controller.traffic_controller import TrafficController
from vision.detector_factory import DetectorFactory
from vision.sources import FakeVideoSource

def smoke_test_controller():
    print(f"--- Smoke Testing Controller ---")
    try:
        # 1. Setup
        detector = DetectorFactory.get_detector()
        lane1 = Lane("lane_1")
        phase1 = Phase("TestPhase", [lane1])
        
        sources = {
            "lane_1": FakeVideoSource("lane_1")
        }
        
        controller = TrafficController([phase1], detector, sources, mode="video")
        print("1. Controller Init: SUCCESS")

        # 2. Update cycle via non-blocking tick
        controller.tick(delta=0.1)
        print(f"2. controller.tick: SUCCESS (Lane cars: {lane1.cars})")

        # 3. Mode check
        print(f"3. Phase calculate: {phase1.calculate_green_time()}s")
        
        print("--- Final Check: PASSED ---")

    except Exception as e:
        print(f"ERROR: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    smoke_test_controller()
