"""CLI entry point for the App Logo Converter."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src.core.platform import convert_logo
from src.models.types import Platform

__version__ = "0.1.0"


def parse_platforms(value: str) -> list[Platform]:
    """Parse comma-separated platform string into Platform enum list.

    Args:
        value: Comma-separated platform names ("android,ios") or "all".

    Returns:
        List of Platform enum values.

    Raises:
        argparse.ArgumentTypeError: If a platform name is invalid.
    """
    if value.strip().lower() == "all":
        return [Platform.ANDROID, Platform.IOS, Platform.MACOS]

    platforms: list[Platform] = []
    valid_names = {p.value: p for p in Platform}

    for name in value.split(","):
        name = name.strip().lower()
        if name not in valid_names:
            valid_list = ", ".join(valid_names.keys())
            raise argparse.ArgumentTypeError(
                f"无效的平台名 '{name}'。支持的平台：{valid_list}"
            )
        platforms.append(valid_names[name])

    return platforms


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser."""
    parser = argparse.ArgumentParser(
        description="跨平台 App Logo 转换工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "平台规格：\n"
            "  Android  5 个 mipmap 尺寸（48×48 ~ 192×192），安全边距约 10%%\n"
            "  iOS      14 个设备规格（20×20 ~ 1024×1024），安全边距约 5%%\n"
            "  macOS    7 个 PNG 尺寸 + icon.icns，安全边距约 5%%\n"
            "\n"
            "示例：\n"
            "  logo-converter logo.png\n"
            "  logo-converter logo.png --output ~/assets --platform ios,macos --format json\n"
        ),
    )

    parser.add_argument("input", type=str, help="输入 Logo 图片路径（PNG、JPG 或 WebP）")
    parser.add_argument(
        "-o", "--output",
        type=str,
        default=".",
        help="输出目录的父目录路径（默认：当前目录）",
    )
    parser.add_argument(
        "-p", "--platform",
        type=parse_platforms,
        default=None,
        help="目标平台，逗号分隔（android,ios,macos），默认全部",
    )
    parser.add_argument(
        "-f", "--format",
        type=str,
        choices=["text", "json"],
        default="text",
        help="结果摘要输出格式（默认：text）",
    )
    parser.add_argument(
        "--cli",
        action="store_true",
        default=False,
        help="使用 CLI 模式运行（跳过交互式 UI）。默认不启用，启动交互式 UI",
    )
    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"logo-converter {__version__}",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    """Main entry point for the CLI.

    Args:
        argv: Command-line arguments (default: sys.argv[1:]).

    Returns:
        Exit code (0 for success, 1 for input errors, 2 for processing errors).
    """
    parser = build_parser()

    try:
        args = parser.parse_args(argv)
    except argparse.ArgumentTypeError as e:
        print(f"错误：{e}", file=sys.stderr)
        return 1

    try:
        manifest = convert_logo(
            source_path=args.input,
            platforms=args.platform,
            output_base=args.output,
        )

        if args.format == "json":
            print(manifest.to_json())
        else:
            print(manifest.to_text())

        return 0

    except Exception as e:
        print(f"错误：{e}", file=sys.stderr)
        if not isinstance(e, (ValueError, IOError)):
            import traceback
            traceback.print_exc(file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
