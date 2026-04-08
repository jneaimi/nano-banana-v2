"""CLI entry point — registers all subcommands."""

import click

from nano_banana.cmd_image import image
from nano_banana.cmd_video import video
from nano_banana.cmd_tts import tts
from nano_banana.cmd_music import music
from nano_banana.cmd_analyze import analyze


@click.group()
@click.version_option(package_name="nano-banana-v2")
def cli():
    """nano-banana — Full Google AI media toolkit.

    Generate images, videos, speech, music, and analyze media
    using Google's Gemini, Imagen, Veo, TTS, and Lyria APIs.
    """


cli.add_command(image)
cli.add_command(video)
cli.add_command(tts)
cli.add_command(music)
cli.add_command(analyze)
