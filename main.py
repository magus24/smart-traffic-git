import argparse
from config import *
from app import SmartSvetoforApp

def main():
    parser = argparse.ArgumentParser(description="Smartsvetofor - Unified Dynamic Traffic Control App")
    parser.add_argument(
        "--mode",
        choices=["video", "camera"],
        default=DEFAULT_MODE,
        help="Режим по умолчанию: 'video' (демонстрационные файлы) или 'camera' (живые веб-камеры)"
    )
    parser.add_argument(
        "--camera-a",
        type=int,
        default=DEFAULT_CAMERA_A,
        help="Индекс первой веб-камеры"
    )
    parser.add_argument(
        "--camera-b",
        type=int,
        default=DEFAULT_CAMERA_B,
        help="Индекс второй веб-камеры"
    )

    args = parser.parse_args()

    # Инициализируем и запускаем единое оконное приложение
    app = SmartSvetoforApp(initial_mode=args.mode, camera_a=args.camera_a, camera_b=args.camera_b)
    app.run()

if __name__ == "__main__":
    main()
