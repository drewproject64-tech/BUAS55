import logging
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from pathlib import Path

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardRemove, Update
from telegram.error import BadRequest, RetryAfter, TelegramError
from telegram.ext import Application, CommandHandler, ContextTypes, filters

NAME = "BUAS55"
USERNAME = "BUAS55tool_bot"
ABOUT = "BUAS55 offers practical tools for counting words, performing calculations and converting everyday units."
DESCRIPTION = ("Welcome to BUAS55, an interactive utility bot for everyday tasks. "
               "Analyze text, solve basic mathematical calculations and convert measurement units "
               "directly within Telegram. Select any tool from the main menu to get started.")
WELCOME = "👑 BUAS55 PROMOTION 100%*🔥\n\n🎁 Bonus Member 100%\n💰 Min Deposit 10RB\n💸 Min Withdraw 30RB\n⚡️ Deposit & Withdraw Cepat\n🎮 Ratusan Game Menarik\n\n🚀 Daftar & Claim Sekarang!"
JOIN_KEYBOARD = InlineKeyboardMarkup([[InlineKeyboardButton("Gabung Sekarang", url="https://wde.la/bu5tg")]])
REMOVE_KEYBOARD = ReplyKeyboardRemove()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)

async def setup(app: Application):
    me = await app.bot.get_me()
    if not me.username or me.username.lower() != USERNAME.lower():
        raise RuntimeError("BOT_TOKEN does not belong to @BUAS55tool_bot.")
    # Preserve the existing Telegram profile; never rewrite it on restart.
    logger.info("Connected to @%s; existing name, About and description retained.", USERNAME)
    try:
        if await app.bot.get_my_commands():
            await app.bot.delete_my_commands()
        logger.info("Command menu cleared.")
    except RetryAfter as exc:
        logger.warning("Command menu cleanup rate-limited; retry only after %s seconds.", exc.retry_after)
    except TelegramError as exc:
        logger.warning("Command menu cleanup unavailable: %s", type(exc).__name__)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text("Welcome to BUAS55.", reply_markup=REMOVE_KEYBOARD)
    image_path = Path(__file__).resolve().parent / "IMG-20261204-WA0004.jpg"
    try:
        with image_path.open("rb") as photo:
            await update.effective_message.reply_photo(
                photo=photo,
                caption=WELCOME,
                reply_markup=JOIN_KEYBOARD,
            )
    except (OSError, BadRequest) as exc:
        logger.warning("Welcome photo unavailable: %s", type(exc).__name__)
        await update.effective_message.reply_text(WELCOME, reply_markup=JOIN_KEYBOARD)

async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.error("Bot handler error: %s", type(context.error).__name__)
    if isinstance(update, Update) and update.effective_message:
        try:
            await update.effective_message.reply_text("Something went wrong. Please try again or use /start.", reply_markup=REMOVE_KEYBOARD)
        except Exception:
            logger.warning("Could not send error message")

def health_server(app):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path not in {"/", "/health"}:
                self.send_error(404)
                return
            ready = app.running and app.updater is not None and app.updater.running
            body = b"ok\n" if ready else b"starting\n"
            self.send_response(200 if ready else 503)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        def log_message(self, *args):
            pass
    server = ThreadingHTTPServer(("0.0.0.0", int(os.environ["PORT"])), Handler)
    Thread(target=server.serve_forever, daemon=True).start()
    return server

def main():
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("Set BOT_TOKEN in your environment.")
    app = Application.builder().token(token).post_init(setup).build()
    private = filters.ChatType.PRIVATE
    app.add_handler(CommandHandler("start", start, filters=private))
    app.add_error_handler(on_error)
    server = health_server(app) if os.getenv("PORT") else None
    try:
        app.run_polling(allowed_updates=["message"], bootstrap_retries=3)
    finally:
        if server:
            server.shutdown()
            server.server_close()

if __name__ == "__main__":
    main()
