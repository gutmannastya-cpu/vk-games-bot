# Деплой на Railway (бот 24/7)

Репозиторий: https://github.com/gutmannastya-cpu/vk-games-bot

## 1. Код на GitHub

Код уже должен быть в репозитории. Если пусто — выполните в PowerShell:

```powershell
cd $env:USERPROFILE\Documents\vk-games-bot
git remote add origin https://github.com/gutmannastya-cpu/vk-games-bot.git
git branch -M main
git push -u origin main
```

## 2. Railway

1. Откройте https://railway.app и войдите через GitHub.
2. **New Project** → **Deploy from GitHub repo**.
3. Выберите **gutmannastya-cpu/vk-games-bot**.
4. Откройте сервис → вкладка **Variables** → добавьте:

| Переменная | Значение |
|------------|----------|
| `VK_GROUP_TOKEN` | Токен сообщества VK |
| `VK_GROUP_ID` | `239040967` |

5. **Deploy** — дождитесь статуса **Success**.
6. В логах должно быть: `Бот запущен ... Ожидание сообщений`.

## 3. VK — настройки сообщества

- Сообщения сообщества: **включены**
- Long Poll API: **включён**, API 5.199+
- События: **Входящие сообщения** + **Действия с сообщением**

## 4. Проверка

Напишите боту в VK: **меню**

## Важно

- На Railway база SQLite хранится на диске сервиса; при полном пересоздании сервиса данные могут сброситься.
- Токен храните только в Variables Railway, не в коде на GitHub.
- Локальная папка проекта: `%USERPROFILE%\Documents\vk-games-bot`
