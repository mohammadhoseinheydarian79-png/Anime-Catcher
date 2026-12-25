import os
import logging
from dotenv import load_dotenv
from rubpy.bot import BotClient, filters
from game import Game

load_dotenv()

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("senpai-catcher")

TOKEN = os.getenv("RUBIKA_BOT_TOKEN", "").strip()

if not TOKEN:
    raise SystemExit(
        "RUBIKA_BOT_TOKEN is missing. Add your token to environment variables."
    )

OWNER = "ℒ•Mohammad Hossein•ℒ"

game = Game("game.db")
app = BotClient(TOKEN)

WELCOME = f"""🎴 به Senpai Catcher روبیکا خوش اومدی!

دستورهای بازی:

/catch — شکار شخصیت
/profile — پروفایل و مجموعه
/dex — فهرست شخصیت‌ها
/top — رتبه‌بندی
/help — راهنما

سازنده: {OWNER}"""


def get_value(obj, *names):
    for name in names:
        if isinstance(obj, dict):
            value = obj.get(name)
        else:
            value = getattr(obj, name, None)

        if value is not None:
            return value

    return None


@app.on_update(filters.private)
async def handle_message(client, message):
    try:
        text = get_value(message, "text", "message", "body") or ""
        text = str(text).strip()

        if not text:
            return

        # شناسه واقعی فرستنده
        user_id = str(
            get_value(message, "author_guid") or "unknown"
        )

        name = str(
            get_value(message, "author_title", "first_name", "name")
            or "بازیکن"
        )

        low = text.lower()

        if low in ("/start", "start", "شروع", "سلام"):
            await message.reply(WELCOME)

        elif low in ("/help", "help", "راهنما"):
            await message.reply(
                "📌 راهنمای بازی\n\n"
                "catch یا شکار: پیدا کردن شخصیت تصادفی\n"
                "profile: مشاهده پروفایل و مجموعه\n"
                "dex: فهرست شخصیت‌ها\n"
                "top: رتبه‌بندی بازیکنان\n\n"
                "هر شکار رایگان است.\n"
                "فروشگاه و معامله در نسخه‌های بعدی اضافه می‌شوند.\n\n"
                f"سازنده: {OWNER}"
            )

        elif low in ("catch", "/catch", "شکار", "/شکار"):
            character, coins = game.catch(user_id, name)

            await message.reply(
                "✨ یک شخصیت پیدا کردی!\n\n"
                f"🎭 {character['name']}\n"
                f"📺 انیمه: {character['anime']}\n"
                f"💎 کمیابی: {character['rarity']}\n"
                f"🪙 سکه دریافت‌شده: {coins}\n\n"
                "برای دیدن مجموعه: /profile"
            )

        elif low in ("/profile", "profile", "پروفایل", "مجموعه"):
            profile = game.profile(user_id, name)

            lines = [
                f"👤 پروفایل {profile['name']}",
                f"🪙 سکه: {profile['coins']}",
                f"🎴 تعداد شخصیت‌ها: {profile['total']}",
                "",
                "مجموعه:"
            ]

            lines.extend(
                [
                    f"• {item['name']} — {item['rarity']} ×{item['count']}"
                    for item in profile["characters"][:25]
                ]
            )

            if not profile["characters"]:
                lines.append(
                    "هنوز شخصیتی نداری؛ با catch شروع کن!"
                )

            await message.reply("\n".join(lines))

        elif low in ("/dex", "dex", "شخصیت‌ها", "شخصیت ها"):
            await message.reply(game.dex_text())

        elif low in ("/top", "top", "رتبه", "رتبه‌بندی"):
            await message.reply(game.leaderboard())

        else:
            await message.reply(
                "دستور رو متوجه نشدم. برای راهنما /help رو بفرست."
            )

    except Exception:
        log.exception("Update handling failed")

        try:
            await message.reply(
                "مشکلی پیش اومد. کمی بعد دوباره امتحان کن."
            )
        except Exception:
            pass


if __name__ == "__main__":
    log.info("Senpai Catcher is starting...")
    app.run()
