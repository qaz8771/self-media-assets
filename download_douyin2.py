import requests, json, urllib.parse, re

share_url = 'https://www.douyin.com/video/7660894739848136555'
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

print("=" * 60)
print("Method: Tapsave.net")
print("=" * 60)

# Try tapsave
try:
    tapsave_url = f"https://www.tapsave.net/zh/douyin/"
    r = requests.get(tapsave_url, headers=headers, timeout=15)
    print(f"Tapsave page: {r.status_code}")
    
    # Try submitting the URL
    session = requests.Session()
    r1 = session.get(tapsave_url, headers=headers, timeout=15)
    
    # Look for form action
    form_action = re.findall(r'<form[^>]*action=["\']([^"\']+)["\']', r1.text)
    print(f"Form actions: {form_action}")
    
    # Try post to the API
    r2 = session.post(
        "https://www.tapsave.net/zh/douyin/",
        data={"url": share_url},
        headers=headers,
        timeout=15
    )
    print(f"POST status: {r2.status_code}")
    
    # Check for video URLs in response
    video_urls = re.findall(r'https?://[^"\']+\.mp4[^"\']*', r2.text)
    print(f"Video URLs found: {len(video_urls)}")
    for v in video_urls[:3]:
        print(f"  {v[:200]}")
    
    # Save response for analysis
    with open('tapsave_response.html', 'w', encoding='utf-8') as f:
        f.write(r2.text)
    print("Response saved to tapsave_response.html")
    
except Exception as e:
    print(f"Tapsave failed: {e}")

print("\n" + "=" * 60)
print("Method: douyin.wtf hybrid video_data API")
print("=" * 60)

try:
    api_url = f"https://api.douyin.wtf/api/hybrid/video_data?url={urllib.parse.quote(share_url)}&minimal=false"
    print(f"API: {api_url}")
    r = requests.get(api_url, headers=headers, timeout=20)
    print(f"Status: {r.status_code}")
    print(f"Response: {r.text[:3000]}")
except Exception as e:
    print(f"douyin.wtf failed: {e}")

print("\n" + "=" * 60)
print("Method: Try to find video URL from saved page")
print("=" * 60)

# Read the HTML we saved earlier
try:
    with open('douyin_page.html', 'r', encoding='utf-8') as f:
        html = f.read()
    
    # Look for any URL patterns
    all_urls = re.findall(r'https?://[^"\'<> ]+', html)
    video_related = [u for u in all_urls if any(x in u.lower() for x in ['.mp4', 'video', 'media', 'aweme', 'douyin'])]
    print(f"Video-related URLs found: {len(video_related)}")
    for u in video_related[:10]:
        print(f"  {u[:200]}")
    
    # Look for any structured data
    scripts = re.findall(r'<script[^>]*>(.*?)</script>', html, re.DOTALL)
    print(f"\nTotal scripts: {len(scripts)}")
    for i, s in enumerate(scripts):
        if len(s) > 100 and any(x in s for x in ['video', 'aweme', 'play', 'mp4']):
            print(f"\nScript {i} ({len(s)} chars, contains video data):")
            print(s[:1000])
            
except Exception as e:
    print(f"Failed: {e}")
