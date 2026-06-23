"""macOS .icns file generation using Pillow's built-in IcnsImagePlugin."""
from __future__ import annotations

from pathlib import Path

from PIL import Image

from src.models.types import MACOS_SPEC, OutputFile, Platform


def generate_icns(
    effective_content: Image.Image,
    platform_dir: Path,
) -> OutputFile:
    """Generate macOS icon.icns from the effective content image.

    Uses Pillow's built-in IcnsImagePlugin (pure Python, no iconutil needed)
    to create a .icns file containing all standard macOS icon sizes.

    Args:
        effective_content: Square image exactly content_area × content_area.
        platform_dir: The platform output directory (e.g. output_dir/macos/).

    Returns:
        OutputFile record for the generated .icns file.
    """
    spec = MACOS_SPEC

    # Ensure effective content is at the right size for the content area
    if effective_content.size[0] != spec.content_area:
        effective_content = effective_content.resize(
            (spec.content_area, spec.content_area), Image.LANCZOS
        )

    # Create platform canvas
    canvas = Image.new("RGBA", (spec.max_size, spec.max_size), (0, 0, 0, 0))
    canvas.paste(
        effective_content, (spec.safe_margin, spec.safe_margin), effective_content
    )

    platform_dir.mkdir(parents=True, exist_ok=True)
    icns_path = platform_dir / "icon.icns"
    canvas.save(str(icns_path), format="ICNS")

    return OutputFile(
        platform=Platform.MACOS,
        directory="macos",
        filename="icon.icns",
        size=1024,
    )
