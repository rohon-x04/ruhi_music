# =============================================================================
#  🦋 Ruhi x Music — Telegram Voice-Chat Music Bot
# -----------------------------------------------------------------------------
#  Author:       runak dev (@ezx.rohon)  &  rohon-x04
#  GitHub:       https://github.com/rohon-x04
#  Copyright:    © 2026 rohon-x04 & Runak. All rights reserved under the license.
#  License:      MIT
#
#  IMPORTANT:
#    • If you copy or fork this code into your own bot,
#      you MUST keep this header and give proper credit to the author.
#
#  Thank you for respecting open-source software!
# =============================================================================
from pyrogram import Client, filters
from pyrogram.enums import ButtonStyle
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

from RuhiMusic.repo_link import REPO_LINK
from config import BANNED_USERS


@Client.on_message(filters.command(["repo", "source"]) & ~BANNED_USERS)
async def repo_clone(client: Client, message: Message):
    await message.reply_text(
        "🔑 <b>sᴏᴜʀᴄᴇ ᴄᴏᴅᴇ</b>\n\nᴛᴀᴘ ᴛʜᴇ ʙᴜᴛᴛᴏɴ ʙᴇʟᴏᴡ ᴛᴏ ᴏᴘᴇɴ ᴛʜᴇ ʀᴇᴘᴏ.",
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton("🎐 sᴏᴜʀᴄᴇ", url=REPO_LINK, style=ButtonStyle.SUCCESS)]]
        ),
        disable_web_page_preview=True,
    )
