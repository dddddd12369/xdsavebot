
import logging
import os
import asyncio
import tempfile
from pathlib import Path
import subprocess
import yt_dlp
from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton,
)
from aiogram.webhook.aiohttp_server import (
    SimpleRequestHandler,
    setup_application,
)
from shazamio import Shazam
TOKEN = os.getenv("BOT_TOKEN")
BASE_URL = os.getenv("BASE_URL") or os.getenv("RENDER_EXTERNAL_URL")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

logging.basicConfig(level=logging.INFO)
def extract_audio(video_path: str, audio_path: str):
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i", video_path,
            "-vn",
            "-ac", "1",
            "-ar", "44100",
            audio_path,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
async def download_media(url: str, output_path: str):
    def download():
        options = {
            "format": "best[ext=mp4]/best",
            "outtmpl": output_path,
            "noplaylist": True,
            "quiet": True,
            "no_warnings": True,
        }

        with yt_dlp.YoutubeDL(options) as ydl:
            ydl.download([url])

    await asyncio.to_thread(download)
dp = Dispatcher()

platforms = [
    ["📸 Instagram", "🎵 TikTok"],
    ["▶️ YouTube", "👻 Snapchat"],
    ["💗 Likee", "📌 Pinterest"],
    ["🔵 Facebook", "✈️ Telegram"],
    ["🧵 Threads", "🎧 Musiqani aniqlash"],
    ["👤 Mening fayllarim", "⚙️ Sozlamalar"],
]

main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text=item) for item in row]
        for row in platforms
    ],
    resize_keyboard=True,
    input_field_placeholder="Platformani tanlang..."
)

@dp.message(CommandStart())
async def start_handler(message: Message):
    await message.answer(
        "Assalomu alaykum! 👋\n\n"
        "XD Save Bot xizmatiga xush kelibsiz!\n"
        "Kerakli platformani tanlang:",
        reply_markup=main_menu,
    )


@dp.message(Command("menu"))
async def menu_handler(message: Message):
    await message.answer(
        "Asosiy menyu:",
        reply_markup=main_menu,
    )


@dp.message(Command("my"))
async def my_handler(message: Message):
    await message.answer(
        "👤 Sizning fayllaringiz bo‘limi tez orada ishga tushadi."
    )


@dp.message(Command("playlist"))
async def playlist_handler(message: Message):
    await message.answer(
        "🎵 Playlist bo‘limi tez orada ishga tushadi."
    )


@dp.message(Command("round"))
async def round_handler(message: Message):
    await message.answer(
        "🔄 Dumaloq video tayyorlash funksiyasi tez orada ishga tushadi."
    )


@dp.message(Command("top"))
async def top_handler(message: Message):
    await message.answer(
        "🏆 Top yuklamalar bo‘limi tez orada ishga tushadi."
    )


@dp.message(Command("new"))
async def new_handler(message: Message):
    await message.answer(
        "🆕 Yangi imkoniyatlar tez orada qo‘shiladi."
    )


@dp.message(Command("settings"))
async def settings_handler(message: Message):
    await message.answer(
        "⚙️ Sozlamalar bo‘limi tez orada ishga tushadi."
    )



@dp.message()
async def message_handler(message: Message):
    text = message.text or ""
    media = message.voice or message.audio or message.video or message.video_note

    if media:
        status = await message.answer("🎧 Musiqa aniqlanmoqda...")

        try:
            file_info = await message.bot.get_file(media.file_id)

            with tempfile.TemporaryDirectory() as temp_dir:
                input_path = os.path.join(temp_dir, "input_media")
                audio_path = os.path.join(temp_dir, "audio.mp3")

                await message.bot.download_file(
                    file_info.file_path,
                    destination=input_path
                )

                await asyncio.to_thread(
                    extract_audio,
                    input_path,
                    audio_path
                )

                async with Shazam() as shazam:
                    result = await shazam.recognize(audio_path)

                track = getattr(result, "track", None)

                if track and track.title:
                    title = track.title
                    artist = track.subtitle or "Ijrochi aniqlanmadi"

                    await message.answer(
                        f"🎵 **Musiqa topildi!**\n\n"
                        f"🎧 Qo‘shiq: {title}\n"
                        f"👤 Ijrochi: {artist}",
                        parse_mode="Markdown"
                    )
                else:
                    await message.answer(
                        "❌ Musiqa aniqlanmadi. Boshqa audio yuboring."
                    )

            await status.delete()

        except Exception:
            logging.exception("Shazam aniqlashda xatolik")
            await status.edit_text(
                "❌ Musiqani aniqlashda xatolik yuz berdi."
            )

        return
    if any(
        domain in text.lower()
        for domain in [
            "tiktok.com/",
            "vm.tiktok.com/",
            "vt.tiktok.com/",
            "instagram.com/",
            "youtube.com/",
            "youtu.be/",
        ]
    ):
        status = await message.answer("⏳ Video yuklanmoqda...")

        try:
            with tempfile.TemporaryDirectory() as temp_dir:
                output_path = os.path.join(temp_dir, "video.mp4")

                await download_media(text.strip(), output_path)

                if not os.path.exists(output_path):
                    raise FileNotFoundError("Video fayli topilmadi")

                from aiogram.types import FSInputFile

                await message.answer_video(
                    video=FSInputFile(output_path),
                    caption="✅ Video tayyor!"
                )

            await status.delete()

        except Exception:
            logging.exception("Video yuklashda xatolik")
            await status.edit_text(
                "❌ Videoni yuklab bo‘lmadi. "
                "Havolani tekshiring yoki boshqa video yuboring."
            )
       

    elif text in [
        "📸 Instagram", "🎵 TikTok", "▶️ YouTube",
        "👻 Snapchat", "💗 Likee", "📌 Pinterest",
        "🔵 Facebook", "✈️ Telegram", "🧵 Threads",
    ]:
        await message.answer(
            f"{text} tanlandi.\n\n"
            "Havolani yuboring."
        )

    elif text == "🎧 Musiqani aniqlash":
        await message.answer(
            "🎧 Musiqani aniqlash keyingi bosqichda ulanadi."
        )

    elif text == "👤 Mening fayllarim":
        await my_handler(message)

    elif text == "⚙️ Sozlamalar":
        await settings_handler(message)

    else:
        await message.answer(
            "Iltimos, menyudan kerakli platformani tanlang.",
            reply_markup=main_menu,
        )

async def on_startup(bot: Bot):
    await bot.set_webhook(
        url=f"{BASE_URL}/webhook",
        secret_token=WEBHOOK_SECRET,
    )
    logging.info("Webhook ulandi")


async def health_check(request):
    return web.Response(text="XD Save Bot ishlayapti!")


def main():
    if not TOKEN or not BASE_URL or not WEBHOOK_SECRET:
        raise ValueError("BOT_TOKEN, BASE_URL yoki WEBHOOK_SECRET topilmadi!")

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
    web.run_app(app, host="0.0.0.0", port=port)


if __name__ == "__main__":
    main()
