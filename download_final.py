import requests, json, urllib.parse, re, time

share_url = 'https://www.douyin.com/video/7660894739848136555'
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    'Referer': 'https://greenvideo.cc/',
    'Origin': 'https://greenvideo.cc',
}

session = requests.Session()

# Method 1: Try greenvideo.cc API
print("=" * 60)
print("Method 1: greenvideo.cc API")
print("=" * 60)

# Try direct API call
try:
    api_url = "https://greenvideo.cc/api/v1/video/parse"
    data = {"url": share_url}
    r = session.post(api_url, json=data, headers={**headers, 'Content-Type': 'application/json'}, timeout=20)
    print(f"Status: {r.status_code}")
    print(f"Response: {r.text[:2000]}")
except Exception as e:
    print(f"JSON API failed: {e}")

# Try form submit
try:
    api_url2 = "https://greenvideo.cc/douyin"
    form_data = {"url": share_url}
    r2 = session.post(api_url2, data=form_data, headers=headers, timeout=20)
    print(f"\nForm submit status: {r2.status_code}")
    print(f"Response: {r2.text[:1000]}")
except Exception as e:
    print(f"Form submit failed: {e}")

# Method 2: Try kukutool.com
print("\n" + "=" * 60)
print("Method 2: kukutool.com")
print("=" * 60)

try:
    kuku_url = "https://dy.kukutool.com/api/parse"
    r3 = session.post(kuku_url, data={"url": share_url}, headers=headers, timeout=20)
    print(f"Status: {r3.status_code}")
    print(f"Response: {r3.text[:2000]}")
except Exception as e:
    print(f"kukutool failed: {e}")

# Method 3: Try vtool.pro
print("\n" + "=" * 60)
print("Method 3: vtool.pro")
print("=" * 60)

try:
    vtool_url = "https://vtool.pro/api/parse"
    r4 = session.post(vtool_url, data={"url": share_url}, headers=headers, timeout=20)
    print(f"Status: {r4.status_code}")
    print(f"Response: {r4.text[:2000]}")
except Exception as e:
    print(f"vtool failed: {e}")

# Method 4: Try snapdouyin.com
print("\n" + "=" * 60)
print("Method 4: snapdouyin.com")
print("=" * 60)

try:
    snap_url = "https://snapdouyin.com/api/parse"
    r5 = session.post(snap_url, data={"url": share_url}, headers=headers, timeout=20)
    print(f"Status: {r5.status_code}")
    print(f"Response: {r5.text[:2000]}")
except Exception as e:
    print(f"snapdouyin failed: {e}")

# Method 5: Try meixiaosan.com
print("\n" + "=" * 60)
print("Method 5: meixiaosan.com")
print("=" * 60)

try:
    meixiao_url = "https://www.meixiaosan.com/api/parse"
    r6 = session.post(meixiao_url, data={"url": share_url, "action": "parse"}, headers=headers, timeout=20)
    print(f"Status: {r6.status_code}")
    print(f"Response: {r6.text[:2000]}")
except Exception as e:
    print(f"meixiaosan failed: {e}")
