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
from pyrogram.enums import ParseMode

from RuhiMusic import app
from config import BANNED_USERS


@app.on_message(filters.command("id") & ~BANNED_USERS)
async def getid(client, message):
    chat = message.chat
    reply = message.reply_to_message

    text = f"**[ᴍᴇssᴀɢᴇ ɪᴅ:]({message.link})** `{message.id}`\n"
    if message.from_user:
        uid = message.from_user.id
        text += f"**[ʏᴏᴜʀ ɪᴅ:](tg://user?id={uid})** `{uid}`\n"

    if len(message.command) == 2:
        try:
            user = await client.get_users(message.command[1].strip())
            text += f"**[ᴜsᴇʀ ɪᴅ:](tg://user?id={user.id})** `{user.id}`\n"
        except Exception:
            return await message.reply_text("ᴛʜɪs ᴜsᴇʀ ᴅᴏᴇsɴ'ᴛ ᴇxɪsᴛ.", quote=True)

    chat_label = f"[ᴄʜᴀᴛ ɪᴅ:](https://t.me/{chat.username})" if chat.username else "ᴄʜᴀᴛ ɪᴅ:"
    text += f"**{chat_label}** `{chat.id}`\n\n"

    if reply:
        text += f"**[ʀᴇᴘʟɪᴇᴅ ᴍᴇssᴀɢᴇ ɪᴅ:]({reply.link})** `{reply.id}`\n"
        if reply.from_user:
            text += f"**[ʀᴇᴘʟɪᴇᴅ ᴜsᴇʀ ɪᴅ:](tg://user?id={reply.from_user.id})** `{reply.from_user.id}`\n"
        if reply.sender_chat:
            text += f"ɪᴅ ᴏғ ᴛʜᴇ ʀᴇᴘʟɪᴇᴅ ᴄʜᴀᴛ/ᴄʜᴀɴɴᴇʟ ɪs `{reply.sender_chat.id}`\n"
        fwd = getattr(reply, "forward_from_chat", None)
        if fwd:
            text += f"ᴛʜᴇ ғᴏʀᴡᴀʀᴅᴇᴅ ᴄʜᴀɴɴᴇʟ, {fwd.title}, ʜᴀs ᴀɴ ɪᴅ ᴏғ `{fwd.id}`\n"

    await message.reply_text(text, disable_web_page_preview=True, parse_mode=ParseMode.DEFAULT)
