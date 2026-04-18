from pytubefix import YouTube

url = "https://www.youtube.com/watch?v=0_wQc-6uAME"

try:
    yt = YouTube(url)
    audio_stream = yt.streams.get_audio_only()
    print("Found stream:", audio_stream)
    audio_stream.download(filename="test_pytube.m4a")
    print("Download SUCCESS!")
except Exception as e:
    print("Download ERROR:", e)
