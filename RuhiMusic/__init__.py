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

from RuhiMusic.core.bot import Ruhi
from RuhiMusic.core.dir import dirr
from RuhiMusic.core.git import git
from RuhiMusic.core.userbot import Userbot
from RuhiMusic.misc import dbb, heroku

from .logging import LOGGER

dirr()
git()
dbb()
heroku()

app = Ruhi()
userbot = Userbot()


from .platforms import *

Apple = AppleAPI()
Carbon = CarbonAPI()
SoundCloud = SoundAPI()
Spotify = SpotifyAPI()
Resso = RessoAPI()
Telegram = TeleAPI()
YouTube = YouTubeAPI()

# a dead picture link must never stop /start, /help, /ping ... from answering
import config as _config
from pyrogram import Client as _Client
from RuhiMusic.utils.safe_media import apply as _patch_safe_media

_patch_safe_media(_Client, _config.BANNER_URL, LOGGER(__name__))
