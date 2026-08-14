import time
import sys
import cv2
from config import *
from models.lane import Lane
from models.phase import Phase
from controller.traffic_controller import TrafficController
from vision.detector_factory import DetectorFactory
from vision.sources import VideoFileSource, WebCameraSource

class SmartSvetoforApp:
    def __init__(self, initial_mode="video", camera_a=0, camera_b=1):
        self.current_mode = initial_mode
        self.camera_a = camera_a
        self.camera_b = camera_b
        self.running = True

        # Индекс наведенной кнопки на экране
        self.hovered_btn_idx = -1

        # Инициализация детектора через общую фабрику
        self.detector = DetectorFactory.get_detector()
        self.controller = None
        self.camera_scan_results = None

        # Инициализируем окно OpenCV сразу при старте, чтобы избежать ошибки NULL Window в setMouseCallback
        cv2.namedWindow("Traffic System", cv2.WINDOW_NORMAL)
        cv2.resizeWindow("Traffic System", 1000, 800)
        cv2.waitKey(1)
        cv2.setMouseCallback("Traffic System", self.on_mouse_event)

        # Инициализируем стартовый режим
        self.switch_mode(self.current_mode)


    def switch_mode(self, mode):
        # 1. Освобождаем ресурсы предыдущего режима
        if self.controller is not None and self.controller.sources:
            for src in self.controller.sources.values():
                src.release()

        self.current_mode = mode

        # 2. Инициализируем сущности полос, фаз и источников под выбранный режим
        if mode == "video":
            print("[APP] Переключение в Demo Video Mode...")
            lane1 = Lane("lane_1")
            lane2 = Lane("lane_2")
            lane3 = Lane("lane_3")
            lane4 = Lane("lane_4")

            phase1 = Phase("Gorizontal", [lane1, lane2])
            phase2 = Phase("Vertical", [lane3, lane4])
            phases = [phase1, phase2]

            sources = {
                "lane_1": VideoFileSource("lane_1", "videos/vid1.mp4"),
                "lane_2": VideoFileSource("lane_2", "videos/vid2.mp4"),
                "lane_3": VideoFileSource("lane_3", "videos/vid3.mp4"),
                "lane_4": VideoFileSource("lane_4", "videos/vid4.mp4"),
            }
        else:  # camera
            print(f"[APP] Переключение в Live Camera Mode (Камера A: {self.camera_a}, Камера B: {self.camera_b})...")
            lane_a = Lane("Camera A Lane")
            lane_b = Lane("Camera B Lane")

            phase_a = Phase("Camera A Phase", [lane_a])
            phase_b = Phase("Camera B Phase", [lane_b])
            phases = [phase_a, phase_b]

            sources = {
                "Camera A Lane": WebCameraSource("Camera A Lane", self.camera_a, CAMERA_WIDTH, CAMERA_HEIGHT),
                "Camera B Lane": WebCameraSource("Camera B Lane", self.camera_b, CAMERA_WIDTH, CAMERA_HEIGHT),
            }

        # 3. Инъецируем зависимости в контроллер
        self.controller = TrafficController(phases, self.detector, sources, mode=mode)


    def restart_mode(self):
        if self.controller is not None:
            print("[APP] Перезапуск текущего режима...")
            for src in self.controller.sources.values():
                src.reset()
            self.controller.timer = 0


    def check_cameras(self):
        print("\n=== СКАНИРОВАНИЕ ВЕБ-КАМЕР (Индексы 0 - 3) ===")
        self.camera_scan_results = {}
        for idx in range(4):
            cap = cv2.VideoCapture(idx)
            if cap is not None and cap.isOpened():
                self.camera_scan_results[idx] = True
                print(f"Камера с индексом [{idx}]: Доступна")
                cap.release()
            else:
                self.camera_scan_results[idx] = False
                print(f"Камера с индексом [{idx}]: Недоступна")
        print("=============================================\n")


    def get_button_layout(self, win_w, win_h):
        # Описание кнопок в футере
        footer_h = 35
        btn_w = 160
        btn_spacing = 20
        # 5 кнопок
        total_w = 5 * btn_w + 4 * btn_spacing
        margin_l = (win_w - total_w) // 2

        layout = []
        labels = [
            "1: VIDEO MODE",
            "2: CAMERA MODE",
            "C: DIAGNOSE",
            "R: RESTART",
            "ESC: EXIT"
        ]

        for i in range(5):
            x1 = margin_l + i * (btn_w + btn_spacing)
            x2 = x1 + btn_w
            y1 = win_h - footer_h + 4
            y2 = win_h - 4
            layout.append((x1, y1, x2, y2, labels[i]))

        return layout


    def handle_button_click(self, btn_idx):
        if btn_idx == 0:
            if self.current_mode != "video":
                self.switch_mode("video")
        elif btn_idx == 1:
            if self.current_mode != "camera":
                self.switch_mode("camera")
        elif btn_idx == 2:
            self.check_cameras()
        elif btn_idx == 3:
            self.restart_mode()
        elif btn_idx == 4:
            self.running = False


    def handle_key(self, key):
        if key == 255 or key == 0:
            return

        # Если на экране висит оверлей результатов сканирования, любое нажатие закрывает его
        if self.camera_scan_results is not None:
            self.camera_scan_results = None
            return

        # Также оставляем поддержку хоткеев клавиатуры
        if key == ord('1'):
            if self.current_mode != "video":
                self.switch_mode("video")
        elif key == ord('2'):
            if self.current_mode != "camera":
                self.switch_mode("camera")
        elif key in (ord('c'), ord('C')):
            self.check_cameras()
        elif key in (ord('r'), ord('R')):
            self.restart_mode()


    def on_mouse_event(self, event, x, y, flags, param):
        try:
            _, _, win_w, win_h = cv2.getWindowImageRect("Traffic System")
        except cv2.error:
            win_w, win_h = 1000, 800

        layout = self.get_button_layout(win_w, win_h)

        # 1. Отслеживание наведения мыши (Hover)
        if event == cv2.EVENT_MOUSEMOVE:
            found_idx = -1
            for idx, (x1, y1, x2, y2, _) in enumerate(layout):
                if x1 <= x <= x2 and y1 <= y <= y2:
                    found_idx = idx
                    break
            self.hovered_btn_idx = found_idx

        # 2. Обработка клика
        elif event == cv2.EVENT_LBUTTONDOWN:
            # Если висит сканирование камер, клик по экрану закрывает его
            if self.camera_scan_results is not None:
                self.camera_scan_results = None
                return

            for idx, (x1, y1, x2, y2, _) in enumerate(layout):
                if x1 <= x <= x2 and y1 <= y <= y2:
                    self.handle_button_click(idx)
                    break


    def run(self):
        last_tick = time.time()
        print("[APP] Приложение Smartsvetofor успешно запущено.")
        print("[APP] Вы можете кликать мышкой по кнопкам на экране внизу окна.")

        while self.running:
            t_start = time.time()
            now = t_start
            delta = now - last_tick
            last_tick = now

            # Передаем hovered_btn_idx для интерактивной подсветки кнопок
            self.controller.tick(delta, self.camera_scan_results, self.camera_a, self.camera_b, self.hovered_btn_idx)

            elapsed = time.time() - t_start
            wait_ms = max(1, int(33 - elapsed * 1000))
            key = cv2.waitKey(wait_ms) & 0xFF

            if key == 27:  # ESC
                print("[APP] Завершение работы...")
                break

            self.handle_key(key)

        # Освобождение ресурсов при выходе
        if self.controller is not None:
            for src in self.controller.sources.values():
                src.release()
        cv2.destroyAllWindows()
