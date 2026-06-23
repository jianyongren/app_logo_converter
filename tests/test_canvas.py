"""Tests for the canvas image processing pipeline."""
from pathlib import Path

from PIL import Image
import pytest

from src.core.canvas import (
    load_image,
    square_canvas,
    detect_margins,
    crop_to_content,
)
from src.models.types import (
    ImageLoadError,
    UnsupportedFormatError,
    ImageProcessError,
)

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def test_load_png():
    """T007: Loading a valid PNG should return RGBA image."""
    img = load_image(FIXTURES_DIR / "logo-600.png")
    assert img.mode == "RGBA"
    assert img.size == (600, 600)


def test_load_jpg():
    """T007: Loading a JPG should auto-add alpha channel -> RGBA."""
    img = load_image(FIXTURES_DIR / "logo-test.jpg")
    assert img.mode == "RGBA"  # JPG converted to RGBA
    assert img.size == (200, 200)


def test_load_nonexistent():
    """T007: Non-existent file raises ImageLoadError."""
    with pytest.raises(ImageLoadError, match="不存在"):
        load_image(FIXTURES_DIR / "does-not-exist.png")


def test_load_unsupported_format():
    """T007: Unsupported file extension raises UnsupportedFormatError."""
    # Create a temp file with unsupported extension
    bad_path = FIXTURES_DIR / "test.bmp"
    if not bad_path.exists():
        img = Image.new("RGB", (10, 10))
        img.save(str(bad_path))
    with pytest.raises(UnsupportedFormatError, match="不支持的图片格式"):
        load_image(bad_path)
    bad_path.unlink(missing_ok=True)


# --- square_canvas tests ---

def test_square_already_square():
    """T008: An already-square image returns unchanged."""
    img = Image.new("RGBA", (512, 512), (255, 0, 0, 255))
    result, offset_x, offset_y = square_canvas(img)
    assert result.size == (512, 512)
    assert offset_x == 0
    assert offset_y == 0


def test_square_wider_than_tall():
    """T008: Width > Height -> pad top and bottom."""
    img = Image.new("RGBA", (500, 400), (255, 0, 0, 255))
    result, offset_x, offset_y = square_canvas(img)
    assert result.size == (500, 500)
    assert offset_x == 0
    assert offset_y == 50  # (500-400)/2


def test_square_taller_than_wide():
    """T008: Height > Width -> pad left and right."""
    img = Image.new("RGBA", (300, 500), (255, 0, 0, 255))
    result, offset_x, offset_y = square_canvas(img)
    assert result.size == (500, 500)
    assert offset_x == 100  # (500-300)/2
    assert offset_y == 0


def test_square_pixels_are_transparent():
    """T008: Padded pixels should be fully transparent (alpha=0)."""
    img = Image.new("RGBA", (200, 100), (255, 0, 0, 255))
    result, _, offset_y = square_canvas(img)
    pixels = result.load()
    # Check top padded row is transparent
    for x in range(200):
        assert pixels[x, 0][3] == 0
    # Check middle row (in content area) is opaque
    assert pixels[0, offset_y][3] == 255


# --- detect_margins tests ---

def test_detect_margins_50px():
    """T009: 600x600 image with 50px transparent margin on all sides."""
    img = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
    # Fill the inner 500x500 area
    inner = Image.new("RGBA", (500, 500), (255, 100, 0, 255))
    img.paste(inner, (50, 50))

    result = detect_margins(img)
    assert result.top == 50
    assert result.bottom == 50
    assert result.left == 50
    assert result.right == 50
    assert result.safe_margin == 50


def test_detect_margins_no_margin():
    """T009: Fully opaque image should detect 0 margin."""
    img = Image.new("RGBA", (512, 512), (34, 139, 34, 255))
    result = detect_margins(img)
    assert result.top == 0
    assert result.bottom == 0
    assert result.left == 0
    assert result.right == 0
    assert result.safe_margin == 0


