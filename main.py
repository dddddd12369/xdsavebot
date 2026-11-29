import logging
import os

from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram.webhook.aiohttp_server import (
    SimpleRequestHandler,
    setup_application,
)

TOKEN = os.getenv("BOT_TOKEN")
BASE_URL = os.getenv("BASE_URL") or os.getenv("RENDER_EXTERNAL_URL")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

logging.basicConfig(level=logging.INFO)

dp = Dispatcher()


@dp.message(CommandStart())
async def start_handler(message: Message):
    await message.answer(
        "Assalomu alaykum! 👋\n"
        "XD Save Bot xizmatiga xush kelibsiz!\n\n"
        "Bot tez orada ishga tushadi."
    )


async def on_startup(bot: Bot):
    await bot.set_webhook(
        url=f"{BASE_URL}/webhook",
        secret_token=WEBHOOK_SECRET,
    )
    logging.info("Webhook muvaffaqiyatli ulandi")


async def health_check(request):
    return web.Response(text="XD Save Bot ishlayapti!")


def main():
    if not TOKEN:
        raise ValueError("BOT_TOKEN topilmadi!")

    if not BASE_URL:
        raise ValueError("BASE_URL topilmadi!")

    if not WEBHOOK_SECRET:
        raise ValueError("WEBHOOK_SECRET topilmadi!")

    bot = Bot(token=TOKEN)

    dp.startup.register(on_startup)

    app = web.Application()

    app.router.add_get("/", health_check)

    webhook_handler = SimpleRequestHandler(
        dispatcher=dp,
        bot=bot,
        secret_token=WEBHOOK_SECRET,
    )

    webhook_handler.register(app, path="/webhook")

    setup_application(app, dp, bot=bot)

    port = int(os.getenv("PORT", "10000"))

    web.run_app(
        app,
        host="0.0.0.0",
        port=port,
    )


if __name__ == "__main__":
    main()
