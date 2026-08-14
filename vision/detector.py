import cv2

# Камеры
# Используем относительные пути к видео в папке проекта
caps = {
    "lane_1": cv2.VideoCapture("videos/vid1.mp4"),
    "lane_2": cv2.VideoCapture("videos/vid2.mp4"),
    "lane_3": cv2.VideoCapture("videos/vid3.mp4"),
    "lane_4": cv2.VideoCapture("videos/vid4.mp4"),
}

for cap in caps.values():
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

# Файл теперь служит только для хранения объектов захвата (caps).
# Инференс и отрисовка управляются через экземпляр детектора, переданный в контроллер.