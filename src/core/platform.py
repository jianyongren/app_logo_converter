"""Platform-specific rendering and output for app logo conversion.

Processing pipeline (per spec):
  正方形化 → 检测透明边距 → 裁剪为纯净内容
      → (UI模式/CLI模式) 分支处理 → 按平台创建画布并绘制输出

Branch output: a pair of square & round "effective content" images,
each exactly content_area × content_area in size (no margins).
"""
from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional

from PIL import Image, ImageDraw

from src.models.types import (
    ANDROID_ROUND_OUTPUT_SIZES,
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


def apply_circle_mask(img: Image.Image) -> Image.Image:
    """Apply an inscribed circle mask to a square RGBA image.

    Pixels outside the inscribed circle have their alpha set to 0.
    Original alpha values within the circle are preserved.

    Args:
        img: A square RGBA PIL.Image.

    Returns:
        A new RGBA image with a circular alpha mask applied.
    """
    size = img.size[0]
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse([0, 0, size - 1, size - 1], fill=255)

    result = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    result.paste(img, (0, 0), mask)
    return result


def compute_adjusted_content(
    pure_content: Image.Image,
    content_area: int,
    scale: float = 1.0,
    offset_x: int = 0,
    offset_y: int = 0,
) -> Image.Image:
    """Apply user scale/offset and crop to content area size.

    This is the "green frame" crop step from the spec:
    - Scale the pure content image by `scale` (1.0 = exactly fill content area)
    - Place it at the computed position within content_area
    - Crop to content_area × content_area (excess clipped, gaps filled with transparent)

    Args:
        pure_content: The cropped pure content image from US1 (square, RGBA).
        content_area: Target content area size in pixels (frame size).
        scale: User-adjusted scale ratio (1.0 = 100%%).
        offset_x: User-adjusted horizontal offset in pixels.
        offset_y: User-adjusted vertical offset in pixels.

    Returns:
        An RGBA image of size (content_area, content_area).
    """
    canvas = Image.new("RGBA", (content_area, content_area), (0, 0, 0, 0))

    # Scale pure content
    adjusted_size = max(1, int(content_area * scale))
    scaled = pure_content.resize(
        (adjusted_size, adjusted_size), Image.LANCZOS
    )

    # Position: center within frame + user offset
    paste_x = (content_area - adjusted_size) // 2 + offset_x
    paste_y = (content_area - adjusted_size) // 2 + offset_y

    canvas.paste(scaled, (paste_x, paste_y), scaled)
    return canvas


def create_output_directory(
    output_base: str | Path,
    source_path: str | Path,
) -> tuple[Path, Path]:
    """Create the timestamped output directory and copy the original image."""
    output_base = Path(output_base)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M")
    output_dir = output_base / f"output-{timestamp}"
    output_dir.mkdir(parents=True, exist_ok=True)

    original_dir = output_dir / "original"
    original_dir.mkdir(exist_ok=True)
    source = Path(source_path)
    original_copy = original_dir / source.name
    shutil.copy2(str(source), str(original_copy))

    return output_dir, original_copy


def _render_from_effective_content(
    effective_content: Image.Image,
    spec: PlatformSpec,
    output_dir: Path,
) -> list[OutputFile]:
    """Build platform canvas from effective content and scale to output sizes.

    Args:
        effective_content: Square image exactly content_area × content_area.
        spec: Platform specification.
        output_dir: Root output directory for this platform.

    Returns:
        List of OutputFile records.
    """
    # Create platform canvas with safe margins
    canvas = Image.new("RGBA", (spec.max_size, spec.max_size), (0, 0, 0, 0))

    # The effective content should be scaled to exactly fit the content area
    if effective_content.size[0] != spec.content_area:
        effective_content = effective_content.resize(
            (spec.content_area, spec.content_area), Image.LANCZOS
        )

    # Center on canvas at safe margin position
    canvas.paste(
        effective_content,
        (spec.safe_margin, spec.safe_margin),
        effective_content,
    )

    # Resize to all output sizes
    files: list[OutputFile] = []
    for output_size in spec.output_sizes:
        target_dir = output_dir / output_size.directory
        target_dir.mkdir(parents=True, exist_ok=True)

        resized = canvas.resize(
            (output_size.size, output_size.size), Image.LANCZOS
        )

        filename = output_size.filename
        file_path = target_dir / filename
        if filename.endswith(".webp"):
            resized.save(str(file_path), "WEBP")
        else:
            resized.save(str(file_path), "PNG")

        files.append(
            OutputFile(
                platform=spec.platform,
                directory=output_size.directory,
                filename=filename,
                size=output_size.size,
            )
        )

    return files


def render_android(
    pure_content: Image.Image,
    output_dir: Path,
    square_scale: float = 1.0,
    square_offset_x: int = 0,
    square_offset_y: int = 0,
    round_scale: float = 1.0,
    round_offset_x: int = 0,
    round_offset_y: int = 0,
) -> list[OutputFile]:
    """Render Android mipmap icons (square + round).

    Step 1: Compute square effective content (clip to 10% margin frame).
    Step 2: Compute round effective content (clip to 5% margin frame, apply circle mask).
    Step 3: Place into platform canvases and scale to output sizes.
    """
    android_dir = output_dir / "android"

    # --- Square icons (10% margin) ---
    square_content = compute_adjusted_content(
        pure_content,
        ANDROID_SPEC.content_area,  # 152
        scale=square_scale,
        offset_x=square_offset_x,
        offset_y=square_offset_y,
    )
    files = _render_from_effective_content(
        square_content, ANDROID_SPEC, android_dir
    )

    # --- Round icons (5% margin + circle mask) ---
    round_spec = PlatformSpec(
        platform=Platform.ANDROID,
        max_size=ANDROID_SPEC.max_size,
        safe_margin_ratio=0.05,
        output_sizes=ANDROID_ROUND_OUTPUT_SIZES,
    )
    round_content = compute_adjusted_content(
        pure_content,
        round_spec.content_area,  # 172
        scale=round_scale,
        offset_x=round_offset_x,
        offset_y=round_offset_y,
    )
    round_content = apply_circle_mask(round_content)  # Apply circle mask
    round_files = _render_from_effective_content(
        round_content, round_spec, android_dir
    )
    for f in round_files:
        f.directory = f"android/{f.directory}"
    files.extend(round_files)

    # Prefix square file directories
    for f in files:
        if not f.directory.startswith("android/"):
            f.directory = f"android/{f.directory}"

    return files


def render_ios(
    pure_content: Image.Image,
    output_dir: Path,
    scale: float = 1.0,
    offset_x: int = 0,
    offset_y: int = 0,
) -> list[OutputFile]:
    """Render iOS icon sizes from pure content."""
    ios_dir = output_dir / "ios"
    effective = compute_adjusted_content(
        pure_content, IOS_SPEC.content_area,
        scale=scale, offset_x=offset_x, offset_y=offset_y,
    )
    files = _render_from_effective_content(effective, IOS_SPEC, ios_dir)
    for f in files:
        f.directory = f"ios/{f.directory}"
    return files


def render_macos(
    pure_content: Image.Image,
    output_dir: Path,
    scale: float = 1.0,
    offset_x: int = 0,
    offset_y: int = 0,
) -> list[OutputFile]:
    """Render macOS PNG icon sizes from pure content."""
    macos_dir = output_dir / "macos"
    effective = compute_adjusted_content(
        pure_content, MACOS_SPEC.content_area,
        scale=scale, offset_x=offset_x, offset_y=offset_y,
    )
    files = _render_from_effective_content(effective, MACOS_SPEC, macos_dir)
    for f in files:
        f.directory = f"macos/{f.directory}"
    return files


def convert_logo(
    source_path: str | Path,
    platforms: Optional[list[Platform]] = None,
    output_base: str | Path = ".",
) -> OutputManifest:
    """Full CLI conversion pipeline: load → process → render → output.

    Processing: 正方形化 → 检测透明边距 → 裁剪为纯净内容
    CLI branch: square = pure_content; round = apply_circle_mask(pure_content)
    Platform output: place effective content into canvas → scale → save.
    """
    from src.core.canvas import load_image, square_canvas, detect_margins, crop_to_content
    from src.core.icns import generate_icns

    if platforms is None:
        platforms = [Platform.ANDROID, Platform.IOS, Platform.MACOS]

    # Phase 1: US1 — load and process source image
    img = load_image(source_path)
    square, _, _ = square_canvas(img)
    margins = detect_margins(square)
    pure_content = crop_to_content(square, margins.safe_margin)

    # Phase 2: Create output directory
    output_dir, original_copy = create_output_directory(output_base, source_path)

    manifest = OutputManifest(
        output_dir=output_dir,
        original_copy=original_copy,
        detected_margin=margins.safe_margin,
    )

    # Phase 3: CLI branch → platform rendering
    for platform in platforms:
        if platform == Platform.MACOS:
            macos_dir = output_dir / "macos"
            files = render_macos(pure_content, output_dir)
            # CLI mode: effective content = pure_content scaled to fit content_area
            macos_effective = compute_adjusted_content(
                pure_content, MACOS_SPEC.content_area
            )
            icns_path = generate_icns(macos_effective, macos_dir)
            files.append(icns_path)
        elif platform == Platform.ANDROID:
            files = render_android(pure_content, output_dir)
        elif platform == Platform.IOS:
            files = render_ios(pure_content, output_dir)
        else:
            raise ImageProcessError(f"Unknown platform: {platform}")

        manifest.platforms[platform] = files

    return manifest
