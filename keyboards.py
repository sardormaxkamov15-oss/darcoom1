from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def get_search_result_keyboard(video_id: str):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬇️ Download MP3", callback_data=f"dl_{video_id}")],
        [InlineKeyboardButton(text="❤️ Save to Album", callback_data=f"save_{video_id}")]
    ])

def get_album_keyboard(video_id: str):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬇️ Download MP3", callback_data=f"adl_{video_id}")],
        [InlineKeyboardButton(text="❌ Remove", callback_data=f"arm_{video_id}")]
    ])

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def get_main_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🔍 Qo'shiq qidirish")],
            [KeyboardButton(text="📂 Mening albomim"), KeyboardButton(text="ℹ️ Yordam")]
        ],
        resize_keyboard=True,
        input_field_placeholder="Tanlang..."
    )
