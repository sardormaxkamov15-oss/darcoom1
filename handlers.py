import os
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.filters import CommandStart, Command
from database import get_or_create_user, save_to_album, get_user_album, remove_from_album
from youtube import search_music, download_audio
from keyboards import get_search_result_keyboard, get_album_keyboard, get_main_keyboard

router = Router()

# Simple cache for search results
search_cache = {}

@router.message(CommandStart())
async def start_handler(message: Message):
    user = message.from_user
    await get_or_create_user(user.id, user.username, user.first_name)
    await message.answer("Salom qadrli foydalanuvchi! Quyidagi asosiy menyudan birini tanlang:", reply_markup=get_main_keyboard())

@router.message(Command("album"))
async def album_handler(message: Message):
    album = await get_user_album(message.from_user.id)
    if not album:
        return await message.answer("Sizning albomingiz bo'sh.")
    
    await message.answer("Sizning albomingiz:")
    for song in album:
        title = song.get("title", 'Noma\'lum')
        artist = song.get("artist", '')
        url = song.get("youtubeUrl", '')
        duration = song.get("duration", '')
        
        # We need an ID to pass in callback data. We can use youtube ID as identifier if possible,
        # or just extract the id from url.
        video_id = url.split("v=")[-1] if "v=" in url else url.split("/")[-1]
        
        # Cache for simple access
        search_cache[video_id] = song
        
        msg_text = f"🎵 {title}\n👤 {artist}\n⏱ {duration}"
        await message.answer(msg_text, reply_markup=get_album_keyboard(video_id))

@router.message(F.text)
async def text_handler(message: Message):
    query = message.text.strip()
    
    if query == "📂 Mening albomim":
        return await album_handler(message)
    elif query == "🔍 Qo'shiq qidirish":
        return await message.answer("Menga biror qo'shiqchi yoki musiqa nomini yozib yuboring (yoki YouTube xavolasini tashlang).")
    elif query == "ℹ️ Yordam":
        return await message.answer("Siz istalgan musiqani qidirishingiz yoki YouTube havolasini yuborib MP3 qilib olishingiz mumkin.")
    
    if "youtube.com" in query or "youtu.be" in query:
        msg = await message.answer("YouTube havolasi qabul qilindi, MP3 ga o'girilmoqda...")
        results = await search_music(query)
        if results and len(results) > 0:
            info = results[0]
            title = info.get('title', 'Audio')
            file_path = await download_audio(query, title)
            if file_path:
                try:
                    await message.answer_audio(
                        FSInputFile(file_path),
                        caption=f"🎵 {title}\n@DarcoomBot orqali yuklab olindi."
                    )
                    # Auto save YT direct links
                    await save_to_album(message.from_user.id, {
                        "title": title,
                        "artist": "Unknown",
                        "youtubeUrl": info.get('webpage_url', query),
                        "duration": info.get('duration_string', '')
                    })
                finally:
                    if os.path.exists(file_path):
                        os.unlink(file_path)
            else:
                await message.answer("Yuklashda xatolik yuz berdi.")
        else:
            await message.answer("Topilmadi.")
        return

    # Regular search
    msg = await message.answer(f"\"{query}\" bo'yicha qidirilmoqda...")
    results = await search_music(query)
    
    if not results:
        return await message.answer("Hech narsa topilmadi :(")
    
    top_results = results[:5]
    for result in top_results:
        title = result.get('title', 'Unknown')
        artist = result.get('uploader', 'Unknown')
        duration = result.get('duration_string', '')
        url = result.get('url') or result.get('webpage_url')
        video_id = result.get('id')
        
        song_data = {
            "title": title,
            "artist": artist,
            "youtubeUrl": url or f"https://youtube.com/watch?v={video_id}",
            "duration": duration
        }
        search_cache[video_id] = song_data
        
        # Auto-save immediately upon parsing search results
        await save_to_album(message.from_user.id, song_data)
        
        await message.answer(
            f"🎵 {title}\n👤 {artist}\n⏱ {duration}",
            reply_markup=get_search_result_keyboard(video_id)
        )

@router.callback_query(F.data.startswith("dl_"))
async def dl_callback(callback: CallbackQuery):
    video_id = callback.data.split("_")[1]
    song = search_cache.get(video_id)
    
    if not song:
        return await callback.answer("Kesh xatosi. Iltimos, qaytadan qidirib ko'ring.", show_alert=True)
    
    await callback.answer("Yuklanmoqda...")
    msg = await callback.message.answer(f"{song['title']} MP3 ga o'girilmoqda...")
    
    file_path = await download_audio(song["youtubeUrl"], song["title"])
    if file_path:
        try:
            await callback.message.answer_audio(
                FSInputFile(file_path),
                caption=f"🎵 {song['title']}\n@DarcoomBot orqali yuklab olindi."
            )
            # Auto save
            await save_to_album(callback.from_user.id, song)
        finally:
            if os.path.exists(file_path):
                os.unlink(file_path)
        await msg.delete()
    else:
        await callback.message.answer("Yuklashda xatolik yuz berdi.")

@router.callback_query(F.data.startswith("save_"))
async def save_callback(callback: CallbackQuery):
    video_id = callback.data.split("_")[1]
    song = search_cache.get(video_id)
    if not song:
        return await callback.answer("Kesh xatosi.", show_alert=True)
    
    success = await save_to_album(callback.from_user.id, song)
    if success:
        await callback.answer("Albomga saqlandi!", show_alert=True)
    else:
        await callback.answer("Allaqachon saqlangan!", show_alert=True)

@router.callback_query(F.data.startswith("adl_"))
async def adl_callback(callback: CallbackQuery):
    video_id = callback.data.split("_")[1]
    song = search_cache.get(video_id)
    if not song:
        return await callback.answer("Topilmadi.", show_alert=True)
    
    await callback.answer("Yuklanmoqda...")
    file_path = await download_audio(song["youtubeUrl"], song["title"])
    if file_path:
        try:
            await callback.message.answer_audio(
                FSInputFile(file_path),
                caption=f"🎵 {song['title']}"
            )
        finally:
            if os.path.exists(file_path):
                os.unlink(file_path)

@router.callback_query(F.data.startswith("arm_"))
async def arm_callback(callback: CallbackQuery):
    video_id = callback.data.split("_")[1]
    song = search_cache.get(video_id)
    url_to_remove = song["youtubeUrl"] if song else f"https://youtube.com/watch?v={video_id}"
    
    await remove_from_album(callback.from_user.id, url_to_remove)
    await callback.answer("O'chirildi!", show_alert=True)
    try:
        await callback.message.delete()
    except:
        pass
