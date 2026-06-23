"""Entry point for python -m logo_converter.

Routes to CLI mode when --cli flag is provided, otherwise launches the
interactive UI. Falls back to CLI mode when no graphical environment
is available.
"""
from __future__ import annotations

import sys


def _is_cli_mode(args: list[str]) -> bool:
    """Check if --cli flag is present in arguments."""
    return "--cli" in args


def _run_cli(args: list[str]) -> int:
    """Run in CLI mode."""
    from src.cli import main
    # Remove --cli from args before passing to CLI parser
    cli_args = [a for a in args if a != "--cli"]
    return main(cli_args)


def _run_ui(args: list[str]) -> int:
    """Run in interactive UI mode."""
    try:
        import tkinter  # noqa: F401
    except ImportError:
        print("未检测到图形环境，自动切换到 CLI 模式", file=sys.stderr)
        return _run_cli(args)

    from src.cli import build_parser
    from src.core.canvas import load_image, square_canvas, detect_margins, crop_to_content
    from src.models.types import Platform
    from src.ui.app import AppLogoConverterUI

    # Parse args for initial platform selection and output base
    parser = build_parser()
    try:
        parsed = parser.parse_args(args)
    except Exception:
        parsed = parser.parse_args([])

    # Run US1 pipeline
    try:
        img = load_image(parsed.input)
        square, _, _ = square_canvas(img)
        margins = detect_margins(square)
        pure_content = crop_to_content(square, margins.safe_margin)
    except Exception as e:
        print(f"错误：{e}", file=sys.stderr)
        return 2

    # Launch UI
    app = AppLogoConverterUI(
        source_path=parsed.input,
        pure_content=pure_content,
        platforms=parsed.platform if parsed.platform else [Platform.ANDROID, Platform.IOS, Platform.MACOS],
        output_base=parsed.output,
    )
    app.run()
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]

    if _is_cli_mode(args):
        sys.exit(_run_cli(args))
    else:
        sys.exit(_run_ui(args))
