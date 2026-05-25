# GitHub — gutmannastya-cpu/vk-games-bot
ДЛЯ ЗАПОМИНАНИЯ ФАЙЛ
Репозиторий: https://github.com/gutmannastya-cpu/vk-games-bot

Код в папке: **`C:\Users\Настя\Documents\vk-games-bot`**

## Отправить / обновить код (PowerShell)

```powershell
cd $env:USERPROFILE\Documents\vk-games-bot

git remote remove origin 2>$null
git remote add origin https://github.com/gutmannastya-cpu/vk-games-bot.git
git add .
git commit -m "Update bot" 2>$null
git branch -M main
git push -u origin main
```

При запросе логина используйте **Personal Access Token** (не пароль):  
GitHub → Settings → Developer settings → Personal access tokens.

> Файл `.env` с токеном **не попадёт** в GitHub (он в `.gitignore`).

## Шаг 3 — бот 24/7 в облаке (Railway)

1. Зайдите на https://railway.app  
2. **New Project** → **Deploy from GitHub repo** → выберите `vk-games-bot`  
3. **Variables** → добавьте:
   - `VK_GROUP_TOKEN` = ваш токен
   - `VK_GROUP_ID` = `239040967`
4. Deploy — бот будет работать постоянно, пока включён проект на Railway.

Бесплатный лимит Railway ограничен; для серьёзной нагрузки нужен платный план или VPS.

## Локальный запуск (пока включён компьютер)

Дважды щёлкните **`start_bot.bat`** в папке проекта.

Или в PowerShell:

```powershell
cd "$env:USERPROFILE\Documents\vk-games-bot"
.\start_bot.bat
```
