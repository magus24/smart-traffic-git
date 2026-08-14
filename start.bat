@echo off
title Smartsvetofor Launcher
echo ===================================================
echo   Smartsvetofor - Запуск приложения (Demo Video)
echo ===================================================
echo.
python main.py --mode video
if %ERRORLEVEL% neq 0 (
    echo.
    echo [ОШИБКА] Не удалось запустить приложение. 
    echo Убедитесь, что зависимости установлены, запустив install.bat перед этим.
    pause
)
