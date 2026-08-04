import requests, re, json, urllib.parse

# Try multiple Douyin downloader APIs
video_id = '7660894739848136555'
share_url = 'https://www.douyin.com/video/' + video_id

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

print("=" * 60)
print(f"Trying to download video: {video_id}")
print("=" * 60)

# Method 1: Try douyin.wtf API
try:
    api_url = f"https://api.douyin.wtf/api?url={urllib.parse.quote(share_url)}&format=json"
    print(f"\n[Method 1] Trying: douyin.wtf API")
    r = requests.get(api_url, headers=headers, timeout=15)
    print(f"Status: {r.status_code}")
    if r.status_code == 200:
        data = r.json()
        print(json.dumps(data, ensure_ascii=False, indent=2)[:2000])
except Exception as e:
    print(f"Failed: {e}")

# Method 2: Try a different API
try:
    api_url2 = f"https://dy.qqlyx.com/api/?url={urllib.parse.quote(share_url)}"
    print(f"\n[Method 2] Trying: douyin qqlyx API")
    r2 = requests.get(api_url2, headers=headers, timeout=15)
    print(f"Status: {r2.status_code}")
    if r2.status_code == 200:
        print(r2.text[:2000])
except Exception as e:
    print(f"Failed: {e}")

# Method 3: Try another service
try:
    api_url3 = f"https://tikmate.cc/download?url={urllib.parse.quote(share_url)}"
    print(f"\n[Method 3] Trying: tikmate.cc")
    r3 = requests.get(api_url3, headers=headers, timeout=15)
    print(f"Status: {r3.status_code}")
    if r3.status_code == 200:
        print(r3.text[:2000])
except Exception as e:
    print(f"Failed: {e}")

# Method 4: Try ddys API
try:
    api_url4 = f"https://api.03du.cn/api/douyin?url={urllib.parse.quote(share_url)}"
    print(f"\n[Method 4] Trying: 03du API")
    r4 = requests.get(api_url4, headers=headers, timeout=15)
    print(f"Status: {r4.status_code}")
    if r4.status_code == 200:
        print(r4.text[:2000])
except Exception as e:
    print(f"Failed: {e}")

print("\n" + "=" * 60)
print("All methods attempted")
print("=" * 60)
