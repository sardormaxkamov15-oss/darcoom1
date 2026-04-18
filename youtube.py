import asyncio
import os
from pytubefix import Search, YouTube

async def search_music(query: str):
    def _search():
        if "youtube.com" in query or "youtu.be" in query:
            try:
                yt = YouTube(query)
                return [{
                    "title": yt.title,
                    "uploader": yt.author,
                    "duration_string": f"{yt.length//60}:{yt.length%60:02d}" if yt.length else "0:00",
                    "url": yt.watch_url,
                    "id": yt.video_id
                }]
            except Exception as e:
                print("Direct url fetch err:", e)
                return []
        
        try:
            s = Search(query)
            videos = []
            for yt in s.videos[:5]:
                videos.append({
                    "title": yt.title,
                    "uploader": yt.author,
                    "duration_string": f"{yt.length//60}:{yt.length%60:02d}" if yt.length else "0:00",
                    "url": yt.watch_url,
                    "id": yt.video_id
                })
            return videos
        except Exception as e:
            print("Search err:", e)
            return []
            
    return await asyncio.to_thread(_search)

async def download_audio(url: str, title: str):
    safe_title = "".join([c for c in title if c.isalpha() or c.isdigit() or c==' ']).rstrip()
    if not safe_title:
        safe_title = "audio"
    output_path = f"temp_{safe_title}_{os.getpid()}.m4a"
    
    def _download():
        try:
            yt = YouTube(url)
            stream = yt.streams.get_audio_only()
            if stream:
                stream.download(filename=output_path)
                return True
        except Exception as e:
            print("Download err:", e)
        return False
        
    success = await asyncio.to_thread(_download)
    if success and os.path.exists(output_path):
        return output_path
    elif os.path.exists(output_path):
        os.unlink(output_path)
    return None
