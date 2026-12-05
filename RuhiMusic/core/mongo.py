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

from config import (
    DB_BACKEND,
    FIREBASE_CREDENTIALS,
    FIREBASE_PROJECT_ID,
    FIRESTORE_DATABASE,
    MONGO_DB_URI,
)

from ..logging import LOGGER

_backend = DB_BACKEND
if _backend == "auto":
    _backend = "firebase" if FIREBASE_CREDENTIALS else "mongo"

if _backend == "firebase":
    LOGGER(__name__).info("Connecting to your Firebase (Firestore) Database...")
    if not FIREBASE_CREDENTIALS:
        LOGGER(__name__).error("DB_BACKEND=firebase but FIREBASE_CREDENTIALS is not set.")
        exit()
    try:
        from .firestore_db import connect_firestore

        mongodb, pymongodb = connect_firestore(
            FIREBASE_CREDENTIALS, FIREBASE_PROJECT_ID, FIRESTORE_DATABASE
        )
        LOGGER(__name__).info("Connected to your Firebase (Firestore) Database.")
    except Exception as ex:
        LOGGER(__name__).error(f"Failed to connect to Firebase: {type(ex).__name__}: {ex}")
        exit()
else:
    if not MONGO_DB_URI:
        LOGGER(__name__).error(
            "No database configured. Set MONGO_DB_URI (MongoDB) or FIREBASE_CREDENTIALS (Firebase)."
        )
        exit()
    from motor.motor_asyncio import AsyncIOMotorClient
    from pymongo import MongoClient

    LOGGER(__name__).info("Connecting to your Mongo Database...")
    try:
        _mongo_async_ = AsyncIOMotorClient(MONGO_DB_URI)
        mongodb = _mongo_async_.dora
        # sync handle (used by the clone-bot registry)
        _mongo_sync_ = MongoClient(MONGO_DB_URI)
        pymongodb = _mongo_sync_.dora
        LOGGER(__name__).info("Connected to your Mongo Database.")
    except Exception:
        LOGGER(__name__).error("Failed to connect to your Mongo Database.")
        exit()
