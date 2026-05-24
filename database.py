import aiosqlite
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "games.db"

STATUSES = {
    "playing": "Играю",
    "completed": "Прошёл",
    "planned": "В планах",
    "dropped": "Бросил",
}

STATUS_EMOJI = {
    "playing": "🎮",
    "completed": "✅",
    "planned": "📋",
    "dropped": "❌",
}

SEED_GAMES = [
    ("The Witcher 3", "RPG", "CD Projekt Red", 2015, "Открытый мир, сюжет, ведьмак Геральт."),
    ("Cyberpunk 2077", "RPG", "CD Projekt Red", 2020, "Киберпанк в Найт-Сити."),
    ("Elden Ring", "RPG", "FromSoftware", 2022, "Souls-like открытый мир."),
    ("Red Dead Redemption 2", "Приключения", "Rockstar", 2018, "Дикий Запад, сюжетная сага."),
    ("Grand Theft Auto V", "Экшен", "Rockstar", 2013, "Криминальный Лос-Сантос."),
    ("Minecraft", "Песочница", "Mojang", 2011, "Строительство и выживание."),
    ("Counter-Strike 2", "Шутер", "Valve", 2023, "Соревновательный тактический шутер."),
    ("Dota 2", "MOBA", "Valve", 2013, "Командные сражения 5 на 5."),
    ("Hollow Knight", "Метроидвания", "Team Cherry", 2017, "Тёмное королевство насекомых."),
    ("Stardew Valley", "Симулятор", "ConcernedApe", 2016, "Ферма и жизнь в деревне."),
    ("Portal 2", "Головоломка", "Valve", 2011, "Порталы и юмор."),
    ("God of War", "Экшен", "Santa Monica Studio", 2018, "Кратос и Атрей в Скандинавии."),
    ("Horizon Zero Dawn", "RPG", "Guerrilla", 2017, "Охота на робо-динозавров."),
    ("Baldur's Gate 3", "RPG", "Larian Studios", 2023, "D&D, партия, выборы."),
    ("Hades", "Roguelike", "Supergiant", 2020, "Побег из Аида."),
    ("Among Us", "Пати", "InnerSloth", 2018, "Предатели на космическом корабле."),
    ("Fortnite", "Шутер", "Epic Games", 2017, "Королевская битва и стройка."),
    ("Terraria", "Песочница", "Re-Logic", 2011, "2D выживание и боссы."),
    ("Dark Souls III", "RPG", "FromSoftware", 2016, "Сложные бои и лор."),
    ("It Takes Two", "Кооп", "Hazelight", 2021, "Семейная кооперативная история."),
    ("Sekiro: Shadows Die Twice", "Экшен", "FromSoftware", 2019, "Сложные бои самурая."),
    ("The Last of Us Part II", "Приключения", "Naughty Dog", 2020, "Постапокалипсис, эмоциональный сюжет."),
    ("Spider-Man 2", "Экшен", "Insomniac", 2023, "Супергерой Нью-Йорк."),
    ("Resident Evil 4", "Хоррор", "Capcom", 2023, "Ремейк культового хоррора."),
    ("Alan Wake 2", "Хоррор", "Remedy", 2023, "Психологический хоррор."),
    ("Zelda: Tears of the Kingdom", "Приключения", "Nintendo", 2023, "Открытый мир Хайрул."),
    ("Persona 5 Royal", "RPG", "Atlus", 2020, "JRPG, школа и Метаферс."),
    ("Disco Elysium", "RPG", "ZA/UM", 2019, "Детектив, диалоги и навыки."),
    ("Civilization VI", "Стратегия", "Firaxis", 2016, "Пошаговая стратегия цивилизаций."),
    ("Rocket League", "Спорт", "Psyonix", 2015, "Футбол на машинах."),
]


