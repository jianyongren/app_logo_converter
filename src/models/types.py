"""Core type definitions for the logo converter."""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Optional


class Platform(Enum):
    """Target platform for logo conversion."""
    ANDROID = "android"
    IOS = "ios"
    MACOS = "macos"


class ImageFormat(Enum):
    """Supported input image formats."""
    PNG = "PNG"
    JPEG = "JPEG"


# --- Error types ---

class UnsupportedFormatError(ValueError):
    """Raised when the input image format is not supported."""


class ImageLoadError(IOError):
    """Raised when the image file cannot be loaded or is corrupted."""


class ImageProcessError(RuntimeError):
    """Raised when an unexpected error occurs during image processing."""


# --- Processing intermediates ---

@dataclass
class MarginDetectionResult:
    """Result of scanning for transparent margins on a square canvas."""
    top: int
    bottom: int
    left: int
    right: int

    @property
    def safe_margin(self) -> int:
        """The unified safe margin is the minimum of all four sides."""
        return min(self.top, self.bottom, self.left, self.right)


@dataclass
class OutputSize:
    """Specification for a single output resolution."""
    size: int
    directory: str
    filename: str
    safe_margin: int  # safe margin in pixels at this resolution


@dataclass
class PlatformSpec:
    """Specification for a platform's canvas and output requirements."""
    platform: Platform
    max_size: int
    safe_margin_ratio: float
    output_sizes: list[OutputSize] = field(default_factory=list)

    @property
    def safe_margin(self) -> int:
        return int(self.max_size * self.safe_margin_ratio)

    @property
    def content_area(self) -> int:
        return self.max_size - 2 * self.safe_margin


# --- Output types ---

@dataclass
class OutputFile:
    """Record of a single generated output file."""
    platform: Platform
    directory: str
    filename: str
    size: int

    @property
    def path_relative(self) -> str:
        return f"{self.directory}/{self.filename}"


@dataclass
class OutputManifest:
    """Complete result description of a conversion operation."""
    output_dir: Path
    original_copy: Path
    detected_margin: int
    platforms: dict[Platform, list[OutputFile]] = field(default_factory=dict)

    def to_dict(self) -> dict:
        """Serialize to a dictionary suitable for JSON output."""
        return {
            "output_dir": str(self.output_dir),
            "detected_margin": self.detected_margin,
            "original_copy": str(self.original_copy),
            "platforms": {
                p.value: [
                    {
                        "directory": f.directory,
                        "filename": f.filename,
                        "size": f.size,
                    }
                    for f in files
                ]
                for p, files in self.platforms.items()
            },
        }

    def to_json(self) -> str:
        """Serialize to a JSON string."""
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False)

    def to_text(self) -> str:
        """Format as human-readable text summary."""
        lines = []
        lines.append("✓ App Logo 转换完成")
        lines.append(f"  输出目录：{self.output_dir}")
        lines.append(f"  检测安全边距：{self.detected_margin} px")
        lines.append("")

        for platform in Platform:
            files = self.platforms.get(platform, [])
            if not files:
                continue
            platform_label = {
                Platform.ANDROID: "Android",
                Platform.IOS: "iOS",
                Platform.MACOS: "macOS",
            }[platform]
            lines.append(f"  ── {platform_label} ──")
            for f in files:
                lines.append(f"  ✓ {f.directory}/ ({f.size}×{f.size})")
            lines.append("")

        return "\n".join(lines)


# --- Platform specifications constants ---

ANDROID_SPEC = PlatformSpec(
    platform=Platform.ANDROID,
    max_size=192,
    safe_margin_ratio=0.10,
    output_sizes=[
        OutputSize(48, "mipmap-mdpi", "ic_launcher.webp", 5),
        OutputSize(72, "mipmap-hdpi", "ic_launcher.webp", 7),
        OutputSize(96, "mipmap-xhdpi", "ic_launcher.webp", 10),
        OutputSize(144, "mipmap-xxhdpi", "ic_launcher.webp", 15),
        OutputSize(192, "mipmap-xxxhdpi", "ic_launcher.webp", 20),
    ],
)

# Android 圆形图标输出规格（安全边距约为方形的一半，5%）
ANDROID_ROUND_OUTPUT_SIZES = [
    OutputSize(48, "mipmap-mdpi", "ic_launcher_round.webp", 5),
    OutputSize(72, "mipmap-hdpi", "ic_launcher_round.webp", 7),
    OutputSize(96, "mipmap-xhdpi", "ic_launcher_round.webp", 10),
    OutputSize(144, "mipmap-xxhdpi", "ic_launcher_round.webp", 15),
    OutputSize(192, "mipmap-xxxhdpi", "ic_launcher_round.webp", 20),
]

IOS_SPEC = PlatformSpec(
    platform=Platform.IOS,
    max_size=1024,
    safe_margin_ratio=0.05,
    output_sizes=[
        # iPhone notification
        OutputSize(40, "iphone-notification", "icon-20@2x.png", 2),
        OutputSize(60, "iphone-notification", "icon-20@3x.png", 3),
        # iPhone settings
        OutputSize(58, "iphone-settings", "icon-29@2x.png", 3),
        OutputSize(87, "iphone-settings", "icon-29@3x.png", 4),
        # iPhone spotlight
        OutputSize(80, "iphone-spotlight", "icon-40@2x.png", 4),
        OutputSize(120, "iphone-spotlight", "icon-40@3x.png", 6),
        # iPhone app
        OutputSize(120, "iphone-app", "icon-60@2x.png", 6),
        OutputSize(180, "iphone-app", "icon-60@3x.png", 9),
        # iPad notification
        OutputSize(20, "ipad-notification", "icon-20@1x.png", 1),
        OutputSize(40, "ipad-notification", "icon-20@2x.png", 2),
        # iPad settings
        OutputSize(29, "ipad-settings", "icon-29@1x.png", 1),
        OutputSize(58, "ipad-settings", "icon-29@2x.png", 3),
        # iPad spotlight
        OutputSize(40, "ipad-spotlight", "icon-40@1x.png", 2),
        OutputSize(80, "ipad-spotlight", "icon-40@2x.png", 4),
        # iPad app
        OutputSize(76, "ipad-app", "icon-76@1x.png", 4),
        OutputSize(152, "ipad-app", "icon-76@2x.png", 8),
        # iPad Pro app
        OutputSize(167, "ipad-pro-app", "icon-83-5@2x.png", 8),
        # App Store
        OutputSize(1024, "app-store", "icon-1024@1x.png", 51),
    ],
)

MACOS_SPEC = PlatformSpec(
    platform=Platform.MACOS,
    max_size=1024,
    safe_margin_ratio=0.05,
    output_sizes=[
        OutputSize(16, "icon_16x16", "icon_16.png", 1),
        OutputSize(32, "icon_32x32", "icon_32.png", 2),
        OutputSize(64, "icon_64x64", "icon_64.png", 3),
        OutputSize(128, "icon_128x128", "icon_128.png", 6),
        OutputSize(256, "icon_256x256", "icon_256.png", 13),
        OutputSize(512, "icon_512x512", "icon_512.png", 26),
        OutputSize(1024, "icon_1024x1024", "icon_1024.png", 51),
    ],
)

ALL_PLATFORM_SPECS = [ANDROID_SPEC, IOS_SPEC, MACOS_SPEC]
SPEC_BY_PLATFORM = {spec.platform: spec for spec in ALL_PLATFORM_SPECS}
