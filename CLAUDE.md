# nano-banana-v2

Full Google AI media toolkit — Gemini/Imagen image gen, Veo video gen, Gemini TTS, Lyria music, media understanding. CLI with subcommands.

Project type: cli

## Stack

Language: python

- Use type hints on all function signatures.
- Use uv for dependency management (uv init, uv add, uv run). Never use pip or venv directly.
- Use pathlib for file operations.
- Use Click decorators for commands. Use rich for output formatting.

## Subcommands

| Command | API | Models |
|---------|-----|--------|
| `image` | Gemini Native + Imagen 4 | gemini-2.5-flash-image, gemini-3.1-flash-image-preview, gemini-3-pro-image-preview, imagen-4.0-fast/standard/ultra |
| `video` | Veo | veo-3.1-generate-001, veo-3.1-fast, veo-3.1-lite, veo-3.0, veo-2.0 |
| `tts` | Gemini TTS | gemini-2.5-flash-preview-tts, gemini-2.5-pro-preview-tts |
| `music` | Lyria | lyria-3-pro-preview, lyria-3-clip-preview |
| `analyze` | Gemini | gemini-2.5-flash, gemini-2.5-pro (image/video/audio understanding) |

## API Reference

Full parameter reference: `~/SecondBrain/04-knowledge/research/2026-04-09-google-media-apis-reference.md`

## Rules

Focus on: feature-building

## Anti-patterns

- Don't use print() for logging; use the logging module or rich console.
- Don't use mutable default arguments.
- Don't catch bare exceptions (except Exception).
- Don't use argparse; use Click decorators.
