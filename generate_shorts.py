import os
import re
import subprocess
import sys
import requests

SCRIPT_TEXT = os.environ.get("SCRIPT_TEXT", "").strip()
VISUAL_STYLE = os.environ.get("VISUAL_STYLE", "3D hyper-realistic educational animation")
VOICE_NAME = os.environ.get("VOICE_NAME", "en-US-AndrewNeural")
VOICE_RATE = (os.environ.get("VOICE_RATE", "").strip() or "+12%").split()[0]
VOICE_PITCH = (os.environ.get("VOICE_PITCH", "").strip() or "-3Hz").split()[0]
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()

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

prompts_md = ""

if GROQ_API_KEY:
    try:
        res = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {GROQ_API_KEY}",
            },
            json={
                "model": "openai/gpt-oss-120b",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Here is the script:\n\n{SCRIPT_TEXT}"},
                ],
                "temperature": 0.7,
            },
            timeout=60,
        )
        if res.status_code == 200 and res.text.strip():
            prompts_md = res.json()["choices"][0]["message"]["content"]
        else:
            print(f"Groq warning ({res.status_code}): {res.text[:200]}")
    except Exception as e:
        print(f"Groq error: {e}")

if not prompts_md and GEMINI_API_KEY:
    try:
        res = requests.post(
            "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent",
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": GEMINI_API_KEY,
            },
            json={
                "system_instruction": {"parts": [{"text": system_prompt}]},
                "contents": [
                    {"role": "user", "parts": [{"text": f"Here is the script:\n\n{SCRIPT_TEXT}"}]}
                ],
            },
            timeout=60,
        )
        if res.status_code == 200 and res.text.strip():
            prompts_md = res.json()["candidates"][0]["content"]["parts"][0]["text"]
        else:
            print(f"Gemini warning ({res.status_code}): {res.text[:200]}")
    except Exception as e:
        print(f"Gemini error: {e}")

if not prompts_md:
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", SCRIPT_TEXT) if s.strip()]
    lines = ["*(Note: AI API key narakheko le automatic scene template banaiyeko xa. Free GROQ_API_KEY wa GEMINI_API_KEY halda AI le ajha detailed prompt dinxa.)*\n"]
    t = 0
    for idx, sent in enumerate(sentences, 1):
        lines.append(f"### Scene {idx} ({t}s - {t+4}s)")
        lines.append(f"- **Narration:** {sent}")
        lines.append(
            f"- **Image/Video AI Prompt (9:16):** Vertical 9:16 cinematic shot illustrating: \"{sent}\" "
            f"in {VISUAL_STYLE}, dramatic volumetric lighting, extreme macro/wide depth of field, "
            f"photorealistic textures, 8k, no text, no watermark."
        )
        lines.append("- **SFX / Editing Tip:** Fast zoom-in + subtle whoosh transition + ambient sound.\n")
        t += 4
    prompts_md = "\n".join(lines)

with open("prompts.md", "w", encoding="utf-8") as f:
    f.write(f"# YouTube Shorts Production Pack\n\n## Original Script\n{SCRIPT_TEXT}\n\n---\n\n{prompts_md}\n")

with open("clean_script.txt", "w", encoding="utf-8") as f:
    f.write(SCRIPT_TEXT)

subprocess.run(
    [
        "edge-tts",
        "--voice", VOICE_NAME,
        f"--rate={VOICE_RATE}",
        f"--pitch={VOICE_PITCH}",
        "--volume=+5%",
        "--file", "clean_script.txt",
        "--write-media", "voiceover.mp3",
        "--write-subtitles", "subtitles.srt",
    ],
    check=True,
)

print(f"Success! Rate={VOICE_RATE}, Pitch={VOICE_PITCH} ma voiceover.mp3 tayar bhayo!")
