import os
import json
from datetime import datetime

DB_FILE = "db.json"
db_data = {"users": []}

def load_db():
    global db_data
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                db_data = json.load(f)
        except Exception as e:
            print("[OK] Error loading db.json, creating a new one")
            db_data = {"users": []}
    else:
        db_data = {"users": []}

def save_db():
    try:
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump(db_data, f, indent=4)
    except Exception as e:
        print("Error saving DB")

async def connect_db():
    load_db()
    print("[OK] Local Database JSON connected successfully")

async def get_or_create_user(telegram_id: int, username: str, first_name: str):
    for u in db_data["users"]:
        if u["telegramId"] == telegram_id:
            return u
            
    user = {
        "telegramId": telegram_id,
        "username": username,
        "firstName": first_name,
        "album": [],
        "joinedAt": datetime.utcnow().isoformat()
    }
    db_data["users"].append(user)
    save_db()
    return user

async def save_to_album(telegram_id: int, song_data: dict):
    user = await get_or_create_user(telegram_id, "", "")
    # Check if already saved
    for song in user.get("album", []):
        if song["youtubeUrl"] == song_data["youtubeUrl"]:
            return False # Already exists
            
    if "album" not in user:
        user["album"] = []
        
    user["album"].append(song_data)
    save_db()
    return True

async def get_user_album(telegram_id: int):
    for u in db_data["users"]:
        if u["telegramId"] == telegram_id:
            return u.get("album", [])
    return []

async def remove_from_album(telegram_id: int, youtube_url: str):
    for u in db_data["users"]:
        if u["telegramId"] == telegram_id:
            if "album" in u:
                u["album"] = [s for s in u["album"] if s["youtubeUrl"] != youtube_url]
                save_db()
                return
