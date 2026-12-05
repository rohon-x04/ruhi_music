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
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message
from pyrogram.enums import ParseMode
from RuhiMusic import app
import config

TEXT = f"""
🔒 **Privacy Policy for {app.mention} !**

Your privacy is important to us. To learn more about how we collect, use, and protect your data, please review our Privacy Policy here: [Privacy Policy]({config.PRIVACY_LINK}).

If you have any questions or concerns, feel free to reach out to our [support team](https://t.me/MusicXUpdate).
"""

@app.on_message(filters.command("privacy"))
async def privacy(client, message: Message):
    keyboard = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "View Privacy Policy", url=config.SUPPORT_GROUP
                )
            ]
        ]
    )
    await message.reply_text(
        TEXT, 
        reply_markup=keyboard, 
        parse_mode=ParseMode.MARKDOWN, 
        disable_web_page_preview=True
    )

