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
from pyrogram.types import Message

from RuhiMusic import app
from RuhiMusic.utils.database import get_loop, set_loop
from RuhiMusic.utils.decorators import AdminRightsCheck
from RuhiMusic.utils.inline import close_markup
from config import BANNED_USERS


@app.on_message(filters.command(["loop", "cloop"]) & filters.group & ~BANNED_USERS)
@AdminRightsCheck
async def admins(cli, message: Message, _, chat_id):
    usage = _["admin_17"]
    if len(message.command) != 2:
        return await message.reply_text(usage)
    state = message.text.split(None, 1)[1].strip()
    if state.isnumeric():
        state = int(state)
        if 1 <= state <= 10:
            got = await get_loop(chat_id)
            if got != 0:
                state = got + state
            if int(state) > 10:
                state = 10
            await set_loop(chat_id, state)
            return await message.reply_text(
                text=_["admin_18"].format(state, message.from_user.mention),
                reply_markup=close_markup(_),
            )
        else:
            return await message.reply_text(_["admin_17"])
    elif state.lower() == "enable":
        await set_loop(chat_id, 10)
        return await message.reply_text(
            text=_["admin_18"].format(state, message.from_user.mention),
            reply_markup=close_markup(_),
        )
    elif state.lower() == "disable":
        await set_loop(chat_id, 0)
        return await message.reply_text(
            _["admin_19"].format(message.from_user.mention),
            reply_markup=close_markup(_),
        )
    else:
        return await message.reply_text(usage)
