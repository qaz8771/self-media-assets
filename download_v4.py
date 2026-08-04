import requests, json, urllib.parse, re, time

share_url = 'https://www.douyin.com/video/7660894739848136555'
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/html, */*',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}

session = requests.Session()

# Method 1: vtool.pro 
print("=" * 60)
print("Method 1: vtool.pro")
print("=" * 60)

try:
    # First get the page to get any CSRF tokens
    r = session.get('https://vtool.pro/', headers=headers, timeout=15)
    print(f"Page loaded: {len(r.text)} chars")
    
    # Look for API endpoints
    endpoints = re.findall(r'(/api/[^"\' ]+)', r.text)
    print(f"API endpoints found: {endpoints}")
    
    # Try common API patterns
    for api_path in ['/api', '/api/parse', '/api/douyin', '/parse', '/api/v1/parse']:
        try:
            api_url = f"https://vtool.pro{api_path}"
            r2 = session.post(api_url, data={'url': share_url}, headers=headers, timeout=15)
            print(f"  {api_path}: Status {r2.status_code}, Content: {r2.text[:300]}")
        except Exception as e:
            print(f"  {api_path}: {e}")
except Exception as e:
    print(f"vtool error: {e}")

# Method 2: Try savefrom.net
print("\n" + "=" * 60)
print("Method 2: Try savefrom.net")
print("=" * 60)

try:
    sf_url = f"https://en.savefrom.net/19/download-from-douyin?url={urllib.parse.quote(share_url)}"
    r = requests.get(sf_url, headers=headers, timeout=15)
    print(f"Status: {r.status_code}")
    vurls = re.findall(r'https?://[^"\'\\]+\.mp4[^"\'\\]*', r.text)
    print(f"MP4 URLs: {len(vurls)}")
    for v in vurls[:3]:
        print(f"  {v}")
except Exception as e:
    print(f"savefrom error: {e}")

# Method 3: Try tikmate.app  
print("\n" + "=" * 60)
print("Method 3: tikmate.app")
print("=" * 60)

try:
    tik_url = "https://tikmate.app/download"
    r = session.post(tik_url, data={'url': share_url}, headers=headers, timeout=15)
    print(f"Status: {r.status_code}")
    print(f"Response: {r.text[:1000]}")
except Exception as e:
    print(f"tikmate error: {e}")

# Method 4: Try douyinvideo.com
print("\n" + "=" * 60)
print("Method 4: douyinvideo.com")
print("=" * 60)

try:
    douyin_url = "https://www.douyinvideo.com/"
    r = session.get(douyin_url, headers=headers, timeout=15)
    print(f"Page loaded: {len(r.text)} chars")
    
    # Try API
    r2 = session.post("https://www.douyinvideo.com/api/v1/parse", 
                       json={"url": share_url},
                       headers={**headers, 'Content-Type': 'application/json'}, 
                       timeout=15)
    print(f"API status: {r2.status_code}")
    print(f"Response: {r2.text[:1000]}")
except Exception as e:
    print(f"douyinvideo error: {e}")
