"""macOS .icns file generation using Pillow's built-in IcnsImagePlugin."""
from __future__ import annotations

from pathlib import Path

from PIL import Image

from src.models.types import MACOS_SPEC, OutputFile, Platform


def generate_icns(pure_content: Image.Image, platform_dir: Path) -> OutputFile:
    """Generate macOS icon.icns from the pure content image.

    Uses Pillow's built-in IcnsImagePlugin (pure Python, no iconutil needed)
    to create a .icns file containing all standard macOS icon sizes.

    Args:
        pure_content: The cropped pure content image (square, RGBA).
        platform_dir: The platform output directory (e.g. output_dir/macos/).

    Returns:
        OutputFile record for the generated .icns file.
    """
    # Create the master canvas (1024x1024 with 5% safe margin)
    spec = MACOS_SPEC
    canvas = Image.new("RGBA", (spec.max_size, spec.max_size), (0, 0, 0, 0))

    content_size = spec.content_area
    scaled = pure_content.resize((content_size, content_size), Image.LANCZOS)
    canvas.paste(scaled, (spec.safe_margin, spec.safe_margin), scaled)

    # Save as .icns — Pillow IcnsImagePlugin automatically includes all
    # standard sizes (16, 32, 64, 128, 256, 512, 1024)
    platform_dir.mkdir(parents=True, exist_ok=True)
    icns_path = platform_dir / "icon.icns"
    canvas.save(str(icns_path), format="ICNS")

    return OutputFile(
        platform=Platform.MACOS,
        directory="macos",
        filename="icon.icns",
        size=1024,
    )
