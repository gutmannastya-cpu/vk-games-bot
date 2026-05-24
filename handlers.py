import logging

from vkbottle import GroupEventType
from vkbottle.bot import Message, MessageEvent
from vkbottle.exception_factory import VKAPIError

from database import GameDatabase, STATUSES

logger = logging.getLogger("vk-games-bot.handlers")
from formatters import (
    format_game,
    format_game_list,
    format_game_short,
    format_library_item,
    format_stats,
)
import keyboards as kb

db = GameDatabase()

HELP_TEXT = """📖 Справка GameBase VK

🎮 База игр — каталог, жанры, новинки
🗂 Мои игры — личная коллекция со статусами
🎲 Что поиграть? — случайная игра из каталога
💡 Рекомендации — подбор по вашим жанрам

Статусы коллекции:
🎮 Играю — прохожу сейчас
📋 В планах — хочу сыграть
✅ Прошёл — завершил
❌ Бросил — не довёл до конца

В коллекции можно:
• ставить оценку 1–10 (кнопка «Оценить»)
• писать заметки (кнопка «Заметка»)

Команды: начать, меню, помощь, отмена
Поиск игры: info 5 (по ID из списка)"""

STATUS_FILTER_BUTTONS = {
    "Все мои игры": None,
    "Играю": "playing",
    "В планах": "planned",
    "Прошёл": "completed",
    "Бросил": "dropped",
}

CANCEL_WORDS = {"отмена", "cancel", "стоп"}


async def build_welcome() -> str:
    total = await db.count_catalog()
    return f"""🎮 Добро пожаловать в GameBase VK!

В каталоге {total} игр. Я помогу:
• искать и открывать карточки игр
• вести коллекцию «Мои игры»
• получать рекомендации и случайную игру

Выберите кнопку ниже или напишите «меню»."""