def test_detect_margins_asymmetric():
    """T009: Asymmetric margins should return correct per-side values."""
    img = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
    # Content starts at (30, 20) and ends at (170, 160)
    inner = Image.new("RGBA", (140, 140), (100, 100, 100, 255))
    img.paste(inner, (30, 20))

    result = detect_margins(img)
    assert result.top == 20
    assert result.bottom == 40  # 200 - 140 - 20
    assert result.left == 30
    assert result.right == 30  # 200 - 140 - 30
    assert result.safe_margin == 20  # min(20, 40, 30, 30)


def test_detect_margins_irregular_shape():
    """T009: Irregular transparent border (e.g., circular icon)."""
    img = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
    # Draw a white circle in the center
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)
    draw.ellipse([40, 40, 159, 159], fill=(255, 255, 255, 255))

    result = detect_margins(img)
    # The topmost valid pixel is around row 40
    assert result.top >= 38
    assert result.left >= 38
    assert result.safe_margin >= 38


# --- crop_to_content tests ---

def test_crop_with_margin():
    """T010: Crop 600x600 with 50px margin -> 500x500."""
    img = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
    inner = Image.new("RGBA", (500, 500), (255, 100, 0, 255))
    img.paste(inner, (50, 50))

    cropped = crop_to_content(img, 50)
    assert cropped.size == (500, 500)


def test_crop_zero_margin():
    """T010: Zero margin returns the original image unchanged."""
    img = Image.new("RGBA", (512, 512), (255, 0, 0, 255))
    cropped = crop_to_content(img, 0)
    assert cropped.size == (512, 512)


def test_crop_margin_too_large():
    """T010: Margin >= half the image size raises error."""
    img = Image.new("RGBA", (100, 100), (255, 0, 0, 255))
    with pytest.raises(ImageProcessError, match="安全边距"):
        crop_to_content(img, 60)


# --- WebP input tests ---

def test_load_webp_lossless():
    """T049: Lossless WebP should load with alpha channel preserved."""
    img = load_image(FIXTURES_DIR / "logo-600.webp")
    assert img.mode == "RGBA"
    assert img.size == (600, 600)
    # Corner pixels should be transparent (original has 50px transparent margin)
    pixels = img.load()
    assert pixels[0, 0][3] == 0, "Lossless WebP alpha channel should be preserved"


def test_load_webp_lossy():
    """T049: Lossy WebP should auto-add alpha channel (RGB -> RGBA)."""
    img = load_image(FIXTURES_DIR / "logo-600-lossy.webp")
    assert img.mode == "RGBA"
    assert img.size == (600, 600)


def test_webp_pipeline_same_as_png():
    """T049: WebP input processing chain should produce same results as PNG."""
    # Process PNG input
    png_img = load_image(FIXTURES_DIR / "logo-600.png")
    png_square, _, _ = square_canvas(png_img)
    png_margin = detect_margins(png_square)
    png_cropped = crop_to_content(png_square, png_margin.safe_margin)

    # Process lossless WebP input
    webp_img = load_image(FIXTURES_DIR / "logo-600.webp")
    webp_square, _, _ = square_canvas(webp_img)
    webp_margin = detect_margins(webp_square)
    webp_cropped = crop_to_content(webp_square, webp_margin.safe_margin)

    # Results should be identical
    assert png_margin.safe_margin == webp_margin.safe_margin
    assert png_cropped.size == webp_cropped.size


def test_webp_lossy_pipeline_produces_output():
    """T049: Lossy WebP input should complete the full processing chain."""
    img = load_image(FIXTURES_DIR / "logo-600-lossy.webp")
    square, _, _ = square_canvas(img)
    margin = detect_margins(square)
    cropped = crop_to_content(square, margin.safe_margin)
    assert cropped.mode == "RGBA"
    assert cropped.size[0] > 0 and cropped.size[1] > 0


# --- Integration test from US1 acceptance criteria ---

def test_full_pipeline_us1_acceptance1():
    """Integration: 600x600 with 50px margin should detect 50px, crop to 500x500."""
    img = Image.new("RGBA", (600, 600), (0, 0, 0, 0))
    inner = Image.new("RGBA", (500, 500), (255, 100, 0, 255))
    img.paste(inner, (50, 50))

    result = detect_margins(img)
    assert result.safe_margin == 50

    cropped = crop_to_content(img, result.safe_margin)
    assert cropped.size == (500, 500)
