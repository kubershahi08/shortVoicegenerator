import os
import subprocess
import sys
import requests

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")
SCRIPT_TEXT = os.environ.get("SCRIPT_TEXT", "").strip()
VISUAL_STYLE = os.environ.get("VISUAL_STYLE", "3D hyper-realistic educational animation")
VOICE_NAME = os.environ.get("VOICE_NAME", "en-US-AndrewNeural")

if not SCRIPT_TEXT and os.path.exists("script.txt"):
    with open("script.txt", "r", encoding="utf-8") as f:
        SCRIPT_TEXT = f.read().strip()

if not SCRIPT_TEXT:
    print("Error: Script khali xa! script.txt ma lekhnuhos wa input dinuhos.")
    sys.exit(1)

system_prompt = f"""You are a viral YouTube Shorts director (like Zack D. Films & National Geographic).
Break the user's script into fast-paced 3-to-5 second visual scenes for a 9:16 vertical Short.
Visual Style: {VISUAL_STYLE}

For EACH scene, output in clean Markdown:
- **Scene # (Time approx)**
- **Narration line:** (exact words from script)
- **Image/Video AI Prompt (9:16):** (Ultra-detailed, cinematic lighting, camera angle, realistic texture, NO text/watermarks inside image, vertical 9:16 aspect ratio)
- **SFX / Editing Tip:** (e.g., camera zoom-in, whoosh sound, deep bass drop)
"""

response = requests.post(
    "https://models.github.ai/inference/chat/completions",
    headers={
        "Content-Type": "application/json",
        "Authorization": f"Bearer {GITHUB_TOKEN}",
    },
    json={
        "model": "openai/gpt-4o-mini",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Here is the script:\n\n{SCRIPT_TEXT}"}
        ],
        "temperature": 0.7,
    },
    timeout=60,
)

if response.status_code != 200:
    print(f"GitHub Models API Error ({response.status_code}): {response.text}")
    sys.exit(1)

prompts_md = response.json()["choices"][0]["message"]["content"]

with open("prompts.md", "w", encoding="utf-8") as f:
    f.write(f"# YouTube Shorts Production Pack\n\n## Original Script\n{SCRIPT_TEXT}\n\n---\n\n{prompts_md}\n")

with open("clean_script.txt", "w", encoding="utf-8") as f:
    f.write(SCRIPT_TEXT)

subprocess.run([
    "edge-tts",
    "--voice", VOICE_NAME,
    "--rate=+5%",
    "--file", "clean_script.txt",
    "--write-media", "voiceover.mp3",
    "--write-subtitles", "subtitles.srt"
], check=True)

print("Success! voiceover.mp3, subtitles.srt, ra prompts.md tayar bhayo!")
