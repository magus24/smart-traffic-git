import logging
from config import DETECTOR_TYPE, MODEL_PATH, INPUT_SIZE

logger = logging.getLogger(__name__)

class DetectorFactory:
    @staticmethod
    def get_detector():
        logger.info(f"Инициализация детектора: backend={DETECTOR_TYPE}, model={MODEL_PATH}")

        if DETECTOR_TYPE == "efficientdet":
            from .efficientdet_detector import EfficientDetDetector
            return EfficientDetDetector(MODEL_PATH, input_size=INPUT_SIZE)

        elif DETECTOR_TYPE == "yolo":
            # Legacy fallback — требует установки ultralytics
            from .yolo_detector import YOLODetector
            return YOLODetector(MODEL_PATH)

        else:
            raise ValueError(f"Неизвестный тип детектора: {DETECTOR_TYPE}")
