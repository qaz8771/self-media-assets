import httpx
import json
import time

AGNES_API_KEY = "sk-lE6MSvlhC5xqkiWIK2zwycbtwv1RqnuKkMCKxySNht9V2lK0"
TASK_ID = "task_ZXeCMtKl1WYJPmmndEEjCuqBs4uWm80H"

poll_url = f"https://apihub.agnes-ai.com/v1/videos/{TASK_ID}"
poll_headers = {"Authorization": f"Bearer {AGNES_API_KEY}"}

print(f"Checking task: {TASK_ID}")

for i in range(10):
    try:
        resp = httpx.get(poll_url, headers=poll_headers, timeout=30)
        data = resp.json()
        status = data.get("status", "unknown")
        progress = data.get("progress", "?")
        print(f"Check {i+1}: Status={status}, Progress={progress}%")
        
        if status == "completed":
            video_url = data.get("remixed_from_video_id", "No URL")
            print(f"\nDONE! Video URL: {video_url}")
            with open("video_result.txt", "w", encoding="utf-8") as f:
                f.write(f"Task ID: {TASK_ID}\n")
                f.write(f"Video URL: {video_url}\n")
            break
        elif status == "failed":
            print(f"FAILED: {data.get('error')}")
            break
        
        if status not in ["completed", "failed"]:
            time.sleep(10)
    except Exception as e:
        print(f"Error: {e}")
        time.sleep(10)
