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

import aiohttp
from pyrogram import filters
from pyrogram.enums import ChatAction, ParseMode

import config
from RuhiMusic import app
from config import BANNED_USERS

log = logging.getLogger(__name__)


@app.on_message(filters.command(["ai", "ask", "gpt", "chatgpt"], prefixes=["/", "!", "."]) & ~BANNED_USERS)
async def ai_chat(client, message):
    """Ask an AI model. Needs AI_API_KEY (OpenAI-compatible endpoint)."""
    if not config.AI_API_KEY:
        return await message.reply_text("❍ ᴀɪ ɪs ɴᴏᴛ ᴇɴᴀʙʟᴇᴅ. ᴏᴡɴᴇʀ ɴᴇᴇᴅs ᴛᴏ sᴇᴛ <code>AI_API_KEY</code>.")

    query = None
    if len(message.command) > 1:
        query = message.text.split(None, 1)[1]
    elif message.reply_to_message and (message.reply_to_message.text or message.reply_to_message.caption):
        query = message.reply_to_message.text or message.reply_to_message.caption
    if not query:
        return await message.reply_text("❍ ᴇxᴀᴍᴘʟᴇ:\n\n<code>/ai where is the Taj Mahal?</code>")

    await client.send_chat_action(message.chat.id, ChatAction.TYPING)
    payload = {"model": config.AI_MODEL, "messages": [{"role": "user", "content": query}]}
    headers = {"Authorization": f"Bearer {config.AI_API_KEY}", "Content-Type": "application/json"}
    try:
        timeout = aiohttp.ClientTimeout(total=60)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(config.AI_API_URL, json=payload, headers=headers) as resp:
                if resp.status != 200:
                    log.warning("AI API returned HTTP %s", resp.status)
                    return await message.reply_text(f"❍ ᴀɪ ʀᴇǫᴜᴇsᴛ ғᴀɪʟᴇᴅ (ʜᴛᴛᴘ {resp.status}).")
                data = await resp.json(content_type=None)
        result = data["choices"][0]["message"]["content"].strip()
        if not result:
            raise ValueError("empty answer")
    except Exception as e:
        log.warning("AI command failed: %s: %s", type(e).__name__, e)
        return await message.reply_text("❍ ᴀɪ ɢᴀᴠᴇ ɴᴏ ᴜsᴇᴀʙʟᴇ ᴀɴsᴡᴇʀ. ᴛʀʏ ᴀɢᴀɪɴ ʟᴀᴛᴇʀ.")

    for i in range(0, len(result), 4000):  # Telegram limit is 4096 chars
        await message.reply_text(result[i : i + 4000], parse_mode=ParseMode.DISABLED)
