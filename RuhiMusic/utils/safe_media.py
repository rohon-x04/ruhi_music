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

"""Makes every photo send/edit survive a dead image link.

A single broken picture URL (telegra.ph / graph.org links are often removed)
used to make /start, /help, /ping, /stats ... fail completely, so the text and
the inline buttons never appeared. With this patch the bot retries with the
bundled banner, and if that fails too it sends the same text + buttons without
a picture.
"""

_MEDIA_ERRORS = (
    "WEBPAGE_", "PHOTO_", "MEDIA_", "IMAGE_", "FILE_", "EXTERNAL_URL", "URL_INVALID",
)


def _is_media_error(exc) -> bool:
    text = f"{getattr(exc, 'ID', '')} {exc}".upper()
    return any(k in text for k in _MEDIA_ERRORS)


def apply(client_cls, fallback_url, logger=None):
    """Patch client_cls.send_photo / edit_message_media in place (idempotent)."""
    if getattr(client_cls, "_safe_media_patched", False):
        return
    orig_send = client_cls.send_photo
    orig_edit = client_cls.edit_message_media

    def log(msg):
        if logger:
            logger.warning(msg)

    async def send_photo(self, chat_id, photo, *args, **kwargs):
        try:
            return await orig_send(self, chat_id, photo, *args, **kwargs)
        except Exception as e:  # noqa: BLE001
            if not _is_media_error(e) or not isinstance(photo, str) or not photo.startswith("http"):
                raise
            log(f"photo failed ({type(e).__name__}); retrying with banner")
        if photo != fallback_url:
            try:
                return await orig_send(self, chat_id, fallback_url, *args, **kwargs)
            except Exception as e:  # noqa: BLE001
                if not _is_media_error(e):
                    raise
        caption = args[0] if args else kwargs.get("caption", "")
        keep = {
            k: v for k, v in kwargs.items()
            if k in (
                "parse_mode", "reply_markup", "disable_notification", "message_thread_id",
                "reply_to_message_id", "reply_parameters", "protect_content", "entities",
            )
        }
        if "caption_entities" in kwargs and kwargs["caption_entities"]:
            keep["entities"] = kwargs["caption_entities"]
        return await self.send_message(chat_id, caption or "​", **keep)

    async def edit_message_media(self, chat_id, message_id, media, *args, **kwargs):
        try:
            return await orig_edit(self, chat_id, message_id, media, *args, **kwargs)
        except Exception as e:  # noqa: BLE001
            url = getattr(media, "media", None)
            if not _is_media_error(e) or not isinstance(url, str) or not url.startswith("http"):
                raise
            log(f"edit media failed ({type(e).__name__}); retrying with banner")
        if url != fallback_url:
            media.media = fallback_url
            try:
                return await orig_edit(self, chat_id, message_id, media, *args, **kwargs)
            except Exception as e:  # noqa: BLE001
                if not _is_media_error(e):
                    raise
        keep = {k: v for k, v in kwargs.items() if k in ("reply_markup",)}
        caption = getattr(media, "caption", "") or "​"
        try:
            return await self.edit_message_caption(chat_id, message_id, caption, **keep)
        except Exception:  # noqa: BLE001
            return await self.edit_message_text(chat_id, message_id, caption, **keep)

    client_cls.send_photo = send_photo
    client_cls.edit_message_media = edit_message_media
    client_cls._safe_media_patched = True
