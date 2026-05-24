# Как залить бот на GitHub

Код лежит у вас в папке **`Documents\vk-games-bot`** (постоянное место, не временная папка Cursor).

## Шаг 1 — создать репозиторий на GitHub

1. Откройте https://github.com/new  
2. Имя репозитория: `vk-games-bot`  
3. **Private** (рекомендуется — там будут инструкции с токеном)  
4. Без README / .gitignore (они уже в проекте)  
5. Нажмите **Create repository**

## Шаг 2 — отправить код (PowerShell)

Замените `ВАШ_ЛОГИН` на свой логин GitHub:

```powershell
cd "$env:USERPROFILE\Documents\vk-games-bot"

git init
git add .
git commit -m "GameBase VK bot: каталог игр и коллекция"

git branch -M main
git remote add origin https://github.com/ВАШ_ЛОГИН/vk-games-bot.git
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
