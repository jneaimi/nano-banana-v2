"""Text-to-Speech — Gemini TTS."""

import base64
import logging
import struct
import wave
from pathlib import Path

import click
from google.genai import types
from rich.console import Console
from rich.table import Table

from nano_banana.client import get_client, resolve_output_path

log = logging.getLogger(__name__)
console = Console()

MODELS = [
    "gemini-2.5-flash-preview-tts",
    "gemini-2.5-pro-preview-tts",
]

VOICES = [
    "Puck", "Charon", "Kore", "Fenrir", "Aoede",
    "Leda", "Orus", "Zephyr", "Sulafat", "Enceladus",
    "Iapetus", "Umbriel", "Algieba", "Despina", "Erinome",
    "Gacrux", "Haddar", "Io", "Janus", "Koppa",
    "Laomedeia", "Maia", "Naiad", "Oberon", "Proteus",
    "Quasar", "Rasalas", "Schedar", "Tethys", "Vindemiatrix",
]


@click.command()
@click.argument("text", required=False, default="")
@click.option("-m", "--model", default="gemini-2.5-flash-preview-tts", help="TTS model")
@click.option("-v", "--voice", default="Kore", help=f"Voice name. Options: {', '.join(VOICES[:10])}...")
@click.option("-l", "--lang", default=None, help="Language code (e.g., en, ar, es). Auto-detected if not set.")
@click.option("--style", default=None, help="Speaking style instruction (e.g., 'speak slowly and warmly')")
@click.option("--multi-speaker/--single", "multi_speaker", default=False, help="Enable multi-speaker mode")
@click.option("-o", "--output", default=None, help="Output WAV file path")
@click.option("--list-voices", is_flag=True, help="List available voices and exit")
def tts(text, model, voice, lang, style, multi_speaker, output, list_voices):
    """Generate speech from text using Gemini TTS.

    TEXT is the content to speak.

    Examples:

      nano-banana tts "Hello, welcome to nano-banana" --voice Puck

      nano-banana tts "مرحبا بكم" --lang ar --voice Sulafat

      nano-banana tts "Important announcement" --style "speak slowly and clearly"
    """
    if list_voices:
        _print_voices()
        return

    if not text:
        raise click.UsageError("Missing argument 'TEXT'.")

    if model not in MODELS:
        raise click.BadParameter(f"Unknown model: {model}. Options: {', '.join(MODELS)}")

    client = get_client()

    # Build the prompt with style instructions
    prompt_text = text
    if style:
        prompt_text = f"[{style}] {text}"

    # Build speech config
    speech_config = types.SpeechConfig(
        voice_config=types.VoiceConfig(
            prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voice),
        ),
    )

    if multi_speaker:
        speech_config = types.SpeechConfig(
            multi_speaker_voice_config=types.MultiSpeakerVoiceConfig(
                speaker_voice_configs=[
                    types.SpeakerVoiceConfig(speaker="Speaker 1", voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voice),
                    )),
                ],
            ),
        )

    config = types.GenerateContentConfig(
        response_modalities=["AUDIO"],
        speech_config=speech_config,
    )

    if lang:
        config.system_instruction = f"Respond in {lang} language."

    console.print(f"[bold cyan]Generating speech with {model} (voice: {voice})...[/]")

    response = client.models.generate_content(
        model=model,
        contents=prompt_text,
        config=config,
    )

    # Extract audio data
    audio_data = None
    for part in response.candidates[0].content.parts:
        if part.inline_data and part.inline_data.mime_type.startswith("audio/"):
            data = part.inline_data.data
            if isinstance(data, str):
                data = base64.b64decode(data)
            audio_data = data
            break

    if not audio_data:
        console.print("[yellow]No audio generated. The text may have been filtered.[/]")
        return

    out_path = resolve_output_path(output, "speech", "wav")

    # Write PCM data as WAV (24kHz, 16-bit, mono)
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)  # 16-bit
        wf.setframerate(24000)
        wf.writeframes(audio_data)

    console.print(f"[green]Saved:[/] {out_path}")
    duration_secs = len(audio_data) / (24000 * 2)
    console.print(f"[dim]Duration: {duration_secs:.1f}s[/]")


def _print_voices():
    """Print available voices."""
    table = Table(title="Available TTS Voices")
    table.add_column("Voice", style="cyan")
    table.add_column("Description")

    voice_descriptions = {
        "Puck": "Upbeat, energetic",
        "Charon": "Deep, authoritative",
        "Kore": "Firm, professional",
        "Fenrir": "Strong, confident",
        "Aoede": "Melodic, warm",
        "Sulafat": "Warm, gentle",
        "Enceladus": "Breathy, soft",
        "Zephyr": "Light, airy",
        "Leda": "Clear, articulate",
        "Orus": "Rich, resonant",
    }

    for v in VOICES:
        desc = voice_descriptions.get(v, "—")
        table.add_row(v, desc)

    console.print(table)
    console.print(f"\n[dim]Total: {len(VOICES)} voices | 100+ languages supported[/]")
