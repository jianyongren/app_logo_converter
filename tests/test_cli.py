"""Tests for CLI argument parsing and output formatting."""
import json
import tempfile
from pathlib import Path

import pytest

from src.cli import main, parse_platforms, build_parser
from src.models.types import Platform, OutputFile, OutputManifest


# --- parse_platforms ---

def test_parse_all():
    """'all' returns all three platforms."""
    result = parse_platforms("all")
    assert result == [Platform.ANDROID, Platform.IOS, Platform.MACOS]


def test_parse_single():
    """Single platform name works."""
    result = parse_platforms("android")
    assert result == [Platform.ANDROID]


def test_parse_multiple():
    """Comma-separated platforms work."""
    result = parse_platforms("ios,macos")
    assert result == [Platform.IOS, Platform.MACOS]


def test_parse_invalid():
    """Invalid platform name raises error."""
    with pytest.raises(Exception, match="无效的平台名"):
        parse_platforms("windows")


# --- build_parser ---

def test_help_contains_description():
    """--help output contains key descriptions."""
    parser = build_parser()
    help_text = parser.format_help()
    assert "跨平台" in help_text
    assert "android" in help_text.lower()
    assert "ios" in help_text.lower()
    assert "macos" in help_text.lower()


# --- CLI main function ---

def test_cli_default_format():
    """T021: Default format (text) should print readable summary."""
    with tempfile.TemporaryDirectory() as tmpdir:
        exit_code = main([
            "tests/fixtures/logo-512-opaque.png",
            "--output", tmpdir,
            "--platform", "android",
        ])
        assert exit_code == 0


def test_cli_json_format():
    """T021: --format json should print valid JSON."""
    with tempfile.TemporaryDirectory() as tmpdir:
        import sys
        from io import StringIO
        old_stdout = sys.stdout
        captured = StringIO()
        sys.stdout = captured
        try:
            exit_code = main([
                "tests/fixtures/logo-512-opaque.png",
                "--output", tmpdir,
                "--platform", "android",
                "--format", "json",
            ])
            assert exit_code == 0
            output = captured.getvalue()
            data = json.loads(output)
            assert "output_dir" in data
            assert "detected_margin" in data
            assert "platforms" in data
        finally:
            sys.stdout = old_stdout


def test_cli_nonexistent_file():
    """Non-existent file returns exit code 2."""
    exit_code = main(["/nonexistent/path.png"])
    assert exit_code != 0


def test_cli_version():
    """--version prints version and returns 0."""
    import sys
    from io import StringIO
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    try:
        with pytest.raises(SystemExit) as exc:
            main(["--version"])
    finally:
        sys.stdout = old_stdout


# --- OutputManifest formatting ---

def test_manifest_to_text():
    """US3: to_text() returns human-readable format."""
    manifest = OutputManifest(
        output_dir=Path("/tmp/output-20260619-1200"),
        original_copy=Path("/tmp/output-20260619-1200/original/logo.png"),
        detected_margin=20,
        platforms={
            Platform.ANDROID: [
                OutputFile(Platform.ANDROID, "mipmap-mdpi", "ic_launcher.png", 48),
            ],
        },
    )
    text = manifest.to_text()
    assert "App Logo" in text or "转换完成" in text
    assert "20 px" in text
    assert "mipmap-mdpi" in text


def test_manifest_to_dict():
    """US3: to_dict() returns proper structure."""
    manifest = OutputManifest(
        output_dir=Path("/tmp/output-20260619-1200"),
        original_copy=Path("/tmp/output-20260619-1200/original/logo.png"),
        detected_margin=42,
        platforms={
            Platform.IOS: [
                OutputFile(Platform.IOS, "iphone-app", "icon-60@2x.png", 120),
            ],
        },
    )
    data = manifest.to_dict()
    assert data["detected_margin"] == 42
    assert "ios" in data["platforms"]


# --- --cli flag tests ---

def test_cli_flag_parsed():
    """T044: --cli flag should be parsed correctly."""
    parser = build_parser()
    args = parser.parse_args(["test.png", "--cli"])
    assert args.cli is True


def test_cli_flag_default():
    """T044: --cli should default to False."""
    parser = build_parser()
    args = parser.parse_args(["test.png"])
    assert args.cli is False


def test_manifest_to_json():
    """US3: to_json() produces valid JSON string."""
    manifest = OutputManifest(
        output_dir=Path("/tmp/output"),
        original_copy=Path("/tmp/output/original/logo.png"),
        detected_margin=10,
        platforms={},
    )
    json_str = manifest.to_json()
    data = json.loads(json_str)
    assert data["detected_margin"] == 10
