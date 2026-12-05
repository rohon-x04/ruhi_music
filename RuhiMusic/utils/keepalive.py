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

import os

from aiohttp import web

from RuhiMusic.logging import LOGGER


async def start_keepalive():
    """Tiny HTTP server so hosts that need an open port (Render Web Service,
    Koyeb, Railway, ...) see the app as healthy. Only runs when PORT is set."""
    port = os.environ.get("PORT")
    if not port or not port.isdigit():
        return None

    async def alive(_request):
        return web.Response(text="🦋 Ruhi x Music is running")

    app = web.Application()
    app.router.add_get("/", alive)
    app.router.add_get("/health", alive)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", int(port)).start()
    LOGGER(__name__).info(f"Keep-alive web server listening on port {port}")
    return runner
