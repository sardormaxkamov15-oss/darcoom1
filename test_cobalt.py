import json
from urllib import request

url = "https://co.wuk.sh/api/json"
data = json.dumps({"url": "https://www.youtube.com/watch?v=0_wQc-6uAME", "isAudioOnly": True}).encode('utf-8')
headers = {
    "Accept": "application/json",
    "Content-Type": "application/json"
}

try:
    req = request.Request(url, data=data, headers=headers, method="POST")
    with request.urlopen(req) as response:
        print("Status:", response.status)
        print("Body:", response.read().decode('utf-8'))
except Exception as e:
    print("Error:", e)
