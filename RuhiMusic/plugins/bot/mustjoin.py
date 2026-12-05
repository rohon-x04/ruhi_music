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

import logging

from pyrogram import Client, filters
from pyrogram.enums import ButtonStyle
from pyrogram.errors import ChatWriteForbidden, UserNotParticipant
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

import config
from RuhiMusic import app
from RuhiMusic.misc import SUDOERS

log = logging.getLogger(__name__)
_warned = False


def _target():
    chat = (config.MUST_JOIN or "").strip().lstrip("@")
    if chat.lstrip("-").isdigit():
        return int(chat)
    return chat


@app.on_message(filters.incoming & filters.private, group=-1)
async def must_join_channel(client: Client, msg: Message):
    """Force-subscribe gate. Disabled unless MUST_JOIN is set."""
    global _warned
    if not config.MUST_JOIN or not msg.from_user:
        return
    if msg.from_user.id == config.OWNER_ID or msg.from_user.id in SUDOERS:
        return
    chat = _target()
    try:
        await client.get_chat_member(chat, msg.from_user.id)
    except UserNotParticipant:
        try:
            if isinstance(chat, str):
                link = "https://t.me/" + chat
            else:
                link = (await client.get_chat(chat)).invite_link
            await msg.reply_text(
                "๏ ʏᴏᴜ ᴍᴜsᴛ ᴊᴏɪɴ ᴏᴜʀ ᴄʜᴀɴɴᴇʟ ᴛᴏ ᴜsᴇ ᴛʜɪs ʙᴏᴛ.\n\nᴊᴏɪɴ ɪᴛ, ᴛʜᴇɴ sᴇɴᴅ /start ᴀɢᴀɪɴ.",
                reply_markup=InlineKeyboardMarkup(
                    [[InlineKeyboardButton("๏ ᴊᴏɪɴ ɴᴏᴡ ๏", url=link, style=ButtonStyle.PRIMARY)]]
                ),
            )
        except ChatWriteForbidden:
            pass
        except Exception as e:
            log.warning("MUST_JOIN prompt failed: %s", e)
            return
        await msg.stop_propagation()
    except Exception as e:
        # bot is not admin in the channel / wrong MUST_JOIN value: never lock users out
        if not _warned:
            _warned = True
            log.error("MUST_JOIN check disabled for now (%s: %s). Add the bot as admin in the channel.", type(e).__name__, e)
