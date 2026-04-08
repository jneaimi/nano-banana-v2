# nano-banana-v2

Full Google AI media toolkit — generate images, videos, speech, music, and analyze media from the command line.

## Setup

```bash
# Install dependencies (requires uv)
uv sync

# Set your API key
export GOOGLE_API_KEY="your-key-here"

# Run
uv run nano-banana --help
```

## Commands

- [`image`](#image) — Generate/edit images (Gemini Native + Imagen 4)
- [`video`](#video) — Generate videos (Veo 3.1 / 3.0 / 2.0)
- [`tts`](#tts) — Text-to-speech (Gemini TTS, 30 voices, 100+ languages)
- [`music`](#music) — Generate music (Lyria 3)
- [`analyze`](#analyze) — Analyze images, videos, and audio (Gemini)

---

## image

Generate or edit images using Gemini Native (Nano Banana) or Imagen 4.

```bash
# Basic generation
nano-banana image "A sunset over Dubai marina"

# With options
nano-banana image "A coffee cup on marble" --aspect 16:9 --size 2K -o output.png

# Use Imagen 4 (cheapest)
nano-banana image "Photorealistic espresso" -m imagen-4.0-fast-generate-001 -n 4

# Edit an existing image (Gemini only — no mask needed)
nano-banana image "Make the car blue" --input-image car.jpg
nano-banana image "Remove the person in the background" --input-image photo.jpg
nano-banana image "Change hair to blonde" --input-image portrait.jpg
nano-banana image "Enhance the lighting and colors" --input-image dark-photo.jpg

# List all models
nano-banana image --list-models
```

### Parameters

| Flag | Default | Description |
|------|---------|-------------|
| `-m, --model` | `gemini-2.5-flash-image` | Model to use |
| `-a, --aspect` | `1:1` | Aspect ratio |
| `-s, --size` | `1K` | Image size: `512`, `1K`, `2K`, `4K` |
| `-n, --number` | `1` | Number of images (1-4) |
| `-f, --format` | `png` | Output format: `png`, `jpeg` |
| `-q, --quality` | `90` | JPEG compression quality (1-100) |
| `--person` | — | Person policy: `dont_allow`, `allow_adult`, `allow_all` |
| `--safety` | — | Safety filter level (Imagen only) |
| `--include-text` | off | Include text caption with image (Gemini only) |
| `--input-image` | — | Input image for editing (Gemini only) |
| `-o, --output` | auto | Output file path |
| `--list-models` | — | List available models and exit |

### Models

| Model | Type | Status | Max Res | Price |
|-------|------|--------|---------|-------|
| `gemini-2.5-flash-image` | Gemini Native | GA | 2K | $0.039/img |
| `gemini-3.1-flash-image-preview` | Gemini Native | Preview | 4K | $0.045-$0.151/img |
| `gemini-3-pro-image-preview` | Gemini Native | Preview | 4K | $0.134/img |
| `imagen-4.0-fast-generate-001` | Imagen 4 | GA (deprecated Jun 2026) | 1K | $0.02/img |
| `imagen-4.0-generate-001` | Imagen 4 | GA (deprecated Jun 2026) | 2K | $0.04/img |
| `imagen-4.0-ultra-generate-001` | Imagen 4 | GA (deprecated Jun 2026) | 2K | $0.06/img |

### Gemini Aspect Ratios

`1:1`, `2:3`, `3:2`, `3:4`, `4:3`, `4:5`, `5:4`, `9:16`, `16:9`, `21:9`

### Imagen Aspect Ratios

`1:1`, `3:4`, `4:3`, `9:16`, `16:9`

---

## video

Generate videos using Veo. Supports text-to-video, image-to-video, frame interpolation, and reference images.

```bash
# Basic generation
nano-banana video "A drone shot of Abu Dhabi at sunset"

# High quality
nano-banana video "A cinematic ocean wave" -m veo-3.1-generate-preview -r 1080p -d 8

# Budget generation
nano-banana video "A cat playing" -m veo-3.1-lite-generate-preview -d 4

# Image-to-video (animate a photo)
nano-banana video "The flower blooms slowly" --input-image flower.jpg

# Frame interpolation (start + end frame, Veo 3.1 only)
nano-banana video "Day transitions to night" --input-image day.jpg --last-frame night.jpg

# With reference images for consistency (Veo 3.1 only)
nano-banana video "The woman walks along the beach" --ref-image character.jpg --ref-image dress.jpg

# Reproducible output
nano-banana video "A sunset" --seed 42

# List all models
nano-banana video --list-models
```

### Parameters

| Flag | Default | Description |
|------|---------|-------------|
| `-m, --model` | `veo-3.1-fast-generate-preview` | Veo model to use |
| `-a, --aspect` | `16:9` | Aspect ratio: `16:9`, `9:16` |
| `-d, --duration` | `8` | Duration: `4`, `6`, `8` seconds |
| `-r, --resolution` | `720p` | Resolution: `720p`, `1080p`, `4k` |
| `-n, --number` | `1` | Number of videos (1-4) |
| `--person` | — | Person policy: `dont_allow`, `allow_adult`, `allow_all` |
| `--negative` | — | Negative prompt (what to exclude) |
| `--seed` | — | RNG seed for reproducibility |
| `--input-image` | — | Starting frame for image-to-video |
| `--last-frame` | — | End frame for interpolation (Veo 3.1) |
| `--ref-image` | — | Reference image (repeatable, max 3, Veo 3.1) |
| `-o, --output` | auto | Output file path |
| `--timeout` | `600` | Max wait time in seconds |
| `--list-models` | — | List available models and exit |

### Models

| Model | Audio | Extension | Ref Images | Price/sec |
|-------|-------|-----------|------------|-----------|
| `veo-3.1-generate-preview` | Yes (rich) | Yes | Up to 3 | $0.40 |
| `veo-3.1-fast-generate-preview` | Yes | Yes | Up to 3 | $0.10-$0.30 |
| `veo-3.1-lite-generate-preview` | Yes (preview) | Yes | Up to 3 | $0.05-$0.08 |
| `veo-3.0-generate-001` | Yes | No | No | $0.40 |
| `veo-3.0-fast-generate-001` | Yes | No | No | $0.15 |
| `veo-2.0-generate-001` | No | No | No | $0.35 |

---

## tts

Generate speech from text using Gemini TTS. 30 voices, 100+ languages including Arabic.

```bash
# Basic speech
nano-banana tts "Hello, welcome to nano-banana"

# Choose a voice
nano-banana tts "Breaking news today" --voice Charon

# Arabic speech
nano-banana tts "مرحبا بكم في نانو بنانا" --lang ar --voice Sulafat

# With style control
nano-banana tts "This is very important" --style "speak slowly and dramatically"

# Save to specific file
nano-banana tts "Test audio" -o ~/Downloads/speech.wav

# List all 30 voices
nano-banana tts --list-voices
```

### Parameters

| Flag | Default | Description |
|------|---------|-------------|
| `-m, --model` | `gemini-2.5-flash-preview-tts` | TTS model |
| `-v, --voice` | `Kore` | Voice name (30 options) |
| `-l, --lang` | auto | Language code (e.g., `en`, `ar`, `es`) |
| `--style` | — | Style instruction (natural language) |
| `--multi-speaker/--single` | single | Multi-speaker mode |
| `-o, --output` | auto | Output WAV file path |
| `--list-voices` | — | List available voices and exit |

### Models

| Model | Price (input) | Price (audio output) |
|-------|--------------|---------------------|
| `gemini-2.5-flash-preview-tts` | $0.50/1M tokens | $10.00/1M tokens |
| `gemini-2.5-pro-preview-tts` | $1.00/1M tokens | $20.00/1M tokens |

---

## music

Generate music using Lyria 3. Returns MP3 audio with a descriptive caption.

```bash
# Generate a clip
nano-banana music "Upbeat jazz with piano and saxophone"

# Full track
nano-banana music "Cinematic orchestral theme" -m lyria-3-pro-preview

# Short clip
nano-banana music "Arabic oud melody, traditional" -d 15

# List models
nano-banana music --list-models
```

### Parameters

| Flag | Default | Description |
|------|---------|-------------|
| `-m, --model` | `lyria-3-clip-preview` | Lyria model |
| `-d, --duration` | `30` | Duration in seconds |
| `-o, --output` | auto | Output file path |
| `--list-models` | — | List available models and exit |

### Models

| Model | Output | Price |
|-------|--------|-------|
| `lyria-3-clip-preview` | Up to 30s clips/loops | ~$0.06/30s |
| `lyria-3-pro-preview` | Full-length tracks | ~$0.08/track |

---

## analyze

Analyze images, videos, or audio using Gemini multimodal understanding.

```bash
# Describe an image
nano-banana analyze image photo.jpg "What objects are in this image?"

# Auto-detect file type
nano-banana analyze auto document.png "Extract the text"

# Summarize a video
nano-banana analyze video clip.mp4 "Summarize what happens in this video"

# Transcribe audio
nano-banana analyze audio recording.mp3 "Transcribe this audio"

# Get structured JSON output
nano-banana analyze image chart.png "Extract the data from this chart" --json

# Use a more capable model
nano-banana analyze auto photo.jpg "Detailed analysis" -m gemini-2.5-pro
```

### Parameters

| Flag | Default | Description |
|------|---------|-------------|
| `MEDIA_TYPE` | `auto` | Type: `image`, `video`, `audio`, `auto` |
| `FILE_PATH` | — | Path to the media file |
| `QUESTION` | `"Describe this in detail."` | What to ask about the media |
| `-m, --model` | `gemini-2.5-flash` | Gemini model for analysis |
| `--resolution` | `default` | Analysis resolution: `low`, `default`, `high` |
| `--json` | off | Output structured JSON |

### Supported Formats

| Type | Extensions |
|------|-----------|
| Image | `.png`, `.jpg`, `.jpeg`, `.webp`, `.heic`, `.heif`, `.gif`, `.bmp` |
| Video | `.mp4`, `.avi`, `.mov`, `.mkv`, `.webm`, `.flv` |
| Audio | `.mp3`, `.wav`, `.aac`, `.flac`, `.ogg`, `.m4a` |

---

## Environment

| Variable | Required | Description |
|----------|----------|-------------|
| `GOOGLE_API_KEY` | Yes | Google AI Studio API key |
| `GEMINI_API_KEY` | Alt | Alternative env var name (fallback) |

## Notes

- All generated images/videos include invisible SynthID watermarks (cannot be disabled via Developer API)
- Imagen 4 models are being deprecated June 24, 2026 — prefer Gemini Native for new work
- Veo has no free tier — requires a paid API key
- `person_generation="allow_all"` is blocked in EU/UK/CH/MENA regions
- Video generation is async — the CLI polls until complete (default 600s timeout)
- Output files are auto-named with timestamps if `-o` is not specified
- `enhance_prompt` and `generate_audio` flags are Vertex AI only — not available via Gemini Developer API
