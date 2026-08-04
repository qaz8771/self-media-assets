import httpx
import time
import os
import json

# Read API key from .env file
env_path = r"C:\Users\lenovo\.workbuddy\skills\agnes-video-v20\.env"
AGNES_API_KEY = ""
try:
    with open(env_path, "r") as f:
        for line in f:
            if line.startswith("AGNES_API_KEY="):
                AGNES_API_KEY = line.strip().split("=", 1)[1].strip()
                break
except:
    pass

if not AGNES_API_KEY:
    print("ERROR: API Key not found!")
    exit(1)

# 构建详细Prompt
prompt = """A 30-year-old elegant East Asian male (王哥/Dawang Ge) with short neat hairstyle, wearing a light blue casual shirt with rolled-up cuffs and dark trousers. Fixed medium close-up composition: from head to waist, vertical 9:16 aspect ratio (1152x768). Background is a warm minimal study room with Chinese tea set and bookshelf. Soft even professional photography studio lighting. Pure white no-shadow background. The man has a warm natural smile, scholarly and approachable aura.

Camera: completely fixed, no zoom, no pan, no tilt. The character must not drift or shift at all.

The video is approximately 18 seconds with these natural speech delivery movements:

Seconds 0-3: Starts with head slightly tilted to one side, warm gentle smile on face, shoulders relaxed. Hands naturally folded at waist level, right hand gently resting on left hand back. He slowly straightens his head upright and sits up very slightly as if transitioning from a casual greeting to a thoughtful question. Eyes stay on camera with steady warmth.

Seconds 3-6: Upper body leans forward barely 1 centimeter, conveying deep empathy and understanding. Expression shows genuine recognition. Eyes focus slightly more intensely. Hands remain quiet at waist level. Very natural breathing visible.

Seconds 6-10: Right hand lifts extremely slowly to chest level, palm facing slightly upward and outward in a gentle explanatory gesture. Head nods almost imperceptibly on key words. A very subtle half-smile appears briefly then fades - conveying wry understanding of the sad truth he describes. Hands slowly return to waist level.

Seconds 10-14: Body leans forward again slightly. Eyes become steadier and gaze more concentrated. Expression turns calm and resolute without losing the warm scholarly character. Right hand rises slowly to chest level, palm up, then pushes outward gently about 5 centimeters as if pushing away something unwanted. Hand then slowly returns.

Seconds 14-18: Head tilts extremely slightly left then back to center. Chin gives one tiny nod of affirmation. Warm gentle smile returns fully. Eyes stay locked on camera. Hands settle naturally folded at waist. Character returns to the opening pose - calm, warm, composed scholar ending with a peaceful knowing smile.

Overall movement philosophy: ALL motions must be extremely subtle, slow, smooth, and continuous. No sudden movements, no exaggerated gestures, no theatrical posing. This is a calm scholarly man delivering truth in a conversational manner, not a stage actor performing. Minimal head tilts, slight body shifts, gentle hand movements, soft facial micro-expressions only. Natural breathing throughout. Eye contact never breaks. Warm smile maintained with subtle variations matching emotional flow."""

negative_prompt = """deformed face, distorted hands, extra fingers, missing fingers, morphing body, drifting composition, camera movement, zoom in, zoom out, panning, shaking, blurry, low quality, cartoon, anime, drawing, illustration, 3D render, plastic skin, unnatural movement, exaggerated expression, waving arms, big gestures, dramatic acting, jumping, standing up, sitting down, walking, background changing, lighting changing"""

print("=" * 60)
print("Creating video generation task...")
print("=" * 60)

try:
    # Step 1: Create task
    create_headers = {
        "Authorization": f"Bearer {AGNES_API_KEY}",
        "Content-Type": "application/json"
    }
    
    create_data = {
        "model": "agnes-video-v2.0",
        "prompt": prompt,
        "negative_prompt": negative_prompt,
        "height": 768,
        "width": 1152,
        "num_frames": 441,  # 18s at 24fps = 432, but must be 8n+1 and <=441, so 441
        "frame_rate": 24,
    }
    
    print("Sending request to Agnes API...")
    create_resp = httpx.post(
        "https://apihub.agnes-ai.com/v1/videos",
        headers=create_headers,
        json=create_data,
        timeout=60
    )
    
    print(f"\nCreate Response Status: {create_resp.status_code}")
    create_json = create_resp.json()
    print(f"Create Response: {json.dumps(create_json, indent=2, ensure_ascii=False)[:500]}")
    
    task_id = create_json.get("task_id") or create_json.get("id")
    if not task_id:
        print("ERROR: No task_id received!")
        print(f"Full response: {create_json}")
        exit(1)
    
    print(f"\nTask created successfully!")
    print(f"Task ID: {task_id}")
    print(f"Status: {create_json.get('status')}")
    
    # Step 2: Poll for completion
    print("\n" + "=" * 60)
    print("Polling for video generation...")
    print("=" * 60)
    
    poll_url = f"https://apihub.agnes-ai.com/v1/videos/{task_id}"
    poll_headers = {
        "Authorization": f"Bearer {AGNES_API_KEY}"
    }
    
    max_attempts = 120  # 120 * 5s = 10 min max
    attempt = 0
    
    while attempt < max_attempts:
        attempt += 1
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
                print(f"\nTask ID: {task_id}")
                
                # Save results
                with open("video_result.txt", "w", encoding="utf-8") as f:
                    f.write(f"Task ID: {task_id}\n")
                    f.write(f"Video URL: {video_url}\n")
                
                exit(0)
            else:
                print("ERROR: No video URL in completed response!")
                print(f"Full response: {json.dumps(result_data, indent=2, ensure_ascii=False)}")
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
    
    print(f"\nTimeout reached after {max_attempts} attempts.")
    
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
