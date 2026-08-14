from abc import ABC, abstractmethod
import cv2
import numpy as np

class BaseDetector(ABC):
    def __init__(self, model_path, confidence_threshold=0.4):
        self.model_path = model_path
        self.confidence_threshold = confidence_threshold

        # Целевые COCO-классы для проекта умного светофора
        self.target_classes = {
            0: "person",
            1: "bicycle",
            2: "car",
            3: "motorcycle",
            5: "bus",
            7: "truck"
        }

        # ID классов транспортных средств (без person/bicycle)
        self.vehicle_ids = {2, 3, 5, 7}
        # ID классов пешеходов/велосипедистов
        self.pedestrian_ids = {0, 1}

    @abstractmethod
    def detect(self, frame):
        """
        Должен возвращать список детекций:
        [{"bbox": [x1, y1, x2, y2], "score": float, "class_id": int, "class_name": str}, ...]
        """
        pass

    def draw_detections(self, frame, detections):
        """Отрисовка рамок и подсчёт объектов (общий метод для всех бэкендов)."""
        cars_count = 0
        person_count = 0
        emergency = False

        for det in detections:
            class_id = det["class_id"]
            if class_id not in self.target_classes:
                continue

            x1, y1, x2, y2 = det["bbox"]
            score = det["score"]
            class_name = det["class_name"]

            if class_id in self.vehicle_ids:
                cars_count += 1
                if class_id in (5, 7):  # bus / truck — спецтранспорт
                    color = (0, 0, 255)
                    emergency = True
                else:
                    color = (0, 255, 0)
            elif class_id in self.pedestrian_ids:
                person_count += 1
                color = (255, 200, 0)  # голубой (BGR)
            else:
                continue

            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 1)
            label = f"{class_name} {score:.2f}"
            cv2.putText(frame, label, (x1, y1 - 4),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)

        h, w, _ = frame.shape
        cv2.putText(frame, f"Cars: {cars_count}", (10, h - 22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)
        cv2.putText(frame, f"Persons: {person_count}", (10, h - 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 200, 0), 1)

        return frame, cars_count, person_count, emergency
