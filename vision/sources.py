import cv2
import numpy as np

class BaseVideoSource:
    def __init__(self, name):
        self.name = name

    def read(self):
        """Returns (ret, frame)"""
        raise NotImplementedError

    def release(self):
        pass

    def reset(self):
        pass

class VideoFileSource(BaseVideoSource):
    def __init__(self, name, filepath):
        super().__init__(name)
        self.filepath = filepath
        self.cap = cv2.VideoCapture(filepath)
        if self.cap is not None:
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    def read(self):
        if self.cap is None or not self.cap.isOpened():
            return False, None
        ret, frame = self.cap.read()
        if not ret:
            # Loop video
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self.cap.read()
        return ret, frame

    def release(self):
        if self.cap is not None:
            self.cap.release()

    def reset(self):
        self.release()
        self.cap = cv2.VideoCapture(self.filepath)
        if self.cap is not None:
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

class WebCameraSource(BaseVideoSource):
    def __init__(self, name, camera_index, width=640, height=480):
        super().__init__(name)
        self.camera_index = camera_index
        self.width = width
        self.height = height
        self.available = False
        self.cap = cv2.VideoCapture(camera_index)
        if self.cap is not None and self.cap.isOpened():
            self.available = True
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    def read(self):
        if not self.available or self.cap is None or not self.cap.isOpened():
            # Возвращаем черный кадр-заглушку с надписью, чтобы система не крашилась
            frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)
            cv2.putText(frame, f"{self.name} not available", (self.width // 6, self.height // 2),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 1, cv2.LINE_AA)
            return True, frame

        ret, frame = self.cap.read()
        if not ret or frame is None:
            frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)
            cv2.putText(frame, f"{self.name} connection lost", (self.width // 6, self.height // 2),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 1, cv2.LINE_AA)
            return True, frame

        return True, frame

    def release(self):
        if self.cap is not None:
            self.cap.release()
            self.available = False

    def reset(self):
        self.release()
        self.cap = cv2.VideoCapture(self.camera_index)
        if self.cap is not None and self.cap.isOpened():
            self.available = True
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

class FakeVideoSource(BaseVideoSource):
    def __init__(self, name, width=640, height=480):
        super().__init__(name)
        self.width = width
        self.height = height
        self._step = 0
        self.available = True

    def read(self):
        frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        cv2.rectangle(frame, (20, 20), (self.width - 20, self.height - 20), (30, 30, 30), -1)
        self._step += 1
        return True, frame

    def release(self):
        pass

    def reset(self):
        self._step = 0
