"""Video generation — Veo 3.1 / 3.0 / 2.0."""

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
    "veo-3.1-generate-preview",
    "veo-3.1-fast-generate-preview",
    "veo-3.1-lite-generate-preview",
    "veo-3.0-generate-001",
    "veo-3.0-fast-generate-001",
    "veo-2.0-generate-001",
]

PERSON_OPTS = ["dont_allow", "allow_adult", "allow_all"]


@click.command()
@click.argument("prompt", required=False, default="")
@click.option("-m", "--model", default="veo-3.1-fast-generate-preview", help="Veo model to use")
@click.option("-a", "--aspect", "aspect_ratio", default="16:9", type=click.Choice(["16:9", "9:16"]), help="Aspect ratio")
@click.option("-d", "--duration", "duration_seconds", default=8, type=click.Choice([4, 6, 8], case_sensitive=False), help="Duration in seconds")
@click.option("-r", "--resolution", default="720p", type=click.Choice(["720p", "1080p", "4k"]), help="Video resolution")
@click.option("-n", "--number", "num_videos", default=1, type=int, help="Number of videos (1-4)")
@click.option("--person", "person_generation", default=None, type=click.Choice(PERSON_OPTS), help="Person generation policy")
@click.option("--negative", "negative_prompt", default=None, help="Negative prompt — what to exclude")
@click.option("--seed", default=None, type=int, help="RNG seed for reproducibility")
@click.option("--input-image", "input_image", default=None, type=click.Path(exists=True), help="Starting frame for image-to-video")
@click.option("--last-frame", "last_frame", default=None, type=click.Path(exists=True), help="End frame for interpolation (Veo 3.1 only)")
@click.option("--ref-image", "ref_images", multiple=True, type=click.Path(exists=True), help="Reference image for consistency (max 3, Veo 3.1 only)")
@click.option("-o", "--output", default=None, help="Output file path")
@click.option("--timeout", default=600, type=int, help="Max wait time in seconds")
@click.option("--list-models", is_flag=True, help="List available models and exit")
def video(prompt, model, aspect_ratio, duration_seconds, resolution, num_videos,
          person_generation, negative_prompt,
          seed, input_image, last_frame, ref_images, output, timeout, list_models):
    """Generate videos using Veo.

    PROMPT is the text description of the video to generate.

    Examples:

      nano-banana video "A drone shot of Abu Dhabi at sunset" --resolution 1080p

      nano-banana video "A cat playing with yarn" -m veo-3.1-lite-generate-preview -d 4

      nano-banana video "The flower blooms slowly" --input-image flower.jpg

      nano-banana video "Transition from day to night" --input-image day.jpg --last-frame night.jpg
    """
    if list_models:
        _print_models()
        return

    if not prompt:
        raise click.UsageError("Missing argument 'PROMPT'.")

    if model not in MODELS:
        raise click.BadParameter(f"Unknown model: {model}. Use --list-models to see options.")

    client = get_client()

    # Build config
    # Only include params supported by the Gemini Developer API
    # enhance_prompt and generate_audio are Vertex AI only
    config_kwargs: dict = {
        "aspect_ratio": aspect_ratio,
        "duration_seconds": duration_seconds,
        "resolution": resolution,
        "number_of_videos": min(num_videos, 4),
    }

    if person_generation:
        config_kwargs["person_generation"] = person_generation
    if negative_prompt:
        config_kwargs["negative_prompt"] = negative_prompt
    if seed is not None:
        config_kwargs["seed"] = seed

    # Last frame (Veo 3.1 interpolation)
    if last_frame:
        lf_path = Path(last_frame)
        lf_mime = "image/jpeg" if lf_path.suffix.lower() in (".jpg", ".jpeg") else "image/png"
        config_kwargs["last_frame"] = types.Image(
            image_bytes=lf_path.read_bytes(),
            mime_type=lf_mime,
        )

    # Reference images (Veo 3.1)
    if ref_images:
        refs = []
        for rp in ref_images[:3]:
            rp_path = Path(rp)
            rp_mime = "image/jpeg" if rp_path.suffix.lower() in (".jpg", ".jpeg") else "image/png"
            refs.append(types.VideoGenerationReferenceImage(
                image=types.Image(image_bytes=rp_path.read_bytes(), mime_type=rp_mime),
                reference_type="asset",
            ))
        config_kwargs["reference_images"] = refs

    config = types.GenerateVideosConfig(**config_kwargs)

    # Build generate_videos kwargs
    gen_kwargs: dict = {
        "model": model,
        "prompt": prompt,
        "config": config,
    }

    # Input image for image-to-video
    if input_image:
        img_path = Path(input_image)
        img_mime = "image/jpeg" if img_path.suffix.lower() in (".jpg", ".jpeg") else "image/png"
        gen_kwargs["image"] = types.Image(
            image_bytes=img_path.read_bytes(),
            mime_type=img_mime,
        )

    console.print(f"[bold cyan]Generating video with {model}...[/]")
    console.print(f"[dim]Resolution: {resolution} | Duration: {duration_seconds}s[/]")

    operation = client.models.generate_videos(**gen_kwargs)
    operation = poll_operation(client, operation, timeout=timeout)

    if not operation.response or not operation.response.generated_videos:
        console.print("[yellow]No videos generated. The prompt may have been filtered by safety.[/]")
        return

    for i, vid in enumerate(operation.response.generated_videos):
        out_path = resolve_output_path(output, "video", "mp4", i)
        client.files.download(file=vid.video)
        vid.video.save(str(out_path))
        console.print(f"[green]Saved:[/] {out_path}")

    console.print("[bold green]Done![/]")


def _print_models():
    """Print available models in a table."""
    table = Table(title="Available Video Models")
    table.add_column("Model", style="cyan")
    table.add_column("Audio")
    table.add_column("Extension")
    table.add_column("Ref Images")
    table.add_column("Price/sec")

    table.add_row("veo-3.1-generate-preview", "Yes (rich)", "Yes", "Up to 3", "$0.40")
    table.add_row("veo-3.1-fast-generate-preview", "Yes", "Yes", "Up to 3", "$0.10-$0.30")
    table.add_row("veo-3.1-lite-generate-preview", "Yes (preview)", "Yes", "Up to 3", "$0.05-$0.08")
    table.add_row("veo-3.0-generate-001", "Yes", "No", "No", "$0.40")
    table.add_row("veo-3.0-fast-generate-001", "Yes", "No", "No", "$0.15")
    table.add_row("veo-2.0-generate-001", "No", "No", "No", "$0.35")

    console.print(table)
