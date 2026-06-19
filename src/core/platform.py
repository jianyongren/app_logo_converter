"""Platform-specific rendering and output for app logo conversion."""
from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional

from PIL import Image

from src.models.types import (
    ANDROID_SPEC,
    IOS_SPEC,
    MACOS_SPEC,
    ImageProcessError,
    OutputFile,
    OutputManifest,
    Platform,
    PlatformSpec,
    SPEC_BY_PLATFORM,
)


def create_output_directory(
    output_base: str | Path,
    source_path: str | Path,
) -> tuple[Path, Path]:
    """Create the timestamped output directory and copy the original image.

    Args:
        output_base: Parent directory for the output.
        source_path: Path to the original source image.

    Returns:
        Tuple of (output_dir, original_copy_path).
    """
    output_base = Path(output_base)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M")
    output_dir = output_base / f"output-{timestamp}"

    # Create output directory structure
    output_dir.mkdir(parents=True, exist_ok=True)

    # Copy original image
    original_dir = output_dir / "original"
    original_dir.mkdir(exist_ok=True)
    source = Path(source_path)
    original_copy = original_dir / source.name
    shutil.copy2(str(source), str(original_copy))

    return output_dir, original_copy


def _render_platform_canvas(
    pure_content: Image.Image,
    spec: PlatformSpec,
) -> Image.Image:
    """Create the maximum-resolution canvas for a platform and draw the content.

    Args:
        pure_content: The cropped pure content image (square, RGBA).
        spec: Platform specification defining canvas size and margins.

    Returns:
        The rendered max-resolution canvas image.
    """
    canvas = Image.new("RGBA", (spec.max_size, spec.max_size), (0, 0, 0, 0))

    # Scale pure content to fit the content area
    content_size = spec.content_area
    scaled_content = pure_content.resize(
        (content_size, content_size), Image.LANCZOS
    )

    # Center the content on the canvas
    canvas.paste(scaled_content, (spec.safe_margin, spec.safe_margin), scaled_content)
    return canvas


def _resize_and_save(
    canvas: Image.Image,
    output_size: int,
    output_dir: Path,
    sub_dir: str,
    filename: str,
) -> OutputFile:
    """Resize the master canvas to a target size and save to disk.

    Args:
        canvas: The master canvas image.
        output_size: Target size in pixels.
        output_dir: Root output directory.
        sub_dir: Platform-specific subdirectory name.
        filename: Output filename.

    Returns:
        OutputFile record for the generated file.
    """
    target_dir = output_dir / sub_dir
    target_dir.mkdir(parents=True, exist_ok=True)

    resized = canvas.resize((output_size, output_size), Image.LANCZOS)
    file_path = target_dir / filename
    resized.save(str(file_path), "PNG")

    return OutputFile(
        platform=Platform.ANDROID,  # will be overridden by caller
        directory=sub_dir,
        filename=filename,
        size=output_size,
    )


def render_platform(
    pure_content: Image.Image,
    spec: PlatformSpec,
    output_dir: Path,
) -> list[OutputFile]:
    """Render all output sizes for a given platform specification.

    Args:
        pure_content: The cropped pure content image.
        spec: Platform specification.
        output_dir: Root output directory.

    Returns:
        List of OutputFile records for generated files.
    """
    master = _render_platform_canvas(pure_content, spec)
    files: list[OutputFile] = []

    for output_size in spec.output_sizes:
        target_dir = output_dir / output_size.directory
        target_dir.mkdir(parents=True, exist_ok=True)

        resized = master.resize((output_size.size, output_size.size), Image.LANCZOS)
        file_path = target_dir / output_size.filename
        resized.save(str(file_path), "PNG")

        files.append(
            OutputFile(
                platform=spec.platform,
                directory=output_size.directory,
                filename=output_size.filename,
                size=output_size.size,
            )
        )

    return files


def render_android(pure_content: Image.Image, output_dir: Path) -> list[OutputFile]:
    """Render all Android mipmap sizes under output_dir/android/."""
    android_dir = output_dir / "android"
    files = render_platform(pure_content, ANDROID_SPEC, android_dir)
    # Prefix directory paths with platform name for manifest
    for f in files:
        f.directory = f"android/{f.directory}"
    return files


def render_ios(pure_content: Image.Image, output_dir: Path) -> list[OutputFile]:
    """Render all iOS sizes under output_dir/ios/."""
    ios_dir = output_dir / "ios"
    files = render_platform(pure_content, IOS_SPEC, ios_dir)
    for f in files:
        f.directory = f"ios/{f.directory}"
    return files


def render_macos(pure_content: Image.Image, output_dir: Path) -> list[OutputFile]:
    """Render all macOS PNG sizes under output_dir/macos/.

    Returns output files without the icns file; icns is generated separately.
    """
    macos_dir = output_dir / "macos"
    files = render_platform(pure_content, MACOS_SPEC, macos_dir)
    for f in files:
        f.directory = f"macos/{f.directory}"
    return files


def convert_logo(
    source_path: str | Path,
    platforms: Optional[list[Platform]] = None,
    output_base: str | Path = ".",
) -> OutputManifest:
    """Full logo conversion pipeline: load -> process -> render -> output.

    Args:
        source_path: Path to the source logo image.
        platforms: List of target platforms (default: all).
        output_base: Parent directory for the output folder.

    Returns:
        OutputManifest describing all generated files.
    """
    from src.core.canvas import load_image, square_canvas, detect_margins, crop_to_content
    from src.core.icns import generate_icns

    if platforms is None:
        platforms = [Platform.ANDROID, Platform.IOS, Platform.MACOS]

    # Phase 1: Load and process source image
    img = load_image(source_path)
    square, _, _ = square_canvas(img)
    margins = detect_margins(square)
    pure_content = crop_to_content(square, margins.safe_margin)

    # Phase 2: Create output directory
    output_dir, original_copy = create_output_directory(output_base, source_path)

    # Phase 3: Render per-platform
    manifest = OutputManifest(
        output_dir=output_dir,
        original_copy=original_copy,
        detected_margin=margins.safe_margin,
    )

    for platform in platforms:
        spec = SPEC_BY_PLATFORM[platform]

        if platform == Platform.MACOS:
            macos_dir = output_dir / "macos"
            files = render_macos(pure_content, output_dir)
            icns_path = generate_icns(pure_content, macos_dir)
            files.append(icns_path)
        elif platform == Platform.ANDROID:
            files = render_android(pure_content, output_dir)
        elif platform == Platform.IOS:
            files = render_ios(pure_content, output_dir)
        else:
            raise ImageProcessError(f"Unknown platform: {platform}")

        manifest.platforms[platform] = files

    return manifest
