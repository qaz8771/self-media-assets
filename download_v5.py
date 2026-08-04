import requests, json, urllib.parse, re

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36',
}

share_url = 'https://www.douyin.com/video/7660894739848136555'

# Try vtool.pro with URL as query parameter
print("Method: vtool.pro query param approach")
try:
    url = f'https://vtool.pro/?url={urllib.parse.quote(share_url)}'
    r = requests.get(url, headers=headers, timeout=15)
    print(f'Status: {r.status_code}, Len: {len(r.text)}')
    
    # Find mp4 URLs
    vurls = re.findall(r'https?://[^"\\\'\s]+\.mp4[^"\\\'\s]*', r.text)
    print(f'MP4 URLs: {len(vurls)}')
    for v in vurls[:5]:
        print(f'  {v}')
    
    # Find any download links
    dlinks = re.findall(r'(?:download|video)[^=]*=[^"\'&]+', r.text, re.IGNORECASE)
    print(f'\nDownload links found: {len(dlinks)}')
    for d in dlinks[:5]:
        print(f'  {d}')
        
except Exception as e:
    print(f'Error: {e}')

print("\n" + "=" * 60)
print("Method: Try other known working download services")
print("=" * 60)

# Try douyinvideo (using a different domain)
services = [
    "https://dl.douyinvideo.top/",
    "https://dy.downloader.network/",
    "https://dy.downloady.org/",
]

for svc in services:
    try:
        r = requests.get(f"{svc}?url={urllib.parse.quote(share_url)}", headers=headers, timeout=15)
        print(f"{svc}: Status {r.status_code}")
        text_lower = r.text.lower()
        if '.mp4' in text_lower:
            vurls = re.findall(r'https?://[^"\\\'\s]+\.mp4[^"\\\'\s]*', r.text)
            print(f'  MP4 URLs: {len(vurls)}')
            for v in vurls[:3]:
                print(f'  {v[:200]}')
    except Exception as e:
        print(f"{svc}: Error - {e}")
