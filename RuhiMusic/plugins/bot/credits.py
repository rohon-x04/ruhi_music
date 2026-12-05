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

from pyrogram import filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

import config
from RuhiMusic import app
from config import BANNED_USERS


@app.on_message(filters.command(["credits", "about", "oper"]) & ~BANNED_USERS)
async def credits_cmd(client, message: Message):
    await message.reply_text(
        "<blockquote><b>🦋 Ruhi x Music</b>\n\n"
        "<b>• ᴅᴇᴠᴇʟᴏᴘᴇʀs :</b> <a href='https://github.com/rohon-x04'>ʀᴏʜ4ɴ</a> &amp; ʀᴜɴᴀᴋ (@ezx.rohon)\n"
        "<b>• ᴇɴɢɪɴᴇ :</b> Pyrogram + PyTgCalls\n\n"
        "<b>• ᴄᴏᴘʏʀɪɢʜᴛ © 2026 ʀᴏʜ4ɴ</b></blockquote>",
        reply_markup=InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("🦋 ᴏᴡɴᴇʀ", url="https://github.com/rohon-x04"),
                    InlineKeyboardButton("🖥 sᴏᴜʀᴄᴇ", url=config.REPO_LINK),
                ],
                [InlineKeyboardButton("📢 sᴜᴘᴘᴏʀᴛ", url=config.SUPPORT_CHANNEL)],
            ]
        ),
        disable_web_page_preview=True,
    )
