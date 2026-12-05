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
import importlib

from pyrogram import idle
from pytgcalls.exceptions import NoActiveGroupCall

import config
from RuhiMusic import LOGGER, app, userbot
from RuhiMusic.core.call import Ruhi
from RuhiMusic.misc import sudo
from RuhiMusic.plugins import ALL_MODULES
from RuhiMusic.utils.database import get_banned_users, get_gbanned
from RuhiMusic.plugins.tools.clone import restart_bots
from RuhiMusic.utils.keepalive import start_keepalive
from config import BANNED_USERS


async def init():
    await start_keepalive()  # open $PORT first so Render/Koyeb health checks pass
    if (
        not config.STRING1
        and not config.STRING2
        and not config.STRING3
        and not config.STRING4
        and not config.STRING5
    ):
        LOGGER(__name__).error(
            "𝐒𝐭𝐫𝐢𝐧𝐠 𝐒𝐞𝐬𝐬𝐢𝐨𝐧 𝐍𝐨𝐭 𝐅𝐢𝐥𝐥𝐞𝐝, 𝐏𝐥𝐞𝐚𝐬𝐞 𝐅𝐢𝐥𝐥 𝐀 𝐏𝐲𝐫𝐨𝐠𝐫𝐚𝐦 V2 𝐒𝐞𝐬𝐬𝐢𝐨𝐧 🤬"
        )
        exit()
    await sudo()
    try:
        users = await get_gbanned()
        for user_id in users:
            BANNED_USERS.add(user_id)
        users = await get_banned_users()
        for user_id in users:
            BANNED_USERS.add(user_id)
    except:
        pass
    await app.start()
    for all_module in ALL_MODULES:
        importlib.import_module("RuhiMusic.plugins" + all_module)
    LOGGER("RuhiMusic.plugins").info("𝐀𝐥𝐥 𝐅𝐞𝐚𝐭𝐮𝐫𝐞𝐬 𝐋𝐨𝐚𝐝𝐞𝐝 𝐁𝐚𝐛𝐲 🥳...")
    await userbot.start()
    await Ruhi.start()
    try:
        await Ruhi.stream_call("https://te.legra.ph/file/29f784eb49d230ab62e9e.mp4")
    except NoActiveGroupCall:
        LOGGER("RuhiMusic").error(
            "𝐏𝐥𝐞𝐚𝐬𝐞 𝐓𝐮𝐫𝐧 𝐎𝐧 𝐓𝐡𝐞 𝐕𝐢𝐝𝐞𝐨𝐜𝐡𝐚𝐭 𝐎𝐟 𝐘𝐨𝐮𝐫 𝐋𝐨𝐠 𝐆𝐫𝐨𝐮𝐩/𝐂𝐡𝐚𝐧𝐧𝐞𝐥.\n\n𝐒𝐭𝐨𝐩𝐩𝐢𝐧𝐠 𝐁𝐨𝐭..."
        )
        exit()
    except:
        pass
    await Ruhi.decorators()
    try:
        await restart_bots()  # bring every cloned bot back online
    except Exception as e:
        LOGGER("RuhiMusic").error(f"Cloned bots could not be restarted: {type(e).__name__}: {e}")
    LOGGER("RuhiMusic").info(
        "\n╔═════ஜ۩۞۩ஜ═════╗\n"
        "  ♨️ 𝗥𝗨𝗛𝗜 𝗫 𝗠𝗨𝗦𝗜𝗖 ♨️\n"
        "  ☠️ 𝗥𝗢𝗛𝗢𝗡-𝗫𝟬𝟰 & 𝗥𝗨𝗡𝗔𝗞 ☠️\n"
        "╚═════ஜ۩۞۩ஜ═════╝"
    )
    await idle()
    await app.stop()
    await userbot.stop()
    LOGGER("RuhiMusic").info(
        "\n╔═════ஜ۩۞۩ஜ═════╗\n"
        "  ♨️ 𝗥𝗨𝗛𝗜 𝗫 𝗠𝗨𝗦𝗜𝗖 ♨️\n"
        "  ☠️ 𝗥𝗢𝗛𝗢𝗡-𝗫𝟬𝟰 & 𝗥𝗨𝗡𝗔𝗞 ☠️\n"
        "╚═════ஜ۩۞۩ஜ═════╝"
    )


if __name__ == "__main__":
    asyncio.get_event_loop().run_until_complete(init())
