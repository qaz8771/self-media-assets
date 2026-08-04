"""
测试单条视频生成 + 下载
"""
import os, json, httpx, time
from pathlib import Path

API_KEY = 'sk-lE6MSvlhC5xqkiWIK2zwycbtwv1RqnuKkMCKxySNht9V2lK0'
OUTPUT_DIR = Path('C:/Users/lenovo/WorkBuddy/自媒体/生成视频')
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {'Authorization': f'Bearer {API_KEY}'}
BASE_URL = 'https://apihub.agnes-ai.com/v1'

# 先创建任务
print('📤 创建视频任务...')
resp = httpx.post(
    f'{BASE_URL}/videos',
    headers=HEADERS,
    json={
        'model': 'agnes-video-v2.0',
        'prompt': 'A cinematic establishing shot of a study room late at night. A wooden desk with a vintage desk lamp casting warm yellow light on a half-empty coffee cup. Cold blue moonlight streams through a window. Moody melancholic atmosphere.',
        'height': 1920,
        'width': 1080,
        'num_frames': 81,
        'frame_rate': 24,
        'negative_prompt': 'bright, cheerful, colorful, person face, text, watermark',
    },
    timeout=30
)

print(f'状态码: {resp.status_code}')
data = resp.json()
print(f'响应: {json.dumps(data, indent=2, ensure_ascii=False)[:600]}')

if resp.status_code != 200:
    exit()

task_id = data.get('task_id', data.get('id'))
print(f'\n✅ 任务ID: {task_id}')

# 轮询
print('\n🔄 轮询中 (每10秒)...')
for i in range(120):  # 最多等20分钟
    resp = httpx.get(
        f'{BASE_URL}/videos/{task_id}',
        headers=HEADERS,
        timeout=30
    )
    data = resp.json()
    status = data.get('status')
    progress = data.get('progress', 0)
    
    print(f'  [{i*10}s] {status} ({progress}%)', flush=True)
    
    if status == 'completed':
        print(f'\n✅ 生成完成!')
        # 打印完整的响应数据看字段名
        print(f'全部字段: {json.dumps(data, indent=2, ensure_ascii=False)[:1000]}')
        
        # 尝试各种可能的URL字段
        video_url = data.get('remixed_from_video_id') or data.get('video_url') or data.get('url') or data.get('download_url')
        print(f'\n📥 下载URL: {video_url}')
        
        if video_url:
            # 尝试下载
            save_path = OUTPUT_DIR / 'test_video.mp4'
            try:
                dl_resp = httpx.get(video_url, timeout=180, follow_redirects=True)
                print(f'下载响应码: {dl_resp.status_code}')
                if dl_resp.status_code == 200:
                    with open(save_path, 'wb') as f:
                        f.write(dl_resp.content)
                    size = len(dl_resp.content) / 1024 / 1024
                    print(f'✅ 保存成功: {save_path} ({size:.1f}MB)')
                else:
                    print(f'❌ 下载失败: {dl_resp.status_code} {dl_resp.text[:200]}')
            except Exception as e:
                print(f'❌ 下载异常: {e}')
        else:
            print('❌ 没有获取到视频URL')
        break
    
    elif status == 'failed':
        print(f'\n❌ 失败: {data.get("error", "unknown")}')
        break
    
    time.sleep(10)
