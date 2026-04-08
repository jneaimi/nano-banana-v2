"""Image generation — Gemini Native (Nano Banana) + Imagen 4."""

import logging
from pathlib import Path

import click
from google.genai import types
from rich.console import Console
from rich.table import Table

from nano_banana.client import get_client, save_image_part, resolve_output_path

log = logging.getLogger(__name__)
console = Console()

GEMINI_MODELS = [
    "gemini-2.5-flash-image",
    "gemini-3.1-flash-image-preview",
    "gemini-3-pro-image-preview",
]

IMAGEN_MODELS = [
    "imagen-4.0-fast-generate-001",
    "imagen-4.0-generate-001",
    "imagen-4.0-ultra-generate-001",
]

ALL_MODELS = GEMINI_MODELS + IMAGEN_MODELS

GEMINI_ASPECTS = ["1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9"]
IMAGEN_ASPECTS = ["1:1", "3:4", "4:3", "9:16", "16:9"]

GEMINI_SIZES = ["512", "1K", "2K", "4K"]
IMAGEN_SIZES = ["1K", "2K"]

PERSON_OPTS = ["dont_allow", "allow_adult", "allow_all"]
SAFETY_LEVELS = ["BLOCK_LOW_AND_ABOVE", "BLOCK_MEDIUM_AND_ABOVE", "BLOCK_ONLY_HIGH"]


@click.command()
@click.argument("prompt", required=False, default="")
@click.option("-m", "--model", default="gemini-2.5-flash-image", help=f"Model to use. Options: {', '.join(ALL_MODELS)}")
@click.option("-a", "--aspect", "aspect_ratio", default="1:1", help="Aspect ratio")
@click.option("-s", "--size", "image_size", default="1K", help="Image size: 512, 1K, 2K, 4K (4K only on gemini-3-pro)")
@click.option("-n", "--number", "num_images", default=1, type=int, help="Number of images (1-4)")
@click.option("-f", "--format", "output_format", default="png", type=click.Choice(["png", "jpeg"]), help="Output format")
@click.option("-q", "--quality", "jpeg_quality", default=90, type=int, help="JPEG compression quality (1-100)")
@click.option("--person", "person_generation", default=None, type=click.Choice(PERSON_OPTS), help="Person generation policy")
@click.option("--safety", "safety_level", default=None, type=click.Choice(SAFETY_LEVELS), help="Safety filter level (Imagen only)")
@click.option("--include-text/--no-text", "include_text", default=False, help="Include text response alongside image (Gemini only)")
@click.option("-o", "--output", default=None, help="Output file path (auto-generated if not set)")
@click.option("--input-image", "input_image", default=None, type=click.Path(exists=True), help="Input image for editing (Gemini only)")
@click.option("--list-models", is_flag=True, help="List available models and exit")
def image(prompt, model, aspect_ratio, image_size, num_images, output_format, jpeg_quality,
          person_generation, safety_level, include_text, output, input_image, list_models):
    """Generate images using Gemini Native or Imagen 4.

    PROMPT is the text description of the image to generate.

    Examples:

      nano-banana image "A sunset over Dubai marina" --aspect 16:9 --size 2K

      nano-banana image "A coffee cup on marble" -m imagen-4.0-generate-001 -n 4

      nano-banana image "Make the car blue" --input-image car.jpg
    """
    if list_models:
        _print_models()
        return

    if not prompt:
        raise click.UsageError("Missing argument 'PROMPT'.")

    client = get_client()

    if model in GEMINI_MODELS:
        _generate_gemini(client, prompt, model, aspect_ratio, image_size,
                         include_text, output, output_format, input_image)
    elif model in IMAGEN_MODELS:
        _generate_imagen(client, prompt, model, aspect_ratio, image_size,
                         num_images, output_format, jpeg_quality,
                         person_generation, safety_level, output)
    else:
        raise click.BadParameter(f"Unknown model: {model}. Use --list-models to see options.")