class GameDatabase:
    def __init__(self, path: Path = DB_PATH) -> None:
        self.path = path

    async def init(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            await db.execute("PRAGMA foreign_keys = ON")
            await db.executescript(
                """
                CREATE TABLE IF NOT EXISTS games (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL UNIQUE,
                    genre TEXT NOT NULL,
                    developer TEXT,
                    year INTEGER,
                    description TEXT
                );

                CREATE TABLE IF NOT EXISTS user_games (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    vk_user_id INTEGER NOT NULL,
                    game_id INTEGER NOT NULL,
                    status TEXT NOT NULL DEFAULT 'planned',
                    rating INTEGER,
                    note TEXT,
                    added_at TEXT NOT NULL DEFAULT (datetime('now')),
                    UNIQUE (vk_user_id, game_id),
                    FOREIGN KEY (game_id) REFERENCES games(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS user_state (
                    vk_user_id INTEGER PRIMARY KEY,
                    mode TEXT,
                    payload TEXT
                );
                """
            )
            await db.executemany(
                """
                INSERT OR IGNORE INTO games (title, genre, developer, year, description)
                VALUES (?, ?, ?, ?, ?)
                """,
                SEED_GAMES,
            )
            await db.commit()

    async def count_catalog(self) -> int:
        async with aiosqlite.connect(self.path) as db:
            cursor = await db.execute("SELECT COUNT(*) FROM games")
            row = await cursor.fetchone()
            return row[0] if row else 0

    async def search_games(self, query: str, limit: int = 8) -> list[aiosqlite.Row]:
        pattern = f"%{query.strip()}%"
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                """
                SELECT * FROM games
                WHERE title LIKE ? OR genre LIKE ? OR developer LIKE ?
                   OR description LIKE ?
                ORDER BY
                    CASE WHEN title LIKE ? THEN 0 ELSE 1 END,
                    year DESC,
                    title
                LIMIT ?
                """,
                (pattern, pattern, pattern, pattern, pattern, limit),
            )
            return await cursor.fetchall()

    async def get_random_game(self, exclude_ids: list[int] | None = None) -> aiosqlite.Row | None:
        exclude_ids = exclude_ids or []
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            if exclude_ids:
                placeholders = ",".join("?" * len(exclude_ids))
                cursor = await db.execute(
                    f"""
                    SELECT * FROM games
                    WHERE id NOT IN ({placeholders})
                    ORDER BY RANDOM() LIMIT 1
                    """,
                    exclude_ids,
                )
            else:
                cursor = await db.execute("SELECT * FROM games ORDER BY RANDOM() LIMIT 1")
            return await cursor.fetchone()

    async def get_new_games(self, limit: int = 5) -> list[aiosqlite.Row]:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                """
                SELECT * FROM games
                WHERE year IS NOT NULL
                ORDER BY year DESC, title
                LIMIT ?
                """,
                (limit,),
            )
            return await cursor.fetchall()

    async def get_recommendations(self, vk_user_id: int, limit: int = 5) -> list[aiosqlite.Row]:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                """
                SELECT g.* FROM games g
                WHERE g.genre IN (
                    SELECT DISTINCT g2.genre
                    FROM user_games ug
                    JOIN games g2 ON g2.id = ug.game_id
                    WHERE ug.vk_user_id = ?
                )
                AND g.id NOT IN (
                    SELECT game_id FROM user_games WHERE vk_user_id = ?
                )
                ORDER BY RANDOM()
                LIMIT ?
                """,
                (vk_user_id, vk_user_id, limit),
            )
            rows = await cursor.fetchall()
            if rows:
                return rows
            cursor = await db.execute(
                """
                SELECT g.* FROM games g
                WHERE g.id NOT IN (
                    SELECT game_id FROM user_games WHERE vk_user_id = ?
                )
                ORDER BY RANDOM()
                LIMIT ?
                """,
                (vk_user_id, limit),
            )
            return await cursor.fetchall()

    async def list_by_genre(self, genre: str, limit: int = 15) -> list[aiosqlite.Row]:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                """
                SELECT * FROM games
                WHERE genre LIKE ?
                ORDER BY year DESC, title
                LIMIT ?
                """,
                (f"%{genre.strip()}%", limit),
            )
            return await cursor.fetchall()

    async def get_genres(self) -> list[str]:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT DISTINCT genre FROM games ORDER BY genre"
            )
            rows = await cursor.fetchall()
            return [row["genre"] for row in rows]

    async def get_game(self, game_id: int) -> aiosqlite.Row | None:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("SELECT * FROM games WHERE id = ?", (game_id,))
            return await cursor.fetchone()

    async def find_game_by_title(self, title: str) -> aiosqlite.Row | None:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM games WHERE LOWER(title) = LOWER(?)", (title.strip(),)
            )
            return await cursor.fetchone()

    async def get_library_entry(
        self, vk_user_id: int, game_id: int
    ) -> aiosqlite.Row | None:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                """
                SELECT ug.*, g.title, g.genre, g.year, g.developer, g.description
                FROM user_games ug
                JOIN games g ON g.id = ug.game_id
                WHERE ug.vk_user_id = ? AND ug.game_id = ?
                """,
                (vk_user_id, game_id),
            )
            return await cursor.fetchone()

    async def add_game_to_catalog(
        self,
        title: str,
        genre: str,
        developer: str = "",
        year: int | None = None,
        description: str = "",
    ) -> int:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                """
                INSERT INTO games (title, genre, developer, year, description)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(title) DO UPDATE SET
                    genre = excluded.genre,
                    developer = excluded.developer,
                    year = excluded.year,
                    description = excluded.description
                """,
                (title.strip(), genre.strip(), developer.strip(), year, description.strip()),
            )
            await db.commit()
            if cursor.lastrowid:
                return cursor.lastrowid
            row = await self.find_game_by_title(title)
            return row["id"] if row else 0

    async def add_to_library(
        self, vk_user_id: int, game_id: int, status: str = "planned"
    ) -> bool:
        async with aiosqlite.connect(self.path) as db:
            try:
                await db.execute(
                    """
                    INSERT INTO user_games (vk_user_id, game_id, status)
                    VALUES (?, ?, ?)
                    """,
                    (vk_user_id, game_id, status),
                )
                await db.commit()
                return True
            except aiosqlite.IntegrityError:
                return False

    async def update_library_status(
        self, vk_user_id: int, game_id: int, status: str
    ) -> bool:
        async with aiosqlite.connect(self.path) as db:
            cursor = await db.execute(
                """
                UPDATE user_games SET status = ?
                WHERE vk_user_id = ? AND game_id = ?
                """,
                (status, vk_user_id, game_id),
            )
            await db.commit()
            return cursor.rowcount > 0

    async def update_rating(
        self, vk_user_id: int, game_id: int, rating: int
    ) -> bool:
        rating = max(1, min(10, rating))
        async with aiosqlite.connect(self.path) as db:
            cursor = await db.execute(
                """
                UPDATE user_games SET rating = ?
                WHERE vk_user_id = ? AND game_id = ?
                """,
                (rating, vk_user_id, game_id),
            )
            await db.commit()
            return cursor.rowcount > 0

    async def update_note(self, vk_user_id: int, game_id: int, note: str) -> bool:
        async with aiosqlite.connect(self.path) as db:
            cursor = await db.execute(
                """
                UPDATE user_games SET note = ?
                WHERE vk_user_id = ? AND game_id = ?
                """,
                (note.strip(), vk_user_id, game_id),
            )
            await db.commit()
            return cursor.rowcount > 0

    async def remove_from_library(self, vk_user_id: int, game_id: int) -> bool:
        async with aiosqlite.connect(self.path) as db:
            cursor = await db.execute(
                "DELETE FROM user_games WHERE vk_user_id = ? AND game_id = ?",
                (vk_user_id, game_id),
            )
            await db.commit()
            return cursor.rowcount > 0

    async def get_user_library(
        self, vk_user_id: int, status: str | None = None
    ) -> list[aiosqlite.Row]:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            if status:
                cursor = await db.execute(
                    """
                    SELECT ug.*, g.title, g.genre, g.year, g.developer
                    FROM user_games ug
                    JOIN games g ON g.id = ug.game_id
                    WHERE ug.vk_user_id = ? AND ug.status = ?
                    ORDER BY ug.added_at DESC
                    """,
                    (vk_user_id, status),
                )
            else:
                cursor = await db.execute(
                    """
                    SELECT ug.*, g.title, g.genre, g.year, g.developer
                    FROM user_games ug
                    JOIN games g ON g.id = ug.game_id
                    WHERE ug.vk_user_id = ?
                    ORDER BY ug.added_at DESC
                    """,
                    (vk_user_id,),
                )
            return await cursor.fetchall()

    async def library_stats(self, vk_user_id: int) -> dict:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                """
                SELECT status, COUNT(*) AS cnt
                FROM user_games
                WHERE vk_user_id = ?
                GROUP BY status
                """,
                (vk_user_id,),
            )
            rows = await cursor.fetchall()
            stats = {key: 0 for key in STATUSES}
            for row in rows:
                stats[row["status"]] = row["cnt"]
            stats["total"] = sum(stats.values())

            cursor = await db.execute(
                """
                SELECT AVG(rating) AS avg_rating, COUNT(rating) AS rated_count
                FROM user_games
                WHERE vk_user_id = ? AND rating IS NOT NULL
                """,
                (vk_user_id,),
            )
            rating_row = await cursor.fetchone()
            stats["avg_rating"] = round(rating_row["avg_rating"], 1) if rating_row and rating_row["avg_rating"] else None
            stats["rated_count"] = rating_row["rated_count"] if rating_row else 0
            return stats

    async def set_state(
        self, vk_user_id: int, mode: str | None, payload: str | None = None
    ) -> None:
        async with aiosqlite.connect(self.path) as db:
            if mode is None:
                await db.execute(
                    "DELETE FROM user_state WHERE vk_user_id = ?", (vk_user_id,)
                )
            else:
                await db.execute(
                    """
                    INSERT INTO user_state (vk_user_id, mode, payload)
                    VALUES (?, ?, ?)
                    ON CONFLICT(vk_user_id) DO UPDATE SET
                        mode = excluded.mode,
                        payload = excluded.payload
                    """,
                    (vk_user_id, mode, payload or ""),
                )
            await db.commit()

    async def get_state(self, vk_user_id: int) -> tuple[str | None, str | None]:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT mode, payload FROM user_state WHERE vk_user_id = ?",
                (vk_user_id,),
            )
            row = await cursor.fetchone()
            if not row:
                return None, None
            return row["mode"], row["payload"]
