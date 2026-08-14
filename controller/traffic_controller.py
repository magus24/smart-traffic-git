import time
import cv2
import numpy as np
from config import *

GREEN_UPDATE_INTERVAL = 2

class TrafficController:
    def __init__(self, phases, detector, sources, mode="video"):
        self.phases = phases
        self.detector = detector  # Инъекция зависимости
        self.sources = sources    # dict of name -> BaseVideoSource
        self.mode = mode          # "video" или "camera"
        self.current_phase_index = 0

        self.state = "GREEN"
        self.timer = 0

        self.current_green_time = self.get_current_phase().calculate_green_time()
        self.next_green_time = self.calculate_next_green()

        self.camera_data = {}

        self.last_tick = time.time()
        self.last_green_update = time.time()

        # Кэш детекций: последний результат для каждой полосы
        self._cached_detections = {}
        self._last_detect_time = 0
        self._detect_interval = DETECTION_INTERVAL_MS / 1000.0  # в секунды


    def get_current_phase(self):
        return self.phases[self.current_phase_index]

    def get_opposite_phase(self):
        return self.phases[(self.current_phase_index + 1) % len(self.phases)]

    def calculate_next_green(self):
        return self.get_opposite_phase().calculate_green_time()


    def get_color(self, state):
        if state == "GREEN":
            return (0, 255, 0)
        elif state == "YELLOW":
            return (0, 255, 255)
        else:
            return (0, 0, 255)


    def update_cameras(self):
        now = time.time()
        need_detect = (now - self._last_detect_time) >= self._detect_interval

        if need_detect:
            self._last_detect_time = now

        self.camera_data = {}
        for phase in self.phases:
            for lane in phase.lanes:
                source = self.sources.get(lane.name)
                if source is None:
                    continue

                ret, frame = source.read()
                if not ret or frame is None:
                    # Создаем черную заглушку, если кадр не прочитан
                    frame = np.zeros((480, 640, 3), dtype=np.uint8)
                    cv2.putText(frame, f"{lane.name} not available", (100, 240),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 1, cv2.LINE_AA)
                    cars, persons, emergency = 0, 0, False
                else:
                    if need_detect:
                        detections = self.detector.detect(frame)
                        self._cached_detections[lane.name] = detections
                    else:
                        detections = self._cached_detections.get(lane.name, [])

                    frame, cars, persons, emergency = self.detector.draw_detections(frame, detections)

                if need_detect:
                    lane.update(cars, emergency, persons)

                self.camera_data[lane.name] = (frame, cars, persons)


    def update_green_times(self):
        if self.mode == "video":
            now = time.time()
            if now - self.last_green_update >= GREEN_UPDATE_INTERVAL:
                self.current_green_time = self.get_current_phase().calculate_green_time()
                self.next_green_time = self.calculate_next_green()
                self.last_green_update = now


    def switch_phase(self):
        self.current_phase_index = (self.current_phase_index + 1) % len(self.phases)
        self.timer = 0
        self.state = "GREEN"

        if self.mode == "video":
            self.current_green_time = self.get_current_phase().calculate_green_time()
            self.next_green_time = self.calculate_next_green()
            self.last_green_update = time.time()


    def draw_overlay_card(self, frame, lane, lane_state, cars, persons):
        h, w = frame.shape[:2]

        if self.mode == "video":
            # Увеличенные тексты для Demo Video Mode
            card_w = int(w * 0.44)
            card_h = int(h * 0.38)
            overlay = frame.copy()
            cv2.rectangle(overlay, (8, 8), (card_w, card_h), (0, 0, 0), -1)
            cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)

            color = self.get_color(lane_state)
            font = cv2.FONT_HERSHEY_SIMPLEX
            scale = 0.55
            thick = 2

            lines = [
                f"Source: {lane.name}",
                f"Light: {lane_state}",
                f"Cars: {cars}",
                f"Persons: {persons}",
                f"Timer: {int(self.timer)}s"
            ]
            y = 28
            for line in lines:
                cv2.putText(frame, line, (15, y), font, scale, color, thick, cv2.LINE_AA)
                y += 24
        else:
            # Упрощенные оверлеи для Live Camera Mode
            card_w = int(w * 0.32)
            card_h = int(h * 0.16)
            overlay = frame.copy()
            cv2.rectangle(overlay, (8, 8), (card_w, card_h), (0, 0, 0), -1)
            cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)

            color = self.get_color(lane_state)
            font = cv2.FONT_HERSHEY_SIMPLEX
            scale = 0.45
            thick = 1

            lines = [
                f"Source: {lane.name}",
                f"Cars: {cars}"
            ]
            y = 23
            for line in lines:
                cv2.putText(frame, line, (15, y), font, scale, color, thick, cv2.LINE_AA)
                y += 18


    def render_ui(self, scan_results=None, camera_a=0, camera_b=1, hovered_btn_idx=-1):
        frames = []

        if self.state == "GREEN":
            main_state = "GREEN"
            side_state = "RED"
        elif self.state == "YELLOW":
            main_state = "YELLOW"
            side_state = "RED"
        else:
            main_state = "RED"
            side_state = "GREEN"

        for phase in self.phases:
            for lane in phase.lanes:
                frame_data = self.camera_data.get(lane.name)
                if frame_data is None:
                    frame = np.zeros((480, 640, 3), dtype=np.uint8)
                    cars, persons = 0, 0
                    cv2.putText(frame, f"{lane.name} not available", (100, 240),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 1, cv2.LINE_AA)
                else:
                    frame_raw, cars, persons = frame_data
                    frame = frame_raw.copy()

                if lane in self.get_current_phase().lanes:
                    lane_state = main_state
                else:
                    lane_state = side_state

                # Отрисовка красивого оверлея
                self.draw_overlay_card(frame, lane, lane_state, cars, persons)
                frames.append(frame)

        if not frames:
            return

        try:
            _, _, win_w, win_h = cv2.getWindowImageRect("Traffic System")
        except cv2.error:
            win_w, win_h = 1000, 800

        header_h = 45
        footer_h = 35
        usable_win_h = max(200, win_h - header_h - footer_h)

        if self.mode == "camera":
            # Сетка 1x2 (две камеры рядом с красивой вертикальной панелью светофоров посередине)
            cell_w = (win_w - 120) // 2
            cell_h = usable_win_h
            resized_a = cv2.resize(frames[0], (cell_w, cell_h))
            resized_b = cv2.resize(frames[1], (cell_w, cell_h))

            # Создаем вертикальный разделитель для светофоров
            separator = np.zeros((cell_h, 120, 3), dtype=np.uint8)
            cv2.rectangle(separator, (5, 5), (115, cell_h - 5), (20, 20, 20), -1)
            cv2.rectangle(separator, (5, 5), (115, cell_h - 5), (50, 50, 50), 1)

            center_y = cell_h // 2

            # Вычисляем текущее состояние светофора для направления A и B
            if "A" in self.get_current_phase().name:
                state_a = main_state
                state_b = side_state
            else:
                state_a = side_state
                state_b = main_state

            # Цвета ламп (светящийся vs тусклый)
            dim_red, bright_red = (0, 0, 40), (0, 0, 255)
            dim_yellow, bright_yellow = (0, 40, 40), (0, 255, 255)
            dim_green, bright_green = (0, 40, 0), (0, 255, 0)

            color_ar = bright_red if state_a == "RED" else dim_red
            color_ay = bright_yellow if state_a == "YELLOW" else dim_yellow
            color_ag = bright_green if state_a == "GREEN" else dim_green

            color_br = bright_red if state_b == "RED" else dim_red
            color_by = bright_yellow if state_b == "YELLOW" else dim_yellow
            color_bg = bright_green if state_b == "GREEN" else dim_green

            # Рисуем круги ламп светофора A (левый столбец, x=35)
            r = 15
            cv2.circle(separator, (35, center_y - 45), r, color_ar, -1)
            cv2.circle(separator, (35, center_y),     r, color_ay, -1)
            cv2.circle(separator, (35, center_y + 45), r, color_ag, -1)

            # Рисуем круги ламп светофора B (правый столбец, x=85)
            cv2.circle(separator, (85, center_y - 45), r, color_br, -1)
            cv2.circle(separator, (85, center_y),     r, color_by, -1)
            cv2.circle(separator, (85, center_y + 45), r, color_bg, -1)

            # Обводка ламп
            for cx in (35, 85):
                for cy in (center_y - 45, center_y, center_y + 45):
                    cv2.circle(separator, (cx, cy), r, (100, 100, 100), 1)

            # Метки направлений
            cv2.putText(separator, "Cam A", (20, center_y - 75), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1, cv2.LINE_AA)
            cv2.putText(separator, "Cam B", (70, center_y - 75), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1, cv2.LINE_AA)

            grid = cv2.hconcat([resized_a, separator, resized_b])
        else:
            # Сетка 2x2 для Video Mode
            cell_w, cell_h = win_w // 2, usable_win_h // 2
            resized = [cv2.resize(f, (cell_w, cell_h)) for f in frames]
            while len(resized) < 4:
                resized.append(np.zeros((cell_h, cell_w, 3), dtype=np.uint8))
            grid = cv2.vconcat([
                cv2.hconcat(resized[:2]),
                cv2.hconcat(resized[2:])
            ])

        # 1. Отрисовка верхней панели (Header Bar)
        header_bar = np.zeros((header_h, grid.shape[1], 3), dtype=np.uint8)
        mode_str = "Video" if self.mode == "video" else "Camera"
        title_text = f"Smartsvetofor | Mode: {mode_str}"
        cv2.putText(header_bar, title_text, (20, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)

        timer_text = f"Phase Timer: {int(self.timer)}s | State: {self.state}"
        (tw, _), _ = cv2.getTextSize(timer_text, cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)
        cv2.putText(header_bar, timer_text, ((grid.shape[1] - tw) // 2, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1, cv2.LINE_AA)

        cv2.line(header_bar, (0, header_h - 1), (grid.shape[1], header_h - 1), (40, 40, 40), 1)

        # 2. Отрисовка нижней панели кнопок (Footer Bar с кнопками)
        footer_bar = np.zeros((footer_h, grid.shape[1], 3), dtype=np.uint8)
        cv2.line(footer_bar, (0, 0), (grid.shape[1], 0), (40, 40, 40), 1)

        # Параметры кнопок в футере
        btn_w = 160
        btn_spacing = 20
        total_w = 5 * btn_w + 4 * btn_spacing
        margin_l = (grid.shape[1] - total_w) // 2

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
            y1 = 4
            y2 = footer_h - 4

            is_hovered = (hovered_btn_idx == i)
            bg_color = (65, 65, 65) if is_hovered else (30, 30, 30)
            border_color = (0, 255, 255) if is_hovered else (80, 80, 80)

            # Рисуем подложку кнопки
            cv2.rectangle(footer_bar, (x1, y1), (x2, y2), bg_color, -1)
            cv2.rectangle(footer_bar, (x1, y1), (x2, y2), border_color, 1)

            # Название кнопки по центру
            (lw, lh), _ = cv2.getTextSize(labels[i], cv2.FONT_HERSHEY_SIMPLEX, 0.38, 1)
            tx = x1 + (btn_w - lw) // 2
            ty = y1 + (y2 - y1 + lh) // 2
            cv2.putText(footer_bar, labels[i], (tx, ty), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1, cv2.LINE_AA)

        # Склеиваем
        final_img = cv2.vconcat([header_bar, grid, footer_bar])

        # 3. Баннер о недоступности камер
        cameras_missing = False
        if self.mode == "camera":
            for lane in self.phases[0].lanes + self.phases[1].lanes:
                source = self.sources.get(lane.name)
                if source is not None and hasattr(source, 'available') and not source.available:
                    cameras_missing = True
                    break

        if cameras_missing:
            sh, sw = final_img.shape[:2]
            banner_h = 35
            banner_y = sh - footer_h - banner_h - 10
            overlay = final_img.copy()
            cv2.rectangle(overlay, (10, banner_y), (sw - 10, banner_y + banner_h), (0, 0, 120), -1)
            cv2.addWeighted(overlay, 0.75, final_img, 0.25, 0, final_img)

            warning_text = "Camera A or Camera B not available. Click 'C: DIAGNOSE' or check indices."
            (wtw, _), _ = cv2.getTextSize(warning_text, cv2.FONT_HERSHEY_SIMPLEX, 0.4, 1)
            cv2.putText(final_img, warning_text, ((sw - wtw) // 2, banner_y + 22), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1, cv2.LINE_AA)

        # 4. Диалог результатов сканирования (modal overlay)
        if scan_results is not None:
            sh, sw = final_img.shape[:2]
            overlay_w = int(sw * 0.7)
            overlay_h = int(sh * 0.42)
            ox = (sw - overlay_w) // 2
            oy = (sh - overlay_h) // 2

            dialog = final_img.copy()
            cv2.rectangle(dialog, (ox, oy), (ox + overlay_w, oy + overlay_h), (15, 15, 15), -1)
            cv2.rectangle(dialog, (ox, oy), (ox + overlay_w, oy + overlay_h), (80, 80, 80), 1)
            cv2.addWeighted(dialog, 0.9, final_img, 0.1, 0, final_img)

            y = oy + 25
            cv2.putText(final_img, "=== CAMERA SCAN DIAGNOSTICS ===", (ox + 20, y), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1, cv2.LINE_AA)

            y += 25
            for idx, status in scan_results.items():
                status_text = "AVAILABLE" if status else "NOT AVAILABLE"
                text_color = (0, 255, 0) if status else (0, 0, 255)

                active_suffix = ""
                if idx == camera_a:
                    active_suffix = " (Active: Camera A)"
                elif idx == camera_b:
                    active_suffix = " (Active: Camera B)"

                line = f"Index {idx}: {status_text}{active_suffix}"
                cv2.putText(final_img, line, (ox + 20, y), cv2.FONT_HERSHEY_SIMPLEX, 0.4, text_color, 1, cv2.LINE_AA)
                y += 20

            y += 15
            cv2.putText(final_img, "Click anywhere to close diagnostic scan...", (ox + 20, y), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (160, 160, 160), 1, cv2.LINE_AA)

        cv2.imshow("Traffic System", final_img)


    def tick(self, delta, scan_results=None, camera_a=0, camera_b=1, hovered_btn_idx=-1):
        self.timer += delta

        self.update_cameras()
        self.update_green_times()

        if self.state == "GREEN":
            if self.mode == "video":
                if self.timer >= self.current_green_time:
                    self.state = "YELLOW"
                    self.timer = 0
            else:  # camera
                if self.timer >= MIN_GREEN_TIME:
                    current_priority = self.get_current_phase().calculate_priority()
                    opposite_priority = self.get_opposite_phase().calculate_priority()
                    if opposite_priority > current_priority:
                        self.state = "YELLOW"
                        self.timer = 0

        elif self.state == "YELLOW":
            if self.timer >= YELLOW_TIME:
                self.state = "RED"
                self.timer = 0

        elif self.state == "RED":
            if self.timer >= RED_BUFFER_TIME:
                self.switch_phase()

        self.render_ui(scan_results, camera_a, camera_b, hovered_btn_idx)