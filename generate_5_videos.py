"""
生成5条视频 - 响应式等待API速率限制
API限制: 1次请求/分钟
"""

import os, json, httpx, time
from pathlib import Path

API_KEY = 'sk-lE6MSvlhC5xqkiWIK2zwycbtwv1RqnuKkMCKxySNht9V2lK0'
OUTPUT_DIR = Path('C:/Users/lenovo/WorkBuddy/自媒体/生成视频')

HEADERS = {'Authorization': f'Bearer {API_KEY}'}
BASE_URL = 'https://apihub.agnes-ai.com/v1'

# 5段视频配置 - 按用户要求2分钟间隔
VIDEOS = [
    {
        'name': '01_被掏空',
        'prompt': """A cinematic establishing shot of a study room late at night. A wooden desk with a vintage desk lamp casting warm yellow light on a half-empty coffee cup. Cold blue moonlight streams through a window on the right, creating dramatic color contrast between warm amber and cool blue. The coffee cup has no steam rising, it has gone cold. A hand enters the frame and gently sets down the cup, fingers lingering on the ceramic rim. The surrounding room is dark, approximately 60 percent of the frame in shadow. Slow smooth camera push from medium shot to close-up of the cup. Moody melancholic atmosphere. Film grain cinematic look. High contrast side lighting.""",
        'num_frames': 121,
        'frame_rate': 24,
        'negative': 'bright, cheerful, colorful, person face, cartoon, animation, text, watermark, logo'
    },
    {
        'name': '02_索取',
        'prompt': """A cinematic shot of a wooden desk with an open notebook and a pen resting on paper. Strong overhead side lighting creating sharp dramatic shadows across the desk surface. A hand enters from the right side of frame, fingers tap twice on the wood surface with an impatient rhythm, then the palm slowly opens flat and remains motionless. The open palm symbolizes taking and demanding. A window in the background shows fading evening light with shadows lengthening. Dark tense atmosphere. High contrast film noir style lighting. Slow subtle camera movement during the hand gesture. Moody uneasy feeling.""",
        'num_frames': 121,
        'frame_rate': 24,
        'negative': 'bright, happy, person face, cartoon, text, watermark, logo, oversaturated'
    },
    {
        'name': '03_嫉妒',
        'prompt': """A cinematic shot from behind a figure standing in front of a tall bookshelf in a dim study. The figure is seen from shoulders up, back to camera, face not visible. A floor lamp behind the figure casts a long menacing shadow onto the bookshelf wall. The shadow slowly grows and expands, gradually covering the books on the shelf like a dark stain spreading. The light source trembles slightly making the shadow waver. Bookshelf filled with books barely visible in dim light. Suspenseful uncomfortable atmosphere. Strong silhouette lighting with dark cinematic tones. Slow push-in on the growing shadow. Film noir aesthetic.""",
        'num_frames': 121,
        'frame_rate': 24,
        'negative': 'person face, bright, happy, cartoon, text, watermark, logo, colorful'
    },
    {
        'name': '04_不被珍惜',
        'prompt': """An extreme close-up of a book lying open on a wooden desk under a single desk lamp. A hand enters frame, fingers gently turning a page in slow motion. Then suddenly the hand slams the book shut with a quick violent motion. The desk lamp flickers briefly as if reacting. After the slam the hand pulls away and the frame holds on the closed book cover in complete stillness. Dark heavy atmosphere. Almost monochromatic color grading with deep shadows. Sharp contrast between the slow page turn and the abrupt slam. No background light except the single lamp. Heavy oppressive mood.""",
        'num_frames': 121,
        'frame_rate': 24,
        'negative': 'person face, bright, colorful, cartoon, text, watermark, logo'
    },
    {
        'name': '05_自保',
        'prompt': """A cinematic shot of a study room at dawn. A figure stands in front of a large window seen from behind, face not visible. The room is still in cool blue twilight shadows. A hand reaches up and slowly pulls open the curtain. Golden morning sunlight floods into the room, the light gradually warming from cool blue to golden amber. The light hits the desk illuminating the coffee cup now bathed in warm morning light. Camera slowly pulls backward as the room fills with light, shadows receding. Hopeful peaceful atmosphere. Beautiful volumetric light beams through the window. Color transitions from cool blue to warm golden over the duration. Cinematic emotional uplifting.""",
        'num_frames': 161,
        'frame_rate': 24,
        'negative': 'person face, cartoon, text, watermark, logo, oversaturated, artificial'
    }
]


