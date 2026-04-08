"""Minimal Telegram bot helper to send test messages.

Usage:
  1) Create a .env file next to this script with:
       TELEGRAM_BOT_TOKEN=123:ABC...
       TELEGRAM_CHAT_ID=123456789
  2) Install deps: pip install -r requirements.txt
  3) Run: python bot_manager.py "Hello from finderbot"

The chat ID can be obtained via @userinfobot or by sending a message to your bot and reading updates.
"""
import asyncio
import logging
import os
import sys
from typing import Optional

from dotenv import load_dotenv
from telegram import Bot
from telegram.error import TelegramError

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="[%(levelname)s] %(message)s",
)

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")


def _require_env(var_name: str, aliases: tuple[str, ...] = ()) -> str:
    """Fetch an environment variable, trying optional aliases for convenience."""
    for name in (var_name, *aliases):
        value = os.getenv(name)
        if value:
            return value

    alias_hint = f" (aliases tried: {', '.join(aliases)})" if aliases else ""
    raise RuntimeError(
        f"Missing environment variable {var_name}{alias_hint}. "
        "Create a .env file or export it before running."
    )


async def send_message(text: str, chat_id: Optional[str] = None) -> None:
    token = _require_env("TELEGRAM_BOT_TOKEN", aliases=("TELEGRAM_TOKEN",))
    target_chat_id = chat_id or _require_env(
        "TELEGRAM_CHAT_ID", aliases=("CHAT_ID", "USER_ID")
    )

    bot = Bot(token=token)
    try:
        await bot.send_message(chat_id=target_chat_id, text=text)
        logging.info("Sent message to chat %s", target_chat_id)
    except TelegramError as exc:
        logging.error("Failed to send message: %s", exc)
        raise


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python bot_manager.py 'Your test message'")
        sys.exit(1)

    message = " ".join(sys.argv[1:])
    asyncio.run(send_message(message))


if __name__ == "__main__":
    main()
