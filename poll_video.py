import httpx
import time
import json

AGNES_API_KEY = "sk-lE6MSvlhC5xqkiWIK2zwycbtwv1RqnuKkMCKxySNht9V2lK0"
TASK_ID = "task_ZXeCMtKl1WYJPmmndEEjCuqBs4uWm80H"

poll_url = f"https://apihub.agnes-ai.com/v1/videos/{TASK_ID}"
poll_headers = {
    "Authorization": f"Bearer {AGNES_API_KEY}"
}

print("=" * 60)
print("Polling for video...")
print("=" * 60)

max_attempts = 120
attempt = 0

while attempt < max_attempts:
    attempt += 1
    try:
        result_resp = httpx.get(poll_url, headers=poll_headers, timeout=30)
        result_data = result_resp.json()
        
        status = result_data.get("status", "unknown")
        progress = result_data.get("progress", "?")
        
        print(f"\nAttempt {attempt}/{max_attempts} | Status: {status} | Progress: {progress}%")
        
        if status == "completed":
            video_url = result_data.get("remixed_from_video_id")
            if video_url:
                print("\n" + "=" * 60)
                print("VIDEO GENERATED SUCCESSFULLY!")
                print("=" * 60)
                print(f"\nVideo URL: {video_url}")
                print(f"\nTask ID: {TASK_ID}")
                
                with open("video_result.txt", "w", encoding="utf-8") as f:
                    f.write(f"Task ID: {TASK_ID}\n")
                    f.write(f"Video URL: {video_url}\n")
                
                exit(0)
            else:
                print("ERROR: No video URL in completed response!")
                break
                
        elif status == "failed":
            error_msg = result_data.get("error", "Unknown error")
            print(f"\nFAILED: {error_msg}")
            print(f"Full response: {json.dumps(result_data, indent=2, ensure_ascii=False)[:500]}")
            break
            
        elif status in ["queued", "in_progress"]:
            print("(Continuing to wait...)")
            time.sleep(5)
        else:
            print(f"Unknown status: {status}")
            time.sleep(5)
    except Exception as e:
        print(f"\nRequest error (attempt {attempt}): {e}")
        print("Retrying in 5 seconds...")
        time.sleep(5)

print(f"\nTimeout reached after {max_attempts} attempts.")
