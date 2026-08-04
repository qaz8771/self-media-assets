import requests, json, urllib.parse, re, time

share_url = 'https://www.douyin.com/video/7660894739848136555'
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    'Referer': 'https://www.douyin.com/',
}

# Method: Try a direct Douyin API with X-Bogus algorithm
# The newer approach is to get the video_id and use the Douyin API directly
print("=" * 60)
print("Method: Try direct Douyin API endpoints")
print("=" * 60)

# Get the item_ids from the share URL
# The item_id is 7660894739848136555  
item_id = "7660894739848136555"

# Try different Douyin API endpoints
api_endpoints = [
    f"https://www.douyin.com/aweme/v1/web/aweme/detail/?aweme_id={item_id}",
    f"https://www.douyin.com/aweme/v1/web/aweme/detail/?aweme_id={item_id}&version_code=190500&language=zh&app_name=aweme",
]

for api_url in api_endpoints:
    try:
        print(f"\nTrying: {api_url}")
        r = requests.get(api_url, headers=headers, timeout=15)
        print(f"Status: {r.status_code}")
        if r.status_code == 200:
            data = r.json()
            # Look for video URL in the response
            print(json.dumps(data, ensure_ascii=False, indent=2)[:3000])
            
            # Try to find video URLs
            text = json.dumps(data)
            vurls = re.findall(r'https?://[^"\'\\]+\.mp4[^"\'\\]*', text)
            print(f"\nMP4 URLs found: {len(vurls)}")
            for v in vurls[:3]:
                print(f"  {v}")
    except Exception as e:
        print(f"Failed: {e}")

print("\n" + "=" * 60)
print("Method: Try third-party downloader API")
print("=" * 60)

# Try rapidapi or other services
try:
    # Try savetiknowm API
    savetik = f"https://savetiknowm.com/api/ajaxSearch?url={urllib.parse.quote(share_url)}&lang=en"
    r = requests.post(savetik, headers={**headers, 'Content-Type': 'application/x-www-form-urlencoded'}, timeout=15)
    print(f"savetiknowm: {r.status_code}")
    print(r.text[:1000])
except Exception as e:
    print(f"savetiknowm failed: {e}")

# Try snaptik
try:
    snaptik = "https://snaptik.app/action-2025.php"
    r = requests.post(snaptik, data={"url": share_url, "lang": "en"}, headers=headers, timeout=15)
    print(f"\nsnaptik: {r.status_code}")
    print(r.text[:1000])
except Exception as e:
    print(f"snaptik failed: {e}")

print("\n" + "=" * 60)
print("Method: Try douyin video downloader services")
print("=" * 60)

# Try a few known downloader services
services = [
    f"https://tikmate.cc/download?url={urllib.parse.quote(share_url)}",
    f"https://ssstik.io/abc?url={urllib.parse.quote(share_url)}",
]

for s_url in services:
    try:
        r = requests.get(s_url, headers=headers, timeout=15)
        print(f"\n{s_url[:50]}: Status {r.status_code}")
        print(r.text[:500])
    except Exception as e:
        print(f"Failed: {e}")
