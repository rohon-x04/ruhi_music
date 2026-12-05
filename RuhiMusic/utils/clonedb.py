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
from RuhiMusic.core.mongo import mongodb, pymongodb
from typing import Dict, List, Union

import config

cloneownerdb = mongodb.cloneownerdb
clonebotdb = pymongodb.clonebotdb
clonebotnamedb = mongodb.clonebotnamedb

# --- YE DO DATABASE COLLECTIONS ADD KIYE HAIN ---
chatsdbc = mongodb.chatsc       
usersdbc = mongodb.tgusersdbc   
# ------------------------------------------------

# clone bot owner
async def save_clonebot_owner(bot_id, user_id):
    await cloneownerdb.insert_one({"bot_id": bot_id, "user_id": user_id})


async def get_clonebot_owner(bot_id):
    result = await cloneownerdb.find_one({"bot_id": bot_id})
    if result:
        return result.get("user_id")
    else:
        return False


async def save_clonebot_username(bot_id, user_name):
    await clonebotnamedb.insert_one({"bot_id": bot_id, "user_name": user_name})


async def get_clonebot_username(bot_id):
    result = await clonebotnamedb.find_one({"bot_id": bot_id})
    if result:
        return result.get("user_name")
    else:
        return False


# new clone 

# Function to get owner_id dynamically for a given bot_id
def get_owner_id_from_db(bot_id):
    # MongoDB query to find the bot data using bot_id
    bot_data = clonebotdb.find_one({"bot_id": bot_id})
    if bot_data:
        return bot_data["user_id"]  # Assuming 'user_id' is the owner of the bot
    return None  # If no bot is found, return None

#check premium -------------
def check_bot_premium(bot_id):
    bot_details = clonebotdb.find_one({"bot_id": bot_id})

    if bot_details:
        if bot_details["premium"]:
            return True 
        else:
            return False
    else:
        return None
#check premium --------------


async def get_cloned_support_chat(bot_id: int) -> str:
    bot_details = clonebotdb.find_one({"bot_id": bot_id})
    value = (bot_details or {}).get("support")
    if not value or value in ("YourSupportChat", "No support chat set."):
        return config.tg_name(config.SUPPORT_GROUP)
    return value

async def get_cloned_support_channel(bot_id: int) -> str:
    bot_details = clonebotdb.find_one({"bot_id": bot_id})
    value = (bot_details or {}).get("channel")
    if not value or value in ("YourChannel", "No channel set."):
        return config.tg_name(config.SUPPORT_CHANNEL)
    return value


async def has_user_cloned_any_bot(user_id: int) -> bool:
    # Check if the user has cloned any bot (search by user_id)
    cloned_bot = clonebotdb.find_one({"user_id": user_id})
    
    if cloned_bot:
        return True
    
    return False

# -------------------------------------------------------------------
# NEW ADDED FUNCTIONS FOR GLOBAL BROADCAST FIX
# -------------------------------------------------------------------

async def get_served_chats_clone(bot_id):
    served_chats = []
    async for chat in chatsdbc.find({"bot_id": bot_id}):
        served_chats.append(chat)
    return served_chats

async def get_served_users_clone(bot_id):
    served_users = []
    async for user in usersdbc.find({"bot_id": bot_id}):
        served_users.append(user)
    return served_users


async def add_served_user_clone(user_id: int, bot_id: int):
    if not await usersdbc.find_one({"user_id": user_id, "bot_id": bot_id}):
        await usersdbc.insert_one({"user_id": user_id, "bot_id": bot_id})


async def add_served_chat_clone(chat_id: int, bot_id: int):
    if not await chatsdbc.find_one({"chat_id": chat_id, "bot_id": bot_id}):
        await chatsdbc.insert_one({"chat_id": chat_id, "bot_id": bot_id})
