import glob
import os
import re
import subprocess
import sys

SCRIPT_TEXT = os.environ.get("SCRIPT_TEXT", "").strip()
VOICE_NAME = os.environ.get("VOICE_NAME", "MY_CLONED_VOICE").strip()
VOICE_RATE = (os.environ.get("VOICE_RATE", "").strip() or "+7%").split()[0]
VOICE_PITCH = (os.environ.get("VOICE_PITCH", "").strip() or "+2Hz").split()[0]

if not SCRIPT_TEXT and os.path.exists("script.txt"):
    with open("script.txt", "r", encoding="utf-8") as f:
        SCRIPT_TEXT = f.read().strip()

if not SCRIPT_TEXT:
    print("Error: Text khali xa! script.txt ma lekhnuhos wa box ma halnuhos.")
    sys.exit(1)

if VOICE_NAME == "MY_CLONED_VOICE":
    import torch
    import torchaudio as ta

    _orig_torch_load = torch.load
    def _cpu_torch_load(*args, **kwargs):
        if "map_location" not in kwargs:
            kwargs["map_location"] = torch.device("cpu")
        return _orig_torch_load(*args, **kwargs)
    torch.load = _cpu_torch_load

    from chatterbox.tts_turbo import ChatterboxTurboTTS

    ref_files = [f for f in glob.glob("my_voice.*") if not f.endswith(".txt")]
    if not ref_files:
        print("Error: 'my_voice.mp4' (wa .mp3 / .wav) file bhetiyena! Kripaya repo ma upload garnuhos.")
        sys.exit(1)

    ref_file = ref_files[0]
    print(f"Using saved reference voice: {ref_file}")

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", ref_file,
            "-vn", "-acodec", "pcm_s16le", "-ar", "24000", "-ac", "1",
            "-t", "15", "ref_clean.wav",
        ],
        check=True,
    )

    model = ChatterboxTurboTTS.from_pretrained(device="cpu", nano=True)
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", SCRIPT_TEXT) if s.strip()]
    audio_chunks = []
    pause = torch.zeros((1, int(model.sr * 0.15)))

    for idx, sent in enumerate(sentences, 1):
        print(f"Generating {idx}/{len(sentences)}: {sent[:50]}...")
        wav = model.generate(sent, audio_prompt_path="ref_clean.wav")
        if wav.dim() == 1:
            wav = wav.unsqueeze(0)
        audio_chunks.append(wav.cpu())
        if idx < len(sentences):
            audio_chunks.append(pause)

    full_wav = torch.cat(audio_chunks, dim=1)
    ta.save("raw_out.wav", full_wav, model.sr)

    try:
        pct = float(VOICE_RATE.replace("%", "").replace("+", ""))
        tempo = max(0.5, min(2.0, 1.0 + pct / 100.0))
    except ValueError:
        tempo = 1.0

    ffmpeg_cmd = ["ffmpeg", "-y", "-i", "raw_out.wav"]
    if abs(tempo - 1.0) > 0.01:
        ffmpeg_cmd.extend(["-filter:a", f"atempo={tempo:.2f}"])
    ffmpeg_cmd.extend(["-b:a", "192k", "voiceover.mp3"])
    subprocess.run(ffmpeg_cmd, check=True)
    print("Success! Tapai ko aafnai aawaj ma voiceover.mp3 tayar bhayo!")
else:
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
    print("Success! voiceover.mp3 ra subtitles.srt tayar bhayo!")
