from ultralytics import YOLO
from .base_detector import BaseDetector

class YOLODetector(BaseDetector):
    """Legacy/fallback детектор на базе YOLOv8. Используйте EfficientDet как основной."""

    def __init__(self, model_path, confidence_threshold=0.4):
        super().__init__(model_path, confidence_threshold)
        self.model = YOLO(model_path)

    def detect(self, frame):
        if frame is None:
            return []

        results = self.model(frame, imgsz=416, conf=self.confidence_threshold, verbose=False)[0]

        detections = []
        if results.boxes is not None:
            boxes = results.boxes.xyxy.cpu().numpy()
            classes = results.boxes.cls.cpu().numpy()
            confs = results.boxes.conf.cpu().numpy()

            for box, cls, conf in zip(boxes, classes, confs):
                cls = int(cls)
                if cls in self.target_classes:
                    x1, y1, x2, y2 = map(int, box)
                    detections.append({
                        "bbox": [x1, y1, x2, y2],
                        "score": float(conf),
                        "class_id": cls,
                        "class_name": self.target_classes[cls],
                    })

        return detections
