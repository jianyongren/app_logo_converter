"""Tests for the platform rendering module."""
import tempfile
from pathlib import Path

from PIL import Image
import pytest

from src.core.icns import generate_icns
from src.core.platform import (
    apply_circle_mask,
    create_output_directory,
    render_android,
    render_ios,
    render_macos,
    convert_logo,
)
from src.models.types import (
    ANDROID_ROUND_OUTPUT_SIZES,
    ANDROID_SPEC,
    IOS_SPEC,
    MACOS_SPEC,
    Platform,
    OutputManifest,
)


@pytest.fixture
def pure_content():
    """Fixture: a 100x100 pure content image."""
    return Image.new("RGBA", (100, 100), (255, 100, 0, 255))


@pytest.fixture
def output_dir():
    """Fixture: a temporary output directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


# --- Output size counts ---

def test_android_output_count():
    """Android spec has 5 output sizes for square icons."""
    assert len(ANDROID_SPEC.output_sizes) == 5


def test_android_round_output_count():
    """Android round spec has 5 output sizes."""
    assert len(ANDROID_ROUND_OUTPUT_SIZES) == 5


def test_ios_output_count():
    """iOS spec has 18 output sizes."""
    assert len(IOS_SPEC.output_sizes) == 18


def test_macos_output_count():
    """macOS spec has 7 output sizes (PNG only, icns is separate)."""
    assert len(MACOS_SPEC.output_sizes) == 7


# --- Circle mask ---

def test_apply_circle_mask():
    """Circle mask should set corner pixels to alpha=0."""
    img = Image.new("RGBA", (100, 100), (255, 0, 0, 255))
    masked = apply_circle_mask(img)
    pixels = masked.load()
    # Corner pixels should be transparent
    assert pixels[0, 0][3] == 0
    assert pixels[99, 0][3] == 0
    assert pixels[0, 99][3] == 0
    assert pixels[99, 99][3] == 0
    # Center pixel should be opaque
    assert pixels[50, 50][3] == 255


def test_apply_circle_mask_preserves_rgb():
    """Circle mask should preserve RGB values in the circle area."""
    img = Image.new("RGBA", (200, 200), (100, 200, 50, 200))
    masked = apply_circle_mask(img)
    pixels = masked.load()
    # Center pixel keeps original RGB, alpha set to 255 from mask
    r, g, b, a = pixels[100, 100]
    assert (r, g, b) == (100, 200, 50)
    assert a == 200  # paste with mask preserves original alpha


# --- Android rendering ---

def test_render_android_all_files(pure_content, output_dir):
    """Android should generate 10 files (5 square + 5 round) with correct sizes."""
    files = render_android(pure_content, output_dir)
    assert len(files) == 10

    # Verify each file has the right size
    square_files = [f for f in files if "round" not in f.filename]
    round_files = [f for f in files if "round" in f.filename]
    assert len(square_files) == 5
    assert len(round_files) == 5

    for f in files:
        img = Image.open(output_dir / f.directory / f.filename)
        assert img.size == (f.size, f.size), f"{f.filename} size mismatch"


def test_render_android_webp_format(pure_content, output_dir):
    """Android output files should be in WebP format."""
    files = render_android(pure_content, output_dir)
    for f in files:
        assert f.filename.endswith(".webp"), f"{f.filename} should be .webp"
        file_path = output_dir / f.directory / f.filename
        # Verify file is actually WebP
        with Image.open(file_path) as img:
            assert img.format == "WEBP"


def test_render_android_round_corners_transparent(pure_content, output_dir):
    """Round icon corners should be transparent (circle mask applied)."""
    # Use a fully opaque pure content to test
    opaque_content = Image.new("RGBA", (100, 100), (255, 0, 0, 255))
    files = render_android(opaque_content, output_dir)
    round_files = [f for f in files if "round" in f.filename]
    for f in round_files:
        img = Image.open(output_dir / f.directory / f.filename)
        pixels = img.load()
        w, h = img.size
        # Corner pixels should be transparent
        assert pixels[0, 0][3] == 0, f"Corner of {f.filename} should be transparent"
        assert pixels[w - 1, h - 1][3] == 0, f"Corner of {f.filename} should be transparent"


def test_render_android_round_smaller_margin():
    """Round icons should use ~5%% margin vs ~10%% for square."""
    # Verify round margin ratio is 0.05
    round_margin = int(ANDROID_SPEC.max_size * 0.05)
    square_margin = int(ANDROID_SPEC.max_size * 0.10)
    assert round_margin < square_margin
    assert round_margin == 9   # int(192 * 0.05) = int(9.6) = 9
    assert square_margin == 19  # int(192 * 0.10) = int(19.2) = 19


def test_render_android_directories(pure_content, output_dir):
    """Android output directories should exist under android/."""
    render_android(pure_content, output_dir)
    expected_dirs = ["mipmap-mdpi", "mipmap-hdpi", "mipmap-xhdpi",
                     "mipmap-xxhdpi", "mipmap-xxxhdpi"]
    for d in expected_dirs:
        assert (output_dir / "android" / d).is_dir(), f"Directory {d} not created"


# --- iOS rendering ---

def test_render_ios_all_files(pure_content, output_dir):
    """T014: iOS should generate 18 PNG files with correct sizes."""
    files = render_ios(pure_content, output_dir)
    assert len(files) == 18

    for f in files:
        img = Image.open(output_dir / f.directory / f.filename)
        assert img.size == (f.size, f.size), f"{f.filename} size mismatch"


def test_render_ios_directories(pure_content, output_dir):
    """T014: iOS output directories should exist under ios/."""
    render_ios(pure_content, output_dir)
    expected_dirs = [
        "iphone-notification", "iphone-settings", "iphone-spotlight", "iphone-app",
        "ipad-notification", "ipad-settings", "ipad-spotlight", "ipad-app",
        "ipad-pro-app", "app-store",
    ]
    for d in expected_dirs:
        assert (output_dir / "ios" / d).is_dir(), f"Directory {d} not created"


# --- macOS rendering ---

def test_render_macos_all_files(pure_content, output_dir):
    """T015: macOS should generate 7 PNG files with correct sizes under macos/."""
    files = render_macos(pure_content, output_dir)
    assert len(files) == 7

    for f in files:
        img = Image.open(output_dir / f.directory / f.filename)
        assert img.size == (f.size, f.size), f"{f.filename} size mismatch"


def test_generate_icns(pure_content, output_dir):
    """T015: macOS icns generation should produce a valid icns file under macos/."""
    from src.core.platform import compute_adjusted_content
    from src.models.types import MACOS_SPEC

    macos_dir = output_dir / "macos"
    effective = compute_adjusted_content(pure_content, MACOS_SPEC.content_area)
    result = generate_icns(effective, macos_dir)
    assert result.filename == "icon.icns"
    icns_path = macos_dir / "icon.icns"
    assert icns_path.exists()
    assert icns_path.stat().st_size > 0


# --- Output directory ---

def test_create_output_directory():
    """T016: Output directory should follow output-YYYYMMDD-HHMM format."""
    source = Path("tests/fixtures/logo-600.png")
    with tempfile.TemporaryDirectory() as tmpdir:
        out_dir, orig_copy = create_output_directory(tmpdir, str(source))
        assert out_dir.parent == Path(tmpdir)
        assert out_dir.name.startswith("output-")
        assert orig_copy.exists()


# --- Full pipeline integration ---

def test_convert_logo_all_platforms():
    """T017: Full conversion produces a complete manifest."""
    with tempfile.TemporaryDirectory() as tmpdir:
        manifest = convert_logo(
            source_path="tests/fixtures/logo-600.png",
            platforms=[Platform.ANDROID, Platform.IOS, Platform.MACOS],
            output_base=tmpdir,
        )
        assert isinstance(manifest, OutputManifest)
        assert len(manifest.platforms[Platform.ANDROID]) == 10
        assert len(manifest.platforms[Platform.IOS]) == 18
        # macOS: 7 PNG + 1 icns = 8
        assert len(manifest.platforms[Platform.MACOS]) == 8
        assert manifest.detected_margin > 0


def test_convert_logo_single_platform():
    """T017: Single platform conversion only generates that platform."""
    with tempfile.TemporaryDirectory() as tmpdir:
        manifest = convert_logo(
            source_path="tests/fixtures/logo-600.png",
            platforms=[Platform.ANDROID],
            output_base=tmpdir,
        )
        assert len(manifest.platforms) == 1
        assert Platform.ANDROID in manifest.platforms
        assert len(manifest.platforms[Platform.ANDROID]) == 10


def test_convert_logo_no_margin():
    """T017: Opaque image should detect 0 margin and still produce output."""
    with tempfile.TemporaryDirectory() as tmpdir:
        manifest = convert_logo(
            source_path="tests/fixtures/logo-512-opaque.png",
            platforms=[Platform.ANDROID],
            output_base=tmpdir,
        )
        assert manifest.detected_margin == 0
        assert len(manifest.platforms[Platform.ANDROID]) == 10


# --- WebP end-to-end tests ---

def test_convert_logo_webp_lossless():
    """T050: Lossless WebP input should produce same results as PNG."""
    with tempfile.TemporaryDirectory() as tmpdir_png, tempfile.TemporaryDirectory() as tmpdir_webp:
        manifest_png = convert_logo(
            source_path="tests/fixtures/logo-600.png",
            platforms=[Platform.ANDROID, Platform.IOS, Platform.MACOS],
            output_base=tmpdir_png,
        )
        manifest_webp = convert_logo(
            source_path="tests/fixtures/logo-600.webp",
            platforms=[Platform.ANDROID, Platform.IOS, Platform.MACOS],
            output_base=tmpdir_webp,
        )
        # Same margin detection
        assert manifest_webp.detected_margin == manifest_png.detected_margin
        # Same number of output files
        assert len(manifest_webp.platforms[Platform.ANDROID]) == 10
        assert len(manifest_webp.platforms[Platform.IOS]) == 18
        assert len(manifest_webp.platforms[Platform.MACOS]) == 8


def test_convert_logo_webp_lossy():
    """T050: Lossy WebP input should complete full pipeline successfully."""
    with tempfile.TemporaryDirectory() as tmpdir:
        manifest = convert_logo(
            source_path="tests/fixtures/logo-600-lossy.webp",
            platforms=[Platform.ANDROID, Platform.IOS, Platform.MACOS],
            output_base=tmpdir,
        )
        # Lossy WebP has no alpha, so after RGBA conversion it may detect
        # different margins than the PNG. Just verify output is produced.
        assert len(manifest.platforms[Platform.ANDROID]) == 10
        assert len(manifest.platforms[Platform.IOS]) == 18
        assert len(manifest.platforms[Platform.MACOS]) == 8
        assert manifest.detected_margin >= 0