def _generate_gemini(client, prompt: str, model: str, aspect_ratio: str,
                     image_size: str, include_text: bool, output: str | None,
                     output_format: str, input_image: str | None):
    """Generate using Gemini Native (Nano Banana) models."""
    modalities = ["TEXT", "IMAGE"] if include_text else ["IMAGE"]

    config = types.GenerateContentConfig(
        response_modalities=modalities,
        image_config=types.ImageConfig(
            aspect_ratio=aspect_ratio,
            image_size=image_size,
        ),
    )

    # Build contents
    contents = []
    if input_image:
        img_path = Path(input_image)
        mime = "image/jpeg" if img_path.suffix.lower() in (".jpg", ".jpeg") else "image/png"
        contents.append(types.Part.from_bytes(data=img_path.read_bytes(), mime_type=mime))
    contents.append(types.Part.from_text(text=prompt))

    console.print(f"[bold cyan]Generating with {model}...[/]")
    response = client.models.generate_content(
        model=model,
        contents=contents,
        config=config,
    )

    saved = []
    for i, part in enumerate(response.candidates[0].content.parts):
        if part.inline_data:
            ext = output_format
            out_path = resolve_output_path(output, "image", ext, i)
            save_image_part(part, out_path)
            saved.append(out_path)
            console.print(f"[green]Saved:[/] {out_path}")
        elif part.text and include_text:
            console.print(f"\n[bold]Response:[/] {part.text}")

    if not saved:
        console.print("[yellow]No images generated. The prompt may have been filtered.[/]")


def _generate_imagen(client, prompt: str, model: str, aspect_ratio: str,
                     image_size: str, num_images: int, output_format: str,
                     jpeg_quality: int, person_generation: str | None,
                     safety_level: str | None, output: str | None):
    """Generate using Imagen 4 models."""
    mime_type = f"image/{output_format}"

    config_kwargs: dict = {
        "number_of_images": min(num_images, 4),
        "aspect_ratio": aspect_ratio,
        "output_mime_type": mime_type,
        "include_rai_reason": True,
    }

    if output_format == "jpeg":
        config_kwargs["output_compression_quality"] = jpeg_quality

    # image_size only available on Standard and Ultra
    if model != "imagen-4.0-fast-generate-001" and image_size in IMAGEN_SIZES:
        config_kwargs["image_size"] = image_size

    if person_generation:
        config_kwargs["person_generation"] = person_generation

    if safety_level:
        config_kwargs["safety_filter_level"] = safety_level

    config = types.GenerateImagesConfig(**config_kwargs)

    console.print(f"[bold cyan]Generating {num_images} image(s) with {model}...[/]")
    response = client.models.generate_images(
        model=model,
        prompt=prompt,
        config=config,
    )

    if not response.generated_images:
        console.print("[yellow]No images generated. The prompt may have been filtered.[/]")
        return

    for i, img in enumerate(response.generated_images):
        out_path = resolve_output_path(output, "image", output_format, i)
        img.image.save(str(out_path))
        console.print(f"[green]Saved:[/] {out_path}")


def _print_models():
    """Print available models in a table."""
    table = Table(title="Available Image Models")
    table.add_column("Model", style="cyan")
    table.add_column("Type", style="green")
    table.add_column("Status")
    table.add_column("Max Res")
    table.add_column("Price")

    table.add_row("gemini-2.5-flash-image", "Gemini Native", "GA", "2K", "$0.039/img")
    table.add_row("gemini-3.1-flash-image-preview", "Gemini Native", "Preview", "4K", "$0.045-$0.151/img")
    table.add_row("gemini-3-pro-image-preview", "Gemini Native", "Preview", "4K", "$0.134/img")
    table.add_row("imagen-4.0-fast-generate-001", "Imagen 4", "GA (dep. Jun 2026)", "1K", "$0.02/img")
    table.add_row("imagen-4.0-generate-001", "Imagen 4", "GA (dep. Jun 2026)", "2K", "$0.04/img")
    table.add_row("imagen-4.0-ultra-generate-001", "Imagen 4", "GA (dep. Jun 2026)", "2K", "$0.06/img")

    console.print(table)
