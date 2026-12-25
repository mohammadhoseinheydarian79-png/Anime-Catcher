import json
import random
import sqlite3
from pathlib import Path

# Admin account
ADMIN_USER_ID = "u0GHpwu0860fb120a28444769e5a241d"

CATALOG = [
    {"id": 1, "name": "L", "anime": "Death Note", "rarity": "Epic", "weight": 12},
    {"id": 2, "name": "Light Yagami", "anime": "Death Note", "rarity": "Rare", "weight": 20},
    {"id": 3, "name": "Ryuk", "anime": "Death Note", "rarity": "Legendary", "weight": 4},
    {"id": 4, "name": "Naruto Uzumaki", "anime": "Naruto", "rarity": "Common", "weight": 30},
    {"id": 5, "name": "Kakashi Hatake", "anime": "Naruto", "rarity": "Epic", "weight": 12},
    {"id": 6, "name": "Monkey D. Luffy", "anime": "One Piece", "rarity": "Rare", "weight": 20},
    {"id": 7, "name": "Roronoa Zoro", "anime": "One Piece", "rarity": "Epic", "weight": 12},
    {"id": 8, "name": "Ichigo Kurosaki", "anime": "Bleach", "rarity": "Rare", "weight": 20},
]

RARITY_COINS = {
    "Common": 5,
    "Rare": 10,
    "Epic": 20,
    "Legendary": 50,
    "Mythic": 100
}


class Game:
    def __init__(self, db_path="game.db"):
        self.db_path = db_path
        self._init_db()

    def is_admin(self, user_id):
        return str(user_id) == ADMIN_USER_ID

    def connect(self):
        con = sqlite3.connect(self.db_path)
        con.row_factory = sqlite3.Row
        return con

    def _init_db(self):
        with self.connect() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                coins INTEGER NOT NULL DEFAULT 0
            )""")

            con.execute("""CREATE TABLE IF NOT EXISTS collection (
                user_id TEXT NOT NULL,
                character_id INTEGER NOT NULL,
                count INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (user_id, character_id)
            )""")

    def _ensure_user(self, con, user_id, name):
        user_id = str(user_id)
        con.execute(
            "INSERT OR IGNORE INTO users(user_id, name, coins) VALUES (?, ?, 0)",
            (user_id, name)
        )
        con.execute(
            "UPDATE users SET name=? WHERE user_id=?",
            (name, user_id)
        )

    def catch(self, user_id, name):
        user_id = str(user_id)

        character = random.choices(
            CATALOG,
            weights=[c["weight"] for c in CATALOG],
            k=1
        )[0]

        reward = RARITY_COINS[character["rarity"]]

        with self.connect() as con:
            self._ensure_user(con, user_id, name)

            con.execute("""
                INSERT INTO collection(user_id, character_id, count)
                VALUES (?, ?, 1)
                ON CONFLICT(user_id, character_id)
                DO UPDATE SET count=count+1
            """, (user_id, character["id"]))

            if not self.is_admin(user_id):
                con.execute(
                    "UPDATE users SET coins=coins+? WHERE user_id=?",
                    (reward, user_id)
                )

        return character, reward

    def profile(self, user_id, name):
        user_id = str(user_id)

        with self.connect() as con:
            self._ensure_user(con, user_id, name)

            user = con.execute(
                "SELECT * FROM users WHERE user_id=?",
                (user_id,)
            ).fetchone()

            rows = con.execute("""
                SELECT c.count, ch.id, ch.name, ch.rarity
                FROM collection c
                JOIN (
                    SELECT 1 id, 'L' name, 'Epic' rarity UNION ALL
                    SELECT 2, 'Light Yagami', 'Rare' UNION ALL
                    SELECT 3, 'Ryuk', 'Legendary' UNION ALL
                    SELECT 4, 'Naruto Uzumaki', 'Common' UNION ALL
                    SELECT 5, 'Kakashi Hatake', 'Epic' UNION ALL
                    SELECT 6, 'Monkey D. Luffy', 'Rare' UNION ALL
                    SELECT 7, 'Roronoa Zoro', 'Epic' UNION ALL
                    SELECT 8, 'Ichigo Kurosaki', 'Rare'
                ) ch ON ch.id=c.character_id
                WHERE c.user_id=?
                ORDER BY c.count DESC
            """, (user_id,)).fetchall()

            coins = "∞" if self.is_admin(user_id) else user["coins"]

            return {
                "name": user["name"],
                "coins": coins,
                "total": sum(r["count"] for r in rows),
                "characters": [dict(r) for r in rows]
            }

    def dex_text(self):
        lines = ["📚 فهرست شخصیت‌های فعلی:"]

        lines += [
            f"• {c['name']} | {c['anime']} | {c['rarity']}"
            for c in CATALOG
        ]

        lines.append(
            "\nتصاویر تا زمان تأیید دستی نمایش داده نمی‌شوند."
        )

        return "\n".join(lines)

    def leaderboard(self):
        with self.connect() as con:
            rows = con.execute("""
                SELECT u.user_id, u.name,
                COALESCE(SUM(c.count),0) total,
                u.coins
                FROM users u
                LEFT JOIN collection c ON c.user_id=u.user_id
                GROUP BY u.user_id
                ORDER BY total DESC, u.coins DESC
                LIMIT 10
            """).fetchall()

        if not rows:
            return "هنوز بازیکنی در رتبه‌بندی نیست."

        lines = []

        for i, r in enumerate(rows, 1):
            coins = "∞" if self.is_admin(r["user_id"]) else r["coins"]

            lines.append(
                f"{i}. {r['name']} — {r['total']} شخصیت | 🪙 {coins}"
            )

        return "🏆 رتبه‌بندی شکارچی‌ها\n" + "\n".join(lines)
