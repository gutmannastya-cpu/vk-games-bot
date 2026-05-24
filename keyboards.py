from vkbottle import Callback, Keyboard, Text, KeyboardButtonColor


def _kb() -> Keyboard:
    return Keyboard(one_time=False, inline=False)


def _inline() -> Keyboard:
    return Keyboard(inline=True)


def _cb(label: str, payload: dict) -> Callback:
    """VK: label — текст кнопки, payload — JSON-данные."""
    return Callback(label, payload=payload)


MAIN_MENU = (
    _kb()
    .add(Text("База игр"), color=KeyboardButtonColor.PRIMARY)
    .add(Text("Мои игры"), color=KeyboardButtonColor.POSITIVE)
    .row()
    .add(Text("Что поиграть?"), color=KeyboardButtonColor.PRIMARY)
    .add(Text("Рекомендации"), color=KeyboardButtonColor.SECONDARY)
    .row()
    .add(Text("Поиск игры"), color=KeyboardButtonColor.SECONDARY)
    .add(Text("Новинки"), color=KeyboardButtonColor.SECONDARY)
    .row()
    .add(Text("Добавить игру"), color=KeyboardButtonColor.SECONDARY)
    .add(Text("Помощь"), color=KeyboardButtonColor.SECONDARY)
    .get_json()
)

BACK_MENU = (
    _kb()
    .add(Text("Главное меню"), color=KeyboardButtonColor.SECONDARY)
    .get_json()
)

MY_GAMES_MENU = (
    _kb()
    .add(Text("Все мои игры"), color=KeyboardButtonColor.PRIMARY)
    .row()
    .add(Text("Играю"), color=KeyboardButtonColor.POSITIVE)
    .add(Text("В планах"), color=KeyboardButtonColor.SECONDARY)
    .row()
    .add(Text("Прошёл"), color=KeyboardButtonColor.SECONDARY)
    .add(Text("Бросил"), color=KeyboardButtonColor.NEGATIVE)
    .row()
    .add(Text("Статистика"), color=KeyboardButtonColor.SECONDARY)
    .add(Text("Главное меню"), color=KeyboardButtonColor.SECONDARY)
    .get_json()
)

DATABASE_MENU = (
    _kb()
    .add(Text("Жанры"), color=KeyboardButtonColor.PRIMARY)
    .add(Text("Поиск игры"), color=KeyboardButtonColor.SECONDARY)
    .row()
    .add(Text("Новинки"), color=KeyboardButtonColor.SECONDARY)
    .add(Text("Что поиграть?"), color=KeyboardButtonColor.PRIMARY)
    .row()
    .add(Text("Главное меню"), color=KeyboardButtonColor.SECONDARY)
    .get_json()
)


def genre_keyboard(genres: list[str]) -> str:
    kb = _inline()
    for i, genre in enumerate(genres[:10]):
        if i > 0 and i % 2 == 0:
            kb.row()
        kb.add(
            _cb(genre[:40], {"cmd": "genre", "name": genre}),
            color=KeyboardButtonColor.SECONDARY,
        )
    return kb.get_json()


def game_actions_keyboard(game_id: int) -> str:
    return (
        _inline()
        .add(
            _cb("В коллекцию", {"cmd": "add", "id": game_id}),
            color=KeyboardButtonColor.POSITIVE,
        )
        .add(
            _cb("Подробнее", {"cmd": "info", "id": game_id}),
            color=KeyboardButtonColor.PRIMARY,
        )
        .row()
        .add(
            _cb("Другая игра", {"cmd": "random"}),
            color=KeyboardButtonColor.SECONDARY,
        )
        .get_json()
    )


def library_actions_keyboard(game_id: int) -> str:
    return (
        _inline()
        .add(
            _cb("Играю", {"cmd": "play", "id": game_id}),
            color=KeyboardButtonColor.POSITIVE,
        )
        .add(
            _cb("Прошёл", {"cmd": "done", "id": game_id}),
            color=KeyboardButtonColor.PRIMARY,
        )
        .row()
        .add(
            _cb("В планах", {"cmd": "plan", "id": game_id}),
            color=KeyboardButtonColor.SECONDARY,
        )
        .add(
            _cb("Бросил", {"cmd": "drop", "id": game_id}),
            color=KeyboardButtonColor.NEGATIVE,
        )
        .row()
        .add(
            _cb("Оценить", {"cmd": "rate_menu", "id": game_id}),
            color=KeyboardButtonColor.PRIMARY,
        )
        .add(
            _cb("Заметка", {"cmd": "note", "id": game_id}),
            color=KeyboardButtonColor.SECONDARY,
        )
        .row()
        .add(
            _cb("Карточка", {"cmd": "info", "id": game_id}),
            color=KeyboardButtonColor.SECONDARY,
        )
        .add(
            _cb("Удалить", {"cmd": "remove", "id": game_id}),
            color=KeyboardButtonColor.NEGATIVE,
        )
        .get_json()
    )


def rating_keyboard(game_id: int) -> str:
    kb = _inline()
    for i, score in enumerate([5, 7, 8, 9, 10]):
        if i > 0 and i % 3 == 0:
            kb.row()
        kb.add(
            _cb(f"★ {score}", {"cmd": "rate", "id": game_id, "r": score}),
            color=KeyboardButtonColor.PRIMARY,
        )
    kb.row().add(
        _cb("Назад", {"cmd": "info", "id": game_id}),
        color=KeyboardButtonColor.SECONDARY,
    )
    return kb.get_json()


def search_results_keyboard(game_ids: list[int]) -> str:
    kb = _inline()
    for i, gid in enumerate(game_ids[:5]):
        if i > 0 and i % 2 == 0:
            kb.row()
        kb.add(
            _cb(f"Игра #{gid}", {"cmd": "info", "id": gid}),
            color=KeyboardButtonColor.PRIMARY,
        )
    return kb.get_json()
