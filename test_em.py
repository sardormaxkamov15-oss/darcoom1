import yt_dlp
import os

url = "https://www.youtube.com/watch?v=0_wQc-6uAME"
clients = ['android_vr', 'tv', 'ios', 'web_creator', 'web_safari']

for client in clients:
    print(f"Testing client: {client}")
    output_path = f"temp_{client}_{os.getpid()}"
    ydl_opts = {
        'format': 'm4a/bestaudio/best',
        'outtmpl': f"{output_path}.%(ext)s",
        'extractor_args': {'youtube': {'client': [client]}},
        'quiet': True,
        'no_warnings': True
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        print(f"SUCCESS with {client}!")
        break
    except Exception as e:
        print(f"FAILED with {client}: {type(e).__name__}")
