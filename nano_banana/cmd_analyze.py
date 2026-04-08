"""Media understanding — analyze images, videos, and audio with Gemini."""

import base64
import logging
import mimetypes
from pathlib import Path

import click
from google.genai import types
from rich.console import Console
from rich.markdown import Markdown

from nano_banana.client import get_client

log = logging.getLogger(__name__)
console = Console()

MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-pro",
    "gemini-3.1-flash",
]

# Supported media types
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".heic", ".heif", ".gif", ".bmp"}
VIDEO_EXTS = {".mp4", ".avi", ".mov", ".mkv", ".webm", ".flv"}
AUDIO_EXTS = {".mp3", ".wav", ".aac", ".flac", ".ogg", ".m4a"}


@click.command()
@click.argument("media_type", type=click.Choice(["image", "video", "audio", "auto"]), default="auto")
@click.argument("file_path", type=click.Path(exists=True))
@click.argument("question", default="Describe this in detail.")
@click.option("-m", "--model", default="gemini-2.5-flash", help="Gemini model for analysis")
@click.option("--resolution", default="default", type=click.Choice(["low", "default", "high"]), help="Media resolution for analysis (affects token cost)")
@click.option("--json", "as_json", is_flag=True, help="Output structured JSON response")
def analyze(media_type, file_path, question, model, resolution, as_json):
    """Analyze images, videos, or audio using Gemini.

    Accepts a media file and a question about it.

    Examples:

      nano-banana analyze image photo.jpg "What objects are in this image?"

      nano-banana analyze video clip.mp4 "Summarize what happens"

      nano-banana analyze audio recording.mp3 "Transcribe this audio"

      nano-banana analyze auto document.png "Extract the text from this document"
    """
    if model not in MODELS:
        raise click.BadParameter(f"Unknown model: {model}. Options: {', '.join(MODELS)}")

    client = get_client()
    path = Path(file_path)
    ext = path.suffix.lower()

    # Auto-detect media type
    if media_type == "auto":
        if ext in IMAGE_EXTS:
            media_type = "image"
        elif ext in VIDEO_EXTS:
            media_type = "video"
        elif ext in AUDIO_EXTS:
            media_type = "audio"
        else:
            raise click.BadParameter(f"Cannot auto-detect media type for {ext}. Specify image, video, or audio.")

    # Determine MIME type
    mime_type = mimetypes.guess_type(str(path))[0]
    if not mime_type:
        mime_map = {
            "image": "image/png",
            "video": "video/mp4",
            "audio": "audio/mpeg",
        }
        mime_type = mime_map[media_type]

    console.print(f"[bold cyan]Analyzing {media_type} with {model}...[/]")

    # For large files, use the Files API
    file_size = path.stat().st_size
    use_files_api = file_size > 20 * 1024 * 1024  # 20MB threshold

    if use_files_api:
        console.print(f"[dim]Large file ({file_size / 1024 / 1024:.1f}MB) — uploading via Files API...[/]")
        uploaded = client.files.upload(file=str(path))
        content_part = types.Part.from_uri(file_uri=uploaded.uri, mime_type=mime_type)
    else:
        file_bytes = path.read_bytes()
        content_part = types.Part.from_bytes(data=file_bytes, mime_type=mime_type)

    # Build prompt
    prompt_parts = [content_part]
    if as_json:
        prompt_parts.append(types.Part.from_text(
            text=f"{question}\n\nRespond with structured JSON output."
        ))
    else:
        prompt_parts.append(types.Part.from_text(text=question))

    response = client.models.generate_content(
        model=model,
        contents=prompt_parts,
    )

    # Display response
    text = response.candidates[0].content.parts[0].text
    if as_json:
        console.print(text)
    else:
        console.print(Markdown(text))
