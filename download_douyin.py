import requests, re, json

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Referer': 'https://www.douyin.com/',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}
url = 'https://www.douyin.com/video/7660894739848136555'
r = requests.get(url, headers=headers, timeout=30)
print(f'Page length: {len(r.text)}')
print(f'Status: {r.status_code}')

# Save the HTML for analysis
with open('douyin_page.html', 'w', encoding='utf-8') as f:
    f.write(r.text)

# Look for video URLs
video_urls = re.findall(r'https?://[^"\']+\.mp4[^"\']*', r.text)
print(f'Found {len(video_urls)} mp4 URLs')
for i, v in enumerate(video_urls[:5]):
    print(f'{i}: {v[:200]}')

# Look for m3u8
m3u8_urls = re.findall(r'https?://[^"\']+\.m3u8[^"\']*', r.text)
print(f'Found {len(m3u8_urls)} m3u8 URLs')
for i, v in enumerate(m3u8_urls[:5]):
    print(f'{i}: {v[:200]}')

# Look for various JSON data patterns
json_patterns = [
    (r'window\.__INITIAL_STATE__\s*=\s*({.*?});', '__INITIAL_STATE__'),
    (r'<script[^>]*id="__NEXT_DATA__"[^>]*>(.*?)</script>', '__NEXT_DATA__'),
    (r'<script[^>]*>window\._SSR_HYDRATED_DATA\s*=\s*({.*?})</script>', '_SSR_HYDRATED_DATA'),
]
for pat, name in json_patterns:
    matches = re.findall(pat, r.text, re.DOTALL)
    print(f'{name}: {len(matches)} matches')

# Search for video data patterns
patterns = r'video[Ii][Dd]|[Vv]ideo[Uu]rl|play_addr|video_url|download_url|uri[^"]*'
key_matches = re.findall(r'("[^"]*(?:' + patterns + r')[^"]*")', r.text)
print(f'\nVideo-related keys found: {len(key_matches)}')
for m in key_matches[:20]:
    print(f'  {m[:150]}')

# Search for "prompt" in the page
prompt_matches = re.findall(r'[Pp]rompt[^}]*', r.text[:50000])
print(f'\nPrompt references: {len(prompt_matches)}')
for m in prompt_matches[:5]:
    print(f'  {m[:200]}')
