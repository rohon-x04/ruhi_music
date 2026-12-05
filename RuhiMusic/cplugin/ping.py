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
from pyrogram.enums import ButtonStyle
import time
from datetime import datetime

import psutil
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

from config import SUPPORT_GROUP, PING_IMG_URL
from .utils import StartTime
from RuhiMusic.utils import get_readable_time
from RuhiMusic.utils.clonedb import get_owner_id_from_db, get_cloned_support_chat, get_cloned_support_channel


@Client.on_message(filters.command("ping"))
async def ping_clone(client: Client, message: Message):
    bot = await client.get_me()

    C_BOT_OWNER_ID = get_owner_id_from_db(bot.id)

    #Cloned Bot Support Chat and channel
    C_BOT_SUPPORT_GROUP = await get_cloned_support_chat(bot.id)
    C_SUPPORT_GROUP = f"https://t.me/{C_BOT_SUPPORT_GROUP}"
    C_BOT_SUPPORT_CHANNEL = await get_cloned_support_channel(bot.id)
    C_SUPPORT_CHANNEL = f"https://t.me/{C_BOT_SUPPORT_CHANNEL}"

    hmm = await message.reply_photo(
        photo=PING_IMG_URL, caption=f"{bot.mention} ɪs ᴘɪɴɢɪɴɢ..."
    )
    upt = int(time.time() - StartTime)
    cpu = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory().percent
    disk = psutil.disk_usage("/").percent
    start = datetime.now()
    resp = (datetime.now() - start).microseconds / 1000
    uptime = get_readable_time((upt))

    await hmm.edit_text(
        f"""➻ ᴩᴏɴɢ : `{resp}ᴍs`

<b><u>{bot.mention} sʏsᴛᴇᴍ sᴛᴀᴛs :</u></b>

๏ **ᴜᴩᴛɪᴍᴇ :** {uptime}
๏ **ʀᴀᴍ :** {mem}
๏ **ᴄᴩᴜ :** {cpu}
๏ **ᴅɪsᴋ :** {disk}""",
        reply_markup=InlineKeyboardMarkup(
            [
                [InlineKeyboardButton("sᴜᴘᴘᴏʀᴛ", url=C_SUPPORT_GROUP, style=ButtonStyle.PRIMARY)],
            ]
        ),
    )
