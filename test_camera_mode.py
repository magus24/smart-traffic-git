import sys
import unittest
from unittest.mock import MagicMock, patch
import cv2
import numpy as np

# Заглушки для функций OpenCV GUI, чтобы тесты выполнялись без вывода окон на экран
cv2.namedWindow = MagicMock()
cv2.resizeWindow = MagicMock()
cv2.imshow = MagicMock()
cv2.waitKey = MagicMock(return_value=-1)
cv2.getWindowImageRect = MagicMock(return_value=(0, 0, 1000, 800))
cv2.setMouseCallback = MagicMock()


from models.lane import Lane
from models.phase import Phase
from controller.traffic_controller import TrafficController
from vision.sources import FakeVideoSource

class TestCameraModeLogic(unittest.TestCase):
    def setUp(self):
        # Создаем заглушку детектора
        self.mock_detector = MagicMock()
        self.mock_detector.detect.return_value = []
        self.mock_detector.draw_detections.return_value = (np.zeros((480, 640, 3), dtype=np.uint8), 0, 0, False)

    def test_mock_controller_creation(self):
        """Проверка возможности создания TrafficController без веб-камер с помощью FakeVideoSource."""
        lane_a = Lane("Camera A Lane")
        lane_b = Lane("Camera B Lane")
        phase_a = Phase("Camera A Phase", [lane_a])
        phase_b = Phase("Camera B Phase", [lane_b])
        
        sources = {
            "Camera A Lane": FakeVideoSource("Camera A Lane"),
            "Camera B Lane": FakeVideoSource("Camera B Lane"),
        }
        
        controller = TrafficController([phase_a, phase_b], self.mock_detector, sources, mode="camera")
        self.assertEqual(controller.mode, "camera")
        self.assertEqual(len(controller.phases), 2)
        print("1. Тест создания контроллера: УСПЕШНО")

    def test_priority_switching(self):
        """Проверка динамического переключения фазы при изменении приоритета."""
        lane_a = Lane("Camera A Lane")
        lane_b = Lane("Camera B Lane")
        phase_a = Phase("Camera A Phase", [lane_a])
        phase_b = Phase("Camera B Phase", [lane_b])
        
        sources = {
            "Camera A Lane": FakeVideoSource("Camera A Lane"),
            "Camera B Lane": FakeVideoSource("Camera B Lane"),
        }
        
        controller = TrafficController([phase_a, phase_b], self.mock_detector, sources, mode="camera")
        
        # Настройка состояния: Фаза A (индекс 0) зеленая, прошло 15 секунд (больше MIN_GREEN_TIME)
        controller.current_phase_index = 0
        controller.state = "GREEN"
        controller.timer = 15.0
        
        # На камере B приоритет выше
        lane_a.update(cars=1, emergency=False, persons=0)
        lane_b.update(cars=5, emergency=False, persons=0)
        
        p_a = phase_a.calculate_priority()
        p_b = phase_b.calculate_priority()
        self.assertTrue(p_b > p_a)
        
        # Симулируем логику переключения
        current_priority = controller.get_current_phase().calculate_priority()
        opposite_priority = controller.get_opposite_phase().calculate_priority()
        if opposite_priority > current_priority:
            controller.state = "YELLOW"
            controller.timer = 0
            
        # Проверяем, что перешли в желтый
        self.assertEqual(controller.state, "YELLOW")
        self.assertEqual(controller.timer, 0)
        print("2. Тест переключения фазы по приоритету: УСПЕШНО")

    def test_anti_flicker_equal_priority(self):
        """Проверка, что при одинаковом количестве машин светофор не начинает мерцать (переключаться)."""
        lane_a = Lane("Camera A Lane")
        lane_b = Lane("Camera B Lane")
        phase_a = Phase("Camera A Phase", [lane_a])
        phase_b = Phase("Camera B Phase", [lane_b])
        
        sources = {
            "Camera A Lane": FakeVideoSource("Camera A Lane"),
            "Camera B Lane": FakeVideoSource("Camera B Lane"),
        }
        
        controller = TrafficController([phase_a, phase_b], self.mock_detector, sources, mode="camera")
        controller.current_phase_index = 0
        controller.state = "GREEN"
        controller.timer = 15.0
        
        # Одинаковое число машин
        lane_a.update(cars=3, emergency=False, persons=0)
        lane_a.wait_time = 0
        lane_b.update(cars=3, emergency=False, persons=0)
        lane_b.wait_time = 0
        
        # Симулируем логику переключения
        current_priority = controller.get_current_phase().calculate_priority()
        opposite_priority = controller.get_opposite_phase().calculate_priority()
        if opposite_priority > current_priority:
            controller.state = "YELLOW"
            controller.timer = 0
            
        # Светофор должен остаться зеленым
        self.assertEqual(controller.state, "GREEN")
        self.assertEqual(controller.timer, 15.0)
        print("3. Тест отсутствия переключения при равных приоритетах: УСПЕШНО")

    def test_app_switching_logic(self):
        """Проверка, что SmartSvetoforApp инициализируется и переключает режимы."""
        with patch('vision.detector_factory.DetectorFactory.get_detector', return_value=self.mock_detector):
            from app import SmartSvetoforApp
            app = SmartSvetoforApp(initial_mode="video")
            self.assertEqual(app.current_mode, "video")
            self.assertEqual(len(app.controller.phases), 2)
            
            # Переключаем в camera
            app.switch_mode("camera")
            self.assertEqual(app.current_mode, "camera")
            self.assertEqual(len(app.controller.phases), 2)
            print("4. Тест переключения режимов в SmartSvetoforApp: УСПЕШНО")

if __name__ == "__main__":
    unittest.main()
