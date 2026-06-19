"""Tests for the platform rendering module."""
import tempfile
from pathlib import Path

from PIL import Image
import pytest

from src.core.icns import generate_icns
from src.core.platform import (
    create_output_directory,
    render_android,
    render_ios,
    render_macos,
    convert_logo,
)
from src.models.types import (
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
    """Android spec has 5 output sizes."""
    assert len(ANDROID_SPEC.output_sizes) == 5


def test_ios_output_count():
    """iOS spec has 18 output sizes."""
    assert len(IOS_SPEC.output_sizes) == 18


def test_macos_output_count():
    """macOS spec has 7 output sizes (PNG only, icns is separate)."""
    assert len(MACOS_SPEC.output_sizes) == 7


# --- Android rendering ---

def test_render_android_all_files(pure_content, output_dir):
    """T013: Android should generate 5 PNG files with correct sizes."""
    files = render_android(pure_content, output_dir)
    assert len(files) == 5

    # Verify each file has the right size under android/ subdirectory
    for f in files:
        img = Image.open(output_dir / f.directory / f.filename)
        assert img.size == (f.size, f.size), f"{f.filename} size mismatch"


def test_render_android_directories(pure_content, output_dir):
    """T013: Android output directories should exist under android/."""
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
    macos_dir = output_dir / "macos"
    result = generate_icns(pure_content, macos_dir)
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
        assert len(manifest.platforms[Platform.ANDROID]) == 5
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


def test_convert_logo_no_margin():
    """T017: Opaque image should detect 0 margin and still produce output."""
    with tempfile.TemporaryDirectory() as tmpdir:
        manifest = convert_logo(
            source_path="tests/fixtures/logo-512-opaque.png",
            platforms=[Platform.ANDROID],
            output_base=tmpdir,
        )
        assert manifest.detected_margin == 0
        assert len(manifest.platforms[Platform.ANDROID]) == 5