def register_handlers(bot) -> None:
    async def reply(peer_id: int, text: str, keyboard: str | None = None) -> None:
        try:
            await bot.api.messages.send(
                peer_id=peer_id,
                message=text,
                keyboard=keyboard,
                random_id=0,
            )
        except VKAPIError as exc:
            logger.error("VK API error при отправке: %s", exc)
            await bot.api.messages.send(
                peer_id=peer_id,
                message=text + "\n\n⚠️ Кнопки временно недоступны. Напишите «меню».",
                random_id=0,
            )

    async def answer(message: Message, text: str, keyboard: str | None = None) -> None:
        try:
            await message.answer(text, keyboard=keyboard)
        except VKAPIError as exc:
            logger.error("VK API error: %s", exc)
            await message.answer(text + "\n\n⚠️ Напишите «меню» для продолжения.")

    async def send_game_card(
        user_id: int, peer_id: int, game_id: int, prefix: str = ""
    ) -> None:
        row = await db.get_game(game_id)
        if not row:
            await reply(peer_id, "Игра не найдена.", kb.MAIN_MENU)
            return
        lib = await db.get_library_entry(user_id, game_id)
        text = (prefix + "\n\n" if prefix else "") + format_game(row, lib)
        keyboard = (
            kb.library_actions_keyboard(game_id)
            if lib
            else kb.game_actions_keyboard(game_id)
        )
        await reply(peer_id, text, keyboard)

    async def add_to_library_action(
        user_id: int, peer_id: int, game_id: int, status: str = "planned"
    ) -> None:
        game = await db.get_game(game_id)
        if not game:
            await reply(peer_id, "Игра не найдена.")
            return
        ok = await db.add_to_library(user_id, game_id, status)
        if ok:
            await reply(
                peer_id,
                f"✅ «{game['title']}» в коллекции ({STATUSES[status]}).",
                kb.library_actions_keyboard(game_id),
            )
        else:
            await db.update_library_status(user_id, game_id, status)
            await reply(
                peer_id,
                f"«{game['title']}» обновлена → {STATUSES[status]}.",
                kb.library_actions_keyboard(game_id),
            )

    async def update_status_action(
        user_id: int, peer_id: int, game_id: int, status: str
    ) -> None:
        updated = await db.update_library_status(user_id, game_id, status)
        game = await db.get_game(game_id)
        title = game["title"] if game else f"ID {game_id}"
        if updated:
            await reply(
                peer_id,
                f"{STATUSES[status]}: «{title}»",
                kb.library_actions_keyboard(game_id),
            )
        else:
            added = await db.add_to_library(user_id, game_id, status)
            if added:
                await reply(
                    peer_id,
                    f"✅ «{title}» добавлена ({STATUSES[status]}).",
                    kb.library_actions_keyboard(game_id),
                )
            else:
                await reply(peer_id, "Не удалось обновить.")

    async def show_random(user_id: int, peer_id: int) -> None:
        lib = await db.get_user_library(user_id)
        exclude = [item["game_id"] for item in lib]
        game = await db.get_random_game(exclude)
        if not game:
            game = await db.get_random_game()
        if not game:
            await reply(peer_id, "Каталог пуст. Добавьте игры через «Добавить игру».")
            return
        await send_game_card(
            user_id, peer_id, game["id"], "🎲 Случайная игра — попробуйте эту:"
        )

    async def handle_callback(event: MessageEvent) -> None:
        payload = event.payload or {}
        cmd = payload.get("cmd")
        game_id = int(payload.get("id", 0))
        user_id = event.user_id
        peer_id = event.peer_id

        await event.send_empty_answer()

        if cmd == "info":
            await send_game_card(user_id, peer_id, game_id)
        elif cmd == "add":
            await add_to_library_action(user_id, peer_id, game_id)
        elif cmd == "play":
            await update_status_action(user_id, peer_id, game_id, "playing")
        elif cmd == "plan":
            await update_status_action(user_id, peer_id, game_id, "planned")
        elif cmd == "done":
            await update_status_action(user_id, peer_id, game_id, "completed")
        elif cmd == "drop":
            await update_status_action(user_id, peer_id, game_id, "dropped")
        elif cmd == "remove":
            game = await db.get_game(game_id)
            removed = await db.remove_from_library(user_id, game_id)
            title = game["title"] if game else f"ID {game_id}"
            msg = f"🗑 «{title}» удалена." if removed else "Игры не было в коллекции."
            await reply(peer_id, msg, kb.MY_GAMES_MENU)
        elif cmd == "rate_menu":
            await reply(peer_id, "Поставьте оценку:", kb.rating_keyboard(game_id))
        elif cmd == "rate":
            rating = int(payload.get("r") or 0)
            ok = await db.update_rating(user_id, game_id, rating)
            game = await db.get_game(game_id)
            title = game["title"] if game else "Игра"
            if ok:
                await reply(
                    peer_id,
                    f"⭐ «{title}» — {rating}/10",
                    kb.library_actions_keyboard(game_id),
                )
            else:
                await add_to_library_action(user_id, peer_id, game_id)
                await db.update_rating(user_id, game_id, rating)
                await reply(
                    peer_id,
                    f"⭐ «{title}» — {rating}/10",
                    kb.library_actions_keyboard(game_id),
                )
        elif cmd == "note":
            await db.set_state(user_id, "add_note", str(game_id))
            await reply(
                peer_id,
                "📝 Напишите заметку к игре (или «-» чтобы очистить):",
                kb.BACK_MENU,
            )
        elif cmd == "genre":
            genre = payload.get("name", "")
            games = await db.list_by_genre(genre)
            if not games:
                await reply(peer_id, f"В жанре «{genre}» игр нет.", kb.DATABASE_MENU)
                return
            await reply(
                peer_id,
                format_game_list(f"🎯 {genre}", games),
                kb.search_results_keyboard([g["id"] for g in games]),
            )
            await send_game_card(user_id, peer_id, games[0]["id"])
        elif cmd == "random":
            await show_random(user_id, peer_id)

    @bot.on.message(text=["/start", "начать", "старт", "меню", "главное меню", "Главное меню"])
    async def start_handler(message: Message):
        await db.set_state(message.from_id, None)
        await message.answer(await build_welcome(), keyboard=kb.MAIN_MENU)

    @bot.on.message(text=["помощь", "Помощь", "/help"])
    async def help_handler(message: Message):
        await message.answer(HELP_TEXT, keyboard=kb.MAIN_MENU)

    @bot.on.message(text=["отмена", "Отмена", "cancel"])
    async def cancel_handler(message: Message):
        await db.set_state(message.from_id, None)
        await message.answer("Действие отменено.", keyboard=kb.MAIN_MENU)

    @bot.on.message(text=["База игр", "база игр"])
    async def database_menu(message: Message):
        await db.set_state(message.from_id, None)
        total = await db.count_catalog()
        await message.answer(
            f"📚 База игр ({total} игр)\n\nЖанры, поиск или случайная игра:",
            keyboard=kb.DATABASE_MENU,
        )

    @bot.on.message(text=["Мои игры", "мои игры"])
    async def my_games_menu(message: Message):
        await db.set_state(message.from_id, None)
        stats = await db.library_stats(message.from_id)
        await message.answer(
            f"🗂 Мои игры\n\n{format_stats(stats)}\n\nФильтр:",
            keyboard=kb.MY_GAMES_MENU,
        )

    @bot.on.message(text=["Статистика", "статистика"])
    async def stats_handler(message: Message):
        stats = await db.library_stats(message.from_id)
        await message.answer(format_stats(stats), keyboard=kb.MY_GAMES_MENU)

    @bot.on.message(text=list(STATUS_FILTER_BUTTONS.keys()))
    async def filter_library(message: Message):
        status = STATUS_FILTER_BUTTONS[message.text]
        items = await db.get_user_library(message.from_id, status)
        if not items:
            await message.answer(
                "Список пуст. Добавьте игры из каталога.",
                keyboard=kb.MY_GAMES_MENU,
            )
            return
        lines = [format_library_item(row) for row in items[:12]]
        extra = f"\n\n…ещё {len(items) - 12} игр." if len(items) > 12 else ""
        title = "Все игры" if status is None else STATUSES[status]
        await message.answer(
            f"🗂 {title}:\n\n" + "\n\n".join(lines) + extra,
            keyboard=kb.MY_GAMES_MENU,
        )

    @bot.on.message(text=["Что поиграть?", "что поиграть?", "случайная игра"])
    async def random_handler(message: Message):
        await db.set_state(message.from_id, None)
        await show_random(message.from_id, message.peer_id)

    @bot.on.message(text=["Рекомендации", "рекомендации"])
    async def recommend_handler(message: Message):
        await db.set_state(message.from_id, None)
        games = await db.get_recommendations(message.from_id, 5)
        if not games:
            await message.answer(
                "Все игры уже в коллекции! 🎉\nИли каталог пуст.",
                keyboard=kb.MAIN_MENU,
            )
            return
        await message.answer(
            format_game_list("💡 Рекомендуем вам", games),
            keyboard=kb.search_results_keyboard([g["id"] for g in games]),
        )
        await send_game_card(
            message.from_id,
            message.peer_id,
            games[0]["id"],
            "Начните с этой:",
        )

    @bot.on.message(text=["Новинки", "новинки"])
    async def new_games_handler(message: Message):
        await db.set_state(message.from_id, None)
        games = await db.get_new_games(5)
        await message.answer(
            format_game_list("🆕 Свежие по году выхода", games),
            keyboard=kb.search_results_keyboard([g["id"] for g in games]),
        )
        if games:
            await send_game_card(message.from_id, message.peer_id, games[0]["id"])

    @bot.on.message(text=["Жанры", "жанры"])
    async def genres_handler(message: Message):
        genres = await db.get_genres()
        await db.set_state(message.from_id, "pick_genre")
        await message.answer(
            "🎯 Выберите жанр кнопкой или напишите название:",
            keyboard=kb.genre_keyboard(genres),
        )

    @bot.on.message(text=["Поиск игры", "поиск", "поиск игры"])
    async def search_prompt(message: Message):
        await db.set_state(message.from_id, "search")
        await message.answer(
            "🔍 Введите название, жанр или разработчика:\n(«отмена» — в меню)",
            keyboard=kb.BACK_MENU,
        )

    @bot.on.message(text=["Добавить игру", "добавить игру"])
    async def add_game_prompt(message: Message):
        await db.set_state(message.from_id, "add_title")
        await message.answer(
            "➕ Название новой игры:\n(«отмена» — в меню)",
            keyboard=kb.BACK_MENU,
        )

    @bot.on.raw_event(GroupEventType.MESSAGE_EVENT, MessageEvent)
    async def callback_handler(event: MessageEvent):
        await handle_callback(event)

    @bot.on.message(regexp=r"(?i)^info[:\s](\d+)$")
    async def game_info_cmd(message: Message, match):
        await send_game_card(message.from_id, message.peer_id, int(match.group(1)))

    @bot.on.message()
    async def default_handler(message: Message):
        text = (message.text or "").strip()
        if not text:
            return

        if text.lower() in CANCEL_WORDS:
            await db.set_state(message.from_id, None)
            await message.answer("Отменено.", keyboard=kb.MAIN_MENU)
            return

        mode, payload = await db.get_state(message.from_id)

        if mode == "search":
            games = await db.search_games(text)
            await db.set_state(message.from_id, None)
            if not games:
                await message.answer(
                    f"По «{text}» ничего нет.\nДобавьте через «Добавить игру».",
                    keyboard=kb.MAIN_MENU,
                )
                return
            await message.answer(
                format_game_list(f"🔍 Найдено {len(games)}", games),
                keyboard=kb.search_results_keyboard([g["id"] for g in games]),
            )
            await send_game_card(message.from_id, message.peer_id, games[0]["id"])
            return

        if mode == "pick_genre":
            games = await db.list_by_genre(text)
            await db.set_state(message.from_id, None)
            if not games:
                genres = await db.get_genres()
                await message.answer(
                    f"Жанр «{text}» не найден.\n\nДоступно: {', '.join(genres)}",
                    keyboard=kb.DATABASE_MENU,
                )
                return
            await message.answer(
                format_game_list(f"🎯 {text}", games),
                keyboard=kb.search_results_keyboard([g["id"] for g in games]),
            )
            await send_game_card(message.from_id, message.peer_id, games[0]["id"])
            return

        if mode == "add_note":
            game_id = int(payload or "0")
            note = "" if text == "-" else text
            entry = await db.get_library_entry(message.from_id, game_id)
            if not entry:
                await message.answer("Сначала добавьте игру в коллекцию.")
                await db.set_state(message.from_id, None)
                return
            await db.update_note(message.from_id, game_id, note)
            await db.set_state(message.from_id, None)
            game = await db.get_game(game_id)
            title = game["title"] if game else "Игра"
            msg = f"📝 Заметка к «{title}» сохранена." if note else f"📝 Заметка к «{title}» удалена."
            await message.answer(msg, keyboard=kb.library_actions_keyboard(game_id))
            return

        if mode == "add_title":
            await db.set_state(message.from_id, "add_genre", text)
            await message.answer("Жанр (RPG, Шутер, Экшен…):")
            return

        if mode == "add_genre":
            await db.set_state(message.from_id, "add_dev", f"{payload}|{text}")
            await message.answer("Разработчик (или «-»):")
            return

        if mode == "add_dev":
            parts = (payload or "").split("|", 1)
            title = parts[0]
            genre = parts[1] if len(parts) > 1 else "Другое"
            developer = "" if text == "-" else text
            await db.set_state(
                message.from_id, "add_year", f"{title}|{genre}|{developer}"
            )
            await message.answer("Год выхода (число) или «-»:")
            return

        if mode == "add_year":
            parts = (payload or "").split("|")
            title = parts[0] if parts else "Без названия"
            genre = parts[1] if len(parts) > 1 else "Другое"
            developer = parts[2] if len(parts) > 2 else ""
            year = None
            if text != "-":
                try:
                    year = int(text)
                except ValueError:
                    await message.answer("Год — число. Попробуйте снова:")
                    return
            await db.set_state(message.from_id, "add_desc", f"{title}|{genre}|{developer}|{year or ''}")
            await message.answer("Краткое описание (или «-»):")
            return

        if mode == "add_desc":
            parts = (payload or "").split("|")
            title = parts[0] if parts else "Без названия"
            genre = parts[1] if len(parts) > 1 else "Другое"
            developer = parts[2] if len(parts) > 2 else ""
            year = int(parts[3]) if len(parts) > 3 and parts[3].isdigit() else None
            description = "" if text == "-" else text
            game_id = await db.add_game_to_catalog(
                title, genre, developer, year, description
            )
            await db.set_state(message.from_id, None)
            await message.answer(
                "✅ Игра добавлена в каталог!",
                keyboard=kb.game_actions_keyboard(game_id),
            )
            await send_game_card(message.from_id, message.peer_id, game_id)
            return

        await message.answer(
            "Не понял. Напишите «меню» или выберите кнопку.",
            keyboard=kb.MAIN_MENU,
        )
