"""Shared Google GenAI client and helpers."""

import base64
import logging
import os
import time
from pathlib import Path

from google import genai
from google.genai import types
from rich.console import Console

log = logging.getLogger(__name__)
console = Console()

_client: genai.Client | None = None


def get_client() -> genai.Client:
    """Get or create a singleton GenAI client."""
    global _client
    if _client is None:
        api_key = os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise SystemExit("Error: GOOGLE_API_KEY or GEMINI_API_KEY environment variable is required.")
        _client = genai.Client(api_key=api_key)
    return _client


def save_image_part(part: types.Part, output_path: Path) -> Path:
    """Save an inline_data image part to a file."""
    if part.inline_data:
        data = part.inline_data.data
        if isinstance(data, str):
            data = base64.b64decode(data)
        output_path.write_bytes(data)
    return output_path


def poll_operation(client: genai.Client, operation, timeout: int = 600, interval: int = 10):
    """Poll a long-running operation until done or timeout."""
    elapsed = 0
    with console.status("[bold cyan]Generating...", spinner="dots"):
        while not operation.done:
            if elapsed >= timeout:
                raise TimeoutError(f"Operation timed out after {elapsed}s")
            time.sleep(interval)
            elapsed += interval
            operation = client.operations.get(operation)
    return operation


def resolve_output_path(output: str | None, prefix: str, ext: str, index: int = 0) -> Path:
    """Resolve output file path, auto-generating if not specified."""
    if output:
        p = Path(output)
        if index > 0:
            p = p.with_stem(f"{p.stem}_{index}")
        return p
    return Path(f"{prefix}_{int(time.time())}_{index}.{ext}")
