name: What-If Shorts Voice & Prompt Generator

on:
  workflow_dispatch:
    inputs:
      script:
        description: 'Yaha script lekhnuhos (khali chhode ma repo ko script.txt linxa)'
        required: false
        default: ''
      style:
        description: 'Visual Style chhannuhos'
        required: true
        default: 'Zack D. Films style hyper-realistic 3D medical/science CGI, dramatic lighting, macro detail'
        type: choice
        options:
          - 'Zack D. Films style hyper-realistic 3D medical/science CGI, dramatic lighting, macro detail'
          - 'National Geographic ultra-realistic wildlife & nature cinematography, 8k, golden hour'
          - 'Dark cinematic sci-fi realism, epic scale, Unreal Engine 5 photorealistic look'
      voice:
        description: 'English Voice chhannuhos'
        required: true
        default: 'en-US-AndrewNeural'
        type: choice
        options:
          - en-US-AndrewNeural
          - en-US-BrianNeural
          - en-US-AvaNeural
          - en-GB-RyanNeural

permissions:
  contents: read
  models: read

jobs:
  build-shorts-pack:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Setup Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: pip install edge-tts requests

      - name: Generate Voice, Subtitles & Scene Prompts
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          SCRIPT_TEXT: ${{ inputs.script }}
          VISUAL_STYLE: ${{ inputs.style }}
          VOICE_NAME: ${{ inputs.voice }}
        run: python generate_shorts.py

      - name: Upload Shorts Pack
        uses: actions/upload-artifact@v4
        with:
          name: youtube-shorts-pack
          path: |
            voiceover.mp3
            subtitles.srt
            prompts.md￼Enter
