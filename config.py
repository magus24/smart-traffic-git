
MIN_GREEN_TIME = 10
MAX_GREEN_TIME = 80

YELLOW_TIME = 3
RED_BUFFER_TIME = 15 

WEIGHT_CARS = 1.0
WEIGHT_WAIT = 1.2

# ─── Детектор ───────────────────────────────────────────────
# Основная модель: EfficientDet-Lite0 (TFLite / MediaPipe)
DETECTOR_TYPE = "efficientdet"
EDET_MODEL_PATH = "assets/models/efficientdet_lite0.tflite"

# Legacy fallback (требует ultralytics):
# DETECTOR_TYPE = "yolo"
# YOLO_MODEL_PATH = "assets/models/yolov8n.pt"

MODEL_PATH = EDET_MODEL_PATH

# ─── Производительность ─────────────────────────────────────
# Интервал между запусками детекции (мс). Видео показывается плавно,
# а тяжёлый инференс запускается только раз в N мс.
DETECTION_INTERVAL_MS = 500

# Размер входного кадра для инференса (px). Меньше = быстрее.
INPUT_SIZE = 320

# ─── Режимы и Веб-камеры ────────────────────────────────────
# Режим по умолчанию ("video" или "camera")
DEFAULT_MODE = "video"

# Индексы камер по умолчанию
DEFAULT_CAMERA_A = 0
DEFAULT_CAMERA_B = 1

# Разрешение и FPS веб-камер
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
CAMERA_FPS = 30

