"""Music generation — Lyria 3."""

import base64
import logging
from pathlib import Path

import click
from google.genai import types
from rich.console import Console
from rich.table import Table

from nano_banana.client import get_client, poll_operation, resolve_output_path

log = logging.getLogger(__name__)
console = Console()

MODELS = [
    "lyria-3-pro-preview",
    "lyria-3-clip-preview",
]


@click.command()
@click.argument("prompt", required=False, default="")
@click.option("-m", "--model", default="lyria-3-clip-preview", help="Lyria model")
@click.option("-d", "--duration", default=30, type=int, help="Duration in seconds (clip model: up to 30s)")
@click.option("-o", "--output", default=None, help="Output file path")
@click.option("--list-models", is_flag=True, help="List available models and exit")
def music(prompt, model, duration, output, list_models):
    """Generate music using Lyria 3.

    PROMPT describes the music to generate.

    Examples:

      nano-banana music "Upbeat jazz with piano and saxophone"

      nano-banana music "Ambient electronic chill" -m lyria-3-pro-preview

      nano-banana music "Arabic oud melody, traditional" -d 15
    """
    if list_models:
        _print_models()
        return

    if not prompt:
        raise click.UsageError("Missing argument 'PROMPT'.")

    if model not in MODELS:
        raise click.BadParameter(f"Unknown model: {model}. Options: {', '.join(MODELS)}")

    client = get_client()

    console.print(f"[bold cyan]Generating music with {model}...[/]")
    console.print(f"[dim]Prompt: {prompt} | Duration: {duration}s[/]")

    # Lyria uses generate_content with audio modality
    config = types.GenerateContentConfig(
        response_modalities=["AUDIO"],
    )

    response = client.models.generate_content(
        model=model,
        contents=f"Generate a {duration}-second music track: {prompt}",
        config=config,
    )

    # Extract audio and caption
    audio_data = None
    caption = None
    candidate = response.candidates[0] if response.candidates else None
    if not candidate or not candidate.content or not candidate.content.parts:
        console.print("[yellow]No music generated. The prompt may have been filtered.[/]")
        return

    for part in candidate.content.parts:
        if part.inline_data and part.inline_data.mime_type.startswith("audio/"):
            data = part.inline_data.data
            if isinstance(data, str):
                data = base64.b64decode(data)
            audio_data = data
        elif part.text and part.text.strip():
            caption = part.text.strip()

    if not audio_data:
        console.print("[yellow]No audio in response. The prompt may have been filtered.[/]")
        return

    out_path = resolve_output_path(output, "music", "mp3")
    out_path.write_bytes(audio_data)
    console.print(f"[green]Saved:[/] {out_path}")
    if caption:
        console.print(f"\n[dim]{caption}[/]")


def _print_models():
    """Print available Lyria models."""
    table = Table(title="Available Music Models")
    table.add_column("Model", style="cyan")
    table.add_column("Output")
    table.add_column("Price")

    table.add_row("lyria-3-clip-preview", "Up to 30s clips/loops", "~$0.06/30s")
    table.add_row("lyria-3-pro-preview", "Full-length tracks", "~$0.08/track")

    console.print(table)