def api_call(method, path, json_data=None, timeout=30):
    """带速率限制的API调用"""
    try:
        if method == 'POST':
            resp = httpx.post(f'{BASE_URL}{path}', headers=HEADERS, json=json_data, timeout=timeout)
        else:
            resp = httpx.get(f'{BASE_URL}{path}', headers=HEADERS, timeout=timeout)
        
        if resp.status_code == 429:
            print(f'  ⏳ 触发速率限制, 等待70秒...')
            time.sleep(70)
            return api_call(method, path, json_data, timeout)
        
        return resp
    except Exception as e:
        print(f'  ⚠️ 请求异常: {e}, 等待30秒重试...')
        time.sleep(30)
        return api_call(method, path, json_data, timeout)


def download_video(url, save_path):
    """下载视频到本地"""
    try:
        resp = httpx.get(url, timeout=180, follow_redirects=True)
        if resp.status_code == 200:
            with open(save_path, 'wb') as f:
                f.write(resp.content)
            size_mb = len(resp.content) / (1024 * 1024)
            print(f'    💾 已保存: {save_path.name} ({size_mb:.1f}MB)')
            return True
        else:
            print(f'    ❌ 下载失败: HTTP {resp.status_code}')
            return False
    except Exception as e:
        print(f'    ❌ 下载异常: {e}')
        return False


def poll_task(task_id, video_name, max_wait=600):
    """轮询单个视频任务直到完成"""
    start = time.time()
    dots = ['|', '/', '—', '\\\\']
    idx = 0
    
    while time.time() - start < max_wait:
        resp = api_call('GET', f'/videos/{task_id}')
        
        if resp.status_code != 200:
            time.sleep(10)
            continue
        
        data = resp.json()
        status = data.get('status', 'unknown')
        progress = data.get('progress', 0)
        elapsed = int(time.time() - start)
        
        print(f'\r    {dots[idx%4]} [{elapsed}s] {status} ({progress}%)', end='', flush=True)
        idx += 1
        
        if status == 'completed':
            video_url = data.get('remixed_from_video_id', '')
            print(f'\n    ✅ 生成完成! 耗时{elapsed}s')
            return video_url
        elif status == 'failed':
            print(f'\n    ❌ 失败: {data.get("error", "unknown")}')
            return None
        
        time.sleep(8)  # 轮询间隔
    
    print(f'\n    ⏰ 超时')
    return None


def main():
    print('=' * 60)
    print('  🎬 生成5段口播配画面视频')
    print(f'  输出: {OUTPUT_DIR}')
    print(f'  规格: 9:16竖屏, 电影级光线, 色调统一')
    print('=' * 60)
    
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    results = []
    
    for i, v in enumerate(VIDEOS):
        print(f'\n─── [{i+1}/5] {v["name"]} ───')
        
        # Step 1: 创建任务
        print(f'  📤 创建任务...')
        payload = {
            'model': 'agnes-video-v2.0',
            'prompt': v['prompt'].strip(),
            'height': 1920,
            'width': 1080,
            'num_frames': v['num_frames'],
            'frame_rate': v['frame_rate'],
            'negative_prompt': v['negative'],
        }
        
        resp = api_call('POST', '/videos', payload)
        
        if resp.status_code != 200:
            print(f'  ❌ 创建失败: {resp.status_code} {resp.text[:200]}')
            continue
        
        data = resp.json()
        task_id = data.get('task_id', data.get('id'))
        print(f'  ✅ 任务: {task_id[:20]}...')
        print(f'     分辨率: {data.get("size")}, 预计: {data.get("seconds")}s')
        
        # Step 2: 轮询结果
        print(f'  🔄 生成中...')
        video_url = poll_task(task_id, v['name'])
        
        if not video_url:
            print(f'  ⚠️ 跳过 {v["name"]}')
            continue
        
        # Step 3: 下载
        save_path = OUTPUT_DIR / f'{v["name"]}.mp4'
        if download_video(video_url, save_path):
            results.append({'name': v['name'], 'path': str(save_path)})
        
        # Step 4: 2分钟间隔（用户要求）
        if i < len(VIDEOS) - 1:
            remaining = 120
            print(f'\n  ⏳ 等待2分钟间隔 ({remaining}s)...')
            while remaining > 0:
                print(f'\r    ⏱ {remaining}s', end='', flush=True)
                time.sleep(10)
                remaining -= 10
            print()
    
    # 结果汇总
    print('\n\n' + '=' * 60)
    print('  📋 最终结果')
    print('=' * 60)
    if results:
        for r in results:
            print(f'  ✅ {r["name"]}: {r["path"]}')
        print(f'\n  🎬 成功 {len(results)}/{len(VIDEOS)} 条')
    else:
        print('  ❌ 全部失败')


if __name__ == '__main__':
    main()
