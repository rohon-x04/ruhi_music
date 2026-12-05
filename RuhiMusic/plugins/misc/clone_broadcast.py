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

import asyncio
import logging

from pyrogram import Client, filters

from RuhiMusic import app
from RuhiMusic.utils.clonedb import clonebotdb, get_served_chats_clone
from config import API_HASH, API_ID, BANNED_USERS, OWNER_ID

log = logging.getLogger(__name__)
_running = False


@app.on_message(filters.command(["broadcastclones", "gcbroadcast"]) & filters.user(OWNER_ID) & ~BANNED_USERS)
async def broadcast_to_clones(client, message):
    """Owner only. Send a text (or a replied message) to every chat served by every cloned bot."""
    global _running
    reply = message.reply_to_message
    if not reply and len(message.command) < 2:
        return await message.reply_text("ᴜsᴀɢᴇ: <code>/broadcastclones your text</code> ᴏʀ ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴍᴇssᴀɢᴇ.")
    if _running:
        return await message.reply_text("ᴀ ᴄʟᴏɴᴇ ʙʀᴏᴀᴅᴄᴀsᴛ ɪs ᴀʟʀᴇᴀᴅʏ ʀᴜɴɴɪɴɢ.")
    text = None if reply else message.text.split(None, 1)[1]

    _running = True
    status = await message.reply_text("🔄 <b>ʙʀᴏᴀᴅᴄᴀsᴛ ᴛᴏ ᴀʟʟ ᴄʟᴏɴᴇs sᴛᴀʀᴛᴇᴅ…</b>")
    bots_done = chats_sent = 0
    try:
        for clone in list(clonebotdb.find({})):
            token = clone.get("token")
            if not token:
                continue
            temp = Client(
                f"broadcast_{clone['bot_id']}",
                api_id=API_ID,
                api_hash=API_HASH,
                bot_token=token,
                in_memory=True,
            )
            try:
                await temp.start()
                for chat in await get_served_chats_clone(temp.me.id):
                    try:
                        chat_id = int(chat["chat_id"])
                        if reply:
                            await temp.forward_messages(chat_id, message.chat.id, reply.id)
                        else:
                            await temp.send_message(chat_id, text)
                        chats_sent += 1
                        await asyncio.sleep(0.2)
                    except Exception:
                        pass
                bots_done += 1
            except Exception as e:  # expired token etc.: skip this clone
                log.warning("clone broadcast skipped %s: %s", clone.get("username"), type(e).__name__)
            finally:
                try:
                    await temp.stop()
                except Exception:
                    pass
    finally:
        _running = False
    await status.edit_text(f"✅ <b>ᴅᴏɴᴇ.</b>\nᴄʟᴏɴᴇs ᴘʀᴏᴄᴇssᴇᴅ: <code>{bots_done}</code>\nᴄʜᴀᴛs ʀᴇᴀᴄʜᴇᴅ: <code>{chats_sent}</code>")
