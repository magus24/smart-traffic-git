import logging
import os
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from .base_detector import BaseDetector

logger = logging.getLogger(__name__)

class EfficientDetDetector(BaseDetector):
    """
    Детектор на базе EfficientDet-Lite0 через MediaPipe Tasks API.
    Основная модель проекта для CPU-инференса.
    """
    def __init__(self, model_path, confidence_threshold=0.5, input_size=320):
        super().__init__(model_path, confidence_threshold)
        self.input_size = input_size

        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"Модель не найдена: {model_path}. "
                f"Убедитесь, что файл efficientdet_lite0.tflite лежит в assets/models/"
            )

        try:
            base_options = python.BaseOptions(model_asset_path=model_path)
            options = vision.ObjectDetectorOptions(
                base_options=base_options,
                running_mode=vision.RunningMode.IMAGE,
                max_results=20,
                score_threshold=confidence_threshold
            )
            self.detector = vision.ObjectDetector.create_from_options(options)
            logger.info(f"EfficientDet загружен: {model_path} "
                        f"(threshold={confidence_threshold}, input={input_size}px)")
        except Exception as e:
            raise RuntimeError(
                f"Не удалось загрузить TFLite модель: {model_path}. Ошибка: {e}"
            ) from e

        # Маппинг имён категорий MediaPipe → COCO class_id
        self._label_to_id = {
            "person": 0,
            "bicycle": 1,
            "car": 2,
            "motorcycle": 3,
            "bus": 5,
            "truck": 7,
        }

    def detect(self, frame):
        """
        Инференс кадра с предварительным resize для ускорения.
        Input: BGR numpy array (OpenCV)
        Output: List[dict] — unified detection format
        """
        if frame is None:
            return []

        orig_h, orig_w = frame.shape[:2]

        # Resize для ускорения (MediaPipe всё равно ресайзит внутри,
        # но мы экономим на cvtColor и копировании большого массива)
        if orig_w > self.input_size or orig_h > self.input_size:
            scale = self.input_size / max(orig_w, orig_h)
            new_w = int(orig_w * scale)
            new_h = int(orig_h * scale)
            resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
        else:
            resized = frame
            scale = 1.0
            new_w, new_h = orig_w, orig_h

        # BGR → RGB
        rgb_frame = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        # Инференс
        try:
            detection_result = self.detector.detect(mp_image)
        except Exception as e:
            logger.error(f"Ошибка инференса EfficientDet: {e}")
            return []

        detections = []
        inv_scale = 1.0 / scale  # для обратного масштабирования bbox

        for detection in detection_result.detections:
            category = detection.categories[0]
            class_name = category.category_name
            score = category.score

            if class_name not in self._label_to_id:
                continue

            bbox = detection.bounding_box

            # Обратное масштабирование bbox к размеру оригинального кадра
            x1 = max(0, int(bbox.origin_x * inv_scale))
            y1 = max(0, int(bbox.origin_y * inv_scale))
            x2 = min(orig_w, int((bbox.origin_x + bbox.width) * inv_scale))
            y2 = min(orig_h, int((bbox.origin_y + bbox.height) * inv_scale))

            detections.append({
                "bbox": [x1, y1, x2, y2],
                "score": float(score),
                "class_id": self._label_to_id[class_name],
                "class_name": class_name,
            })

        return detections
