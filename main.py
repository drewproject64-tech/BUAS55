import logging
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from pathlib import Path

from telegram import BotCommand, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardRemove, Update
from telegram.error import BadRequest
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
from tools import text_stats, calculate, convert

NAME = "BUAS55"
USERNAME = "BUAS55tool_bot"
ABOUT = "BUAS55 offers practical tools for counting words, performing calculations and converting everyday units."
DESCRIPTION = ("Welcome to BUAS55, an interactive utility bot for everyday tasks. "
               "Analyze text, solve basic mathematical calculations and convert measurement units "
               "directly within Telegram. Select any tool from the main menu to get started.")
WELCOME = "👑 BUAS55 PROMOTION 100%*🔥\n\n🎁 Bonus Member 100%\n💰 Min Deposit 10RB\n💸 Min Withdraw 30RB\n⚡️ Deposit & Withdraw Cepat\n🎮 Ratusan Game Menarik\n\n🚀 Daftar & Claim Sekarang!"
JOIN_KEYBOARD = InlineKeyboardMarkup([[InlineKeyboardButton("Gabung Sekarang", url="https://wde.la/bu5tg")]])
BUTTONS = {
    "📝 Word & Character Counter": "count",
    "🧮 Calculator": "calc",
    "📏 Unit Converter": "convert",
}
REMOVE_KEYBOARD = ReplyKeyboardRemove()
PROMPTS = {
    "count": "Send any text to count its words, characters and lines.",
    "calc": "Enter a basic calculation, e.g. 12 * 5, 25 + 10, 8 - 3 or 100 / 4.",
    "convert": ("Enter a conversion, e.g. 5 km to m, 2 kg to lb or 32 f to c.\n\n"
                "Length: mm, cm, m, km, in, ft, mi\n"
                "Mass: mg, g, kg, oz, lb\nTemperature: c, f, k"),
}
FUNCTIONS = {"count": text_stats, "calc": calculate, "convert": convert}
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)

async def setup(app: Application):
    me = await app.bot.get_me()
    if not me.username or me.username.lower() != USERNAME.lower():
        raise RuntimeError("BOT_TOKEN does not belong to @BUAS55tool_bot.")
    await app.bot.set_my_name(NAME)
    await app.bot.set_my_short_description(ABOUT)
    await app.bot.set_my_description(DESCRIPTION)
    await app.bot.set_my_commands([
        BotCommand("start", "Show welcome message"),
        BotCommand("help", "How to use the tools"),
        BotCommand("cancel", "Close current tool"),
    ])
    logger.info("Bot profile configured for @%s", USERNAME)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.pop("mode", None)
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

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.pop("mode", None)
    await update.effective_message.reply_text("Current tool closed. Use /start or /help.", reply_markup=REMOVE_KEYBOARD)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "Use /count, /calc or /convert to open a utility tool.\n\n"
        + "\n\n".join(PROMPTS.values())
        + "\n\nUse /cancel to close the current tool. Tool inputs are processed in memory.",
        reply_markup=REMOVE_KEYBOARD,
    )

async def select_tool(update: Update, context: ContextTypes.DEFAULT_TYPE):
    command = update.effective_message.text.split()[0].split("@")[0].lstrip("/").lower()
    context.user_data["mode"] = command
    await update.effective_message.reply_text(PROMPTS[command], reply_markup=REMOVE_KEYBOARD)

async def receive(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.effective_message
    text = msg.text or ""
    if text in BUTTONS:
        mode = BUTTONS[text]
        context.user_data["mode"] = mode
        await msg.reply_text(PROMPTS[mode], reply_markup=REMOVE_KEYBOARD)
        return
    mode = context.user_data.get("mode")
    if not mode:
        await msg.reply_text("Use /start to view the welcome message or /help for utility commands.", reply_markup=REMOVE_KEYBOARD)
        return
    if len(text) > 4096:
        await msg.reply_text("Please send a shorter message.", reply_markup=REMOVE_KEYBOARD)
        return
    try:
        result = FUNCTIONS[mode](text)
    except ValueError as exc:
        await msg.reply_text(str(exc), reply_markup=REMOVE_KEYBOARD)
        return
    await msg.reply_text(f"{result}\n\nSend another input or use /help for other tools.", reply_markup=REMOVE_KEYBOARD)

async def fallback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text("Please send text or use /help for examples.", reply_markup=REMOVE_KEYBOARD)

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
    app.add_handler(CommandHandler("help", help_command, filters=private))
    app.add_handler(CommandHandler("cancel", cancel, filters=private))
    app.add_handler(CommandHandler(["count", "calc", "convert"], select_tool, filters=private))
    app.add_handler(MessageHandler(private & filters.TEXT & ~filters.COMMAND, receive))
    app.add_handler(MessageHandler(private, fallback))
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
