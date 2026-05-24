import aiosqlite

from database import STATUSES, STATUS_EMOJI


def stars(rating: int | None) -> str:
    if not rating:
        return ""
    filled = "★" * rating
    empty = "☆" * (10 - rating)
    return f"\nОценка: {filled}{empty} ({rating}/10)"


def format_game(row: aiosqlite.Row, library_row: aiosqlite.Row | None = None) -> str:
    year = f" ({row['year']})" if row["year"] else ""
    dev = f"\n👨‍💻 {row['developer']}" if row["developer"] else ""
    desc = f"\n\n📖 {row['description']}" if row["description"] else ""
    extra = ""
    if library_row:
        status = STATUSES.get(library_row["status"], library_row["status"])
        emoji = STATUS_EMOJI.get(library_row["status"], "🕹")
        extra = f"\n\n{emoji} В коллекции: {status}"
        extra += stars(library_row["rating"])
        if library_row["note"]:
            extra += f"\n📝 {library_row['note']}"
    return f"🎮 {row['title']}{year}\n🎯 {row['genre']}{dev}{desc}{extra}"


def format_game_short(row: aiosqlite.Row, index: int | None = None) -> str:
    prefix = f"{index}. " if index is not None else "• "
    year = f" ({row['year']})" if row["year"] else ""
    return f"{prefix}{row['title']}{year} — {row['genre']}"


def format_library_item(row: aiosqlite.Row) -> str:
    status_label = STATUSES.get(row["status"], row["status"])
    emoji = STATUS_EMOJI.get(row["status"], "🕹")
    year = f" ({row['year']})" if row["year"] else ""
    rating_line = stars(row["rating"]) if row["rating"] else ""
    note_line = f"\n📝 {row['note']}" if row["note"] else ""
    return (
        f"{emoji} {row['title']}{year}\n"
        f"Статус: {status_label} | {row['genre']}"
        f"{rating_line}{note_line}"
    )


def format_stats(stats: dict) -> str:
    total = stats.get("total", 0)
    if total == 0:
        return (
            "📊 Коллекция пуста.\n\n"
            "Найдите игру через «Поиск» или нажмите «Что поиграть?» "
            "и добавьте в коллекцию."
        )
    lines = [f"📊 Всего игр: {total}"]
    for key, label in STATUSES.items():
        count = stats.get(key, 0)
        if count:
            emoji = STATUS_EMOJI.get(key, "•")
            lines.append(f"{emoji} {label}: {count}")
    if stats.get("avg_rating"):
        lines.append(f"\n⭐ Средняя оценка: {stats['avg_rating']}/10 ({stats['rated_count']} игр)")
    return "\n".join(lines)


def format_game_list(title: str, games: list[aiosqlite.Row]) -> str:
    if not games:
        return f"{title}\n\nНичего не найдено."
    lines = [format_game_short(g, i + 1) for i, g in enumerate(games)]
    return f"{title}\n\n" + "\n".join(lines)
