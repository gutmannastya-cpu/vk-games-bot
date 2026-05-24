@echo off
chcp 65001 >nul
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Создаю виртуальное окружение...
    python -m venv .venv
    .venv\Scripts\pip install -r requirements.txt
)

if not exist ".env" (
    echo Скопируйте .env.example в .env и укажите токен VK!
    pause
    exit /b 1
)

echo Запуск бота GameBase VK...
.venv\Scripts\python bot.py
pause
