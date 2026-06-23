"""Image processing pipeline: load, square, detect margins, crop to content."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from PIL import Image

from src.models.types import (
    ImageFormat,
    ImageLoadError,
    MarginDetectionResult,
    UnsupportedFormatError,
    ImageProcessError,
)

SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}

# Alpha threshold: values > 10 are considered non-transparent
ALPHA_THRESHOLD = 10


def load_image(path: str | Path) -> Image.Image:
    """Load and validate an image file.

    Supports PNG (RGBA), JPG/JPEG (auto-adds alpha channel),
    and WebP (lossless with RGBA kept as-is, lossy auto-adds alpha channel).

    Returns:
        PIL.Image in RGBA mode.

    Raises:
        ImageLoadError: If the file cannot be read or is corrupted.
        UnsupportedFormatError: If the file format is not supported.
    """
    path = Path(path)

    if not path.exists():
        raise ImageLoadError(f'文件 "{path}" 不存在')

    ext = path.suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise UnsupportedFormatError(
            f'不支持的图片格式 "{path.suffix}"（支持的格式：{supported.upper()}）'
        )

    try:
        img = Image.open(path)
        img.load()
    except Exception as e:
        raise ImageLoadError(f"无法读取图片文件 '{path}': {e}") from e

    # Convert to RGBA for consistent processing
    if img.mode != "RGBA":
        img = img.convert("RGBA")

    return img


def square_canvas(img: Image.Image) -> tuple[Image.Image, int, int]:
    """Pad the shorter sides with transparent pixels to make a square.

    Args:
        img: PIL.Image in RGBA mode.

    Returns:
        Tuple of (square_image, offset_x, offset_y) where offset_x/offset_y
        indicate where the original content is positioned in the square canvas.
    """
    w, h = img.size

    if w == h:
        return img, 0, 0

    size = max(w, h)
    square = Image.new("RGBA", (size, size), (0, 0, 0, 0))

    if w > h:
        # pad top and bottom
        offset_y = (w - h) // 2
        square.paste(img, (0, offset_y))
        return square, 0, offset_y
    else:
        # pad left and right
        offset_x = (h - w) // 2
        square.paste(img, (offset_x, 0))
        return square, offset_x, 0


def _scan_edge(img: Image.Image) -> MarginDetectionResult:
    """Scan four edges to detect transparent margins.

    Scans pixel-by-pixel from each edge inward. A pixel is "valid" when
    its alpha channel value > ALPHA_THRESHOLD (10).

    Returns:
        MarginDetectionResult with pixel distances for each edge.
    """
    w, h = img.size
    pixels = img.load()

    # Top: scan from top row downward
    top = 0
    for y in range(h):
        if any(pixels[x, y][3] > ALPHA_THRESHOLD for x in range(w)):
            break
        top += 1

    # Bottom: scan from bottom row upward
    bottom = 0
    for y in range(h - 1, -1, -1):
        if any(pixels[x, y][3] > ALPHA_THRESHOLD for x in range(w)):
            break
        bottom += 1

    # Left: scan from left column rightward
    left = 0
    for x in range(w):
        if any(pixels[x, y][3] > ALPHA_THRESHOLD for y in range(h)):
            break
        left += 1

    # Right: scan from right column leftward
    right = 0
    for x in range(w - 1, -1, -1):
        if any(pixels[x, y][3] > ALPHA_THRESHOLD for y in range(h)):
            break
        right += 1

    return MarginDetectionResult(top=top, bottom=bottom, left=left, right=right)


def detect_margins(img: Image.Image) -> MarginDetectionResult:
    """Detect transparent margins on a (presumably square) canvas.

    Args:
        img: PIL.Image in RGBA mode.

    Returns:
        MarginDetectionResult with per-side pixel distances.
    """
    return _scan_edge(img)


def crop_to_content(img: Image.Image, safe_margin: int) -> Image.Image:
    """Crop the image by removing the unified safe margin on all sides.

    Args:
        img: PIL.Image in RGBA mode.
        safe_margin: Number of pixels to crop from each edge.

    Returns:
        Cropped PIL.Image in RGBA mode. If safe_margin is 0, returns
        the input image unchanged.
    """
    if safe_margin == 0:
        return img

    size = img.size[0]  # Assume square
    new_size = size - 2 * safe_margin

    if new_size <= 0:
        raise ImageProcessError(
            f"安全边距 ({safe_margin}) 超过了图像尺寸的一半 ({size // 2})，无法裁剪"
        )

    return img.crop((safe_margin, safe_margin, safe_margin + new_size, safe_margin + new_size))
