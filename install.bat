@echo off
title Smartsvetofor Installer
echo ===================================================
echo   Smartsvetofor - Установка зависимостей и запуск
echo ===================================================
echo.

echo Шаг 1: Установка необходимых библиотек из requirements.txt...
pip install -r requirements.txt
if %ERRORLEVEL% neq 0 (
    echo.
    echo [ОШИБКА] Не удалось установить зависимости. 
    echo Убедитесь, что Python и pip установлены и добавлены в переменную среды PATH.
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo Шаг 2: Успешно установлено. Запуск приложения в режиме Demo Video...
echo.
python main.py --mode video
if %ERRORLEVEL% neq 0 (
    echo.
    echo [ОШИБКА] Произошел сбой при запуске приложения.
    pause
)
