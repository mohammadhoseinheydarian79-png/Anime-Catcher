import os
import logging
from dotenv import load_dotenv
from rubpy.bot import BotClient, filters
from game import Game

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)
log = logging.getLogger("senpai-catcher")

TOKEN = os.getenv("RUBIKA_BOT_TOKEN", "").strip()

if not TOKEN:
    raise SystemExit("RUBIKA_BOT_TOKEN is missing.")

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


@app.on_update(filters.private)
async def handle_message(client, update):
    try:
        log.info(
            "Update received: type=%s chat_id=%s",
            update.type,
            update.chat_id
        )

        message = update.new_message

        if message is None:
            log.info("No new message in this update.")
            return

        text = (message.text or "").strip()

        if not text:
            return

        user_id = str(message.sender_id or "unknown")
        name = "بازیکن"

        low = text.lower()

        if low in ("/start", "start", "شروع", "سلام"):
            response = WELCOME

        elif low in ("/help", "help", "راهنما"):
            response = (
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

            response = (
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
                f"• {item['name']} — {item['rarity']} ×{item['count']}"
                for item in profile["characters"][:25]
            )

            if not profile["characters"]:
                lines.append("هنوز شخصیتی نداری؛ با catch شروع کن!")

            response = "\n".join(lines)

        elif low in ("/dex", "dex", "شخصیت‌ها", "شخصیت ها"):
            response = game.dex_text()

        elif low in ("/top", "top", "رتبه", "رتبه‌بندی"):
            response = game.leaderboard()

        else:
            response = "دستور رو متوجه نشدم. برای راهنما /help رو بفرست."

        await update.reply(response)
        log.info("Reply sent successfully.")

    except Exception:
        log.exception("Update handling failed")

        try:
            await update.reply("مشکلی پیش اومد. کمی بعد دوباره امتحان کن.")
        except Exception:
            log.exception("Could not send error reply.")


if __name__ == "__main__":
    log.info("Senpai Catcher is starting...")
    app.run()
