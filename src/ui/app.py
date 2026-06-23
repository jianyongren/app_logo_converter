"""Main application window for the interactive logo converter UI.

Layout (spec):
  Row 0: Info bar (file name, dimensions)
  Row 1: Target platform checkboxes
  Row 2: Sync/independent adjustment mode toggle
  Row 3: Preview panels (left square, right round)
  Row 4: Scale slider(s) — sync: one full-width; independent: one under each panel
  Row 5: Action buttons (Reset, Export)
"""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox
from pathlib import Path
from typing import Optional

from PIL import Image

from src.models.types import Platform
from src.ui.preview import PreviewPanel

SCALE_MIN = 50
SCALE_MAX = 150
SCALE_DEFAULT = 100


class AppLogoConverterUI:
    """Main application class for the logo converter UI."""

    def __init__(
        self,
        source_path: str,
        pure_content: Image.Image,
        platforms: Optional[list[Platform]] = None,
        output_base: str = ".",
    ):
        self.source_path = source_path
        self._pure_content = pure_content
        self._output_base = output_base

        self.root = tk.Tk()
        self.root.title("App Logo Converter")
        self.root.geometry("720x560")
        self.root.resizable(True, True)

        # State
        self._platform_vars: dict[Platform, tk.BooleanVar] = {}
        self._sync_var = tk.BooleanVar(value=True)
        self._square_scale_var = tk.DoubleVar(value=SCALE_DEFAULT)
        self._round_scale_var = tk.DoubleVar(value=SCALE_DEFAULT)

        # Row 0: Info
        self._build_info_bar()

        # Row 1: Platform checkboxes
        self._build_platform_row(platforms)

        # Row 2: Mode toggle
        self._build_mode_row()

        # Row 3: Preview panels
        self._build_preview_area()

        # Row 4: Slider(s)
        self._slider_frame = tk.Frame(self.root)
        self._slider_frame.pack(fill=tk.X, padx=8, pady=(0, 0))
        self._square_slider_frame: tk.Frame | None = None
        self._round_slider_frame: tk.Frame | None = None
        self._sync_slider_frame: tk.Frame | None = None
        self._square_label: tk.Label | None = None
        self._round_label: tk.Label | None = None
        self._sync_label: tk.Label | None = None
        self._sync_scale: tk.Scale | None = None
        self._build_sliders()

        # Row 5: Action buttons
        self._build_action_row()

        # Load content
        self.square_preview.set_content(pure_content)
        self.round_preview.set_content(pure_content)

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    # ================================================================
    # Row 0: Info bar
    # ================================================================

    def _build_info_bar(self) -> None:
        info = tk.Frame(self.root, relief=tk.GROOVE, bd=1)
        info.pack(fill=tk.X, padx=4, pady=(4, 0))
        source_name = Path(self.source_path).name
        w, h = self._pure_content.size
        tk.Label(
            info, text=f"File: {source_name}  │  原始: {w}×{h} px",
            font=("", 13), pady=4,
        ).pack()

    # ================================================================
    # Row 1: Platform checkboxes
    # ================================================================

    def _build_platform_row(self, platforms: Optional[list[Platform]]) -> None:
        row = tk.Frame(self.root)
        row.pack(fill=tk.X, padx=8, pady=(4, 0))

        tk.Label(row, text="目标平台:", font=("", 13)).pack(side=tk.LEFT, padx=(0, 8))
        for platform in Platform:
            var = tk.BooleanVar(
                value=(platforms is None or platform in platforms)
            )
            self._platform_vars[platform] = var
            tk.Checkbutton(
                row, text=platform.value.capitalize(), variable=var,
            ).pack(side=tk.LEFT, padx=4)

    # ================================================================
    # Row 2: Mode toggle
    # ================================================================

    def _build_mode_row(self) -> None:
        row = tk.Frame(self.root)
        row.pack(fill=tk.X, padx=8, pady=(2, 0))

        tk.Label(row, text="调整模式:", font=("", 13)).pack(side=tk.LEFT, padx=(0, 4))
        tk.Radiobutton(
            row, text="同步", variable=self._sync_var, value=True,
            command=self._on_mode_changed,
        ).pack(side=tk.LEFT, padx=2)
        tk.Radiobutton(
            row, text="独立", variable=self._sync_var, value=False,
            command=self._on_mode_changed,
        ).pack(side=tk.LEFT, padx=2)

    # ================================================================
    # Row 3: Preview panels
    # ================================================================

    def _build_preview_area(self) -> None:
        outer = tk.Frame(self.root)
        outer.pack(fill=tk.X, padx=8, pady=(4, 0))

        left = tk.Frame(outer)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 4))

        self.square_preview = PreviewPanel(left, is_round=False)
        self.square_preview.pack(fill=tk.BOTH, expand=True)
        self.square_preview.bind("<<OffsetChanged>>", self._on_offset_changed)

        # Separator with fixed height matching preview canvas
        sep = tk.Frame(outer, width=2, bg="#cccccc", height=PreviewPanel.PREVIEW_SIZE)
        sep.pack(side=tk.LEFT, fill=tk.Y, padx=4)
        sep.pack_propagate(False)

        right = tk.Frame(outer)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(4, 0))

        self.round_preview = PreviewPanel(right, is_round=True)
        self.round_preview.pack(fill=tk.BOTH, expand=True)
        self.round_preview.bind("<<OffsetChanged>>", self._on_offset_changed)

    # ================================================================
    # Row 4: Slider(s)
    # ================================================================

    def _build_sliders(self) -> None:
        """(Re)build slider row based on current sync mode."""
        # Clear existing
        for child in self._slider_frame.winfo_children():
            child.destroy()
        self._square_slider_frame = None
        self._round_slider_frame = None
        self._sync_slider_frame = None

        if self._sync_var.get():
            # Sync mode: one full-width slider
            self._sync_slider_frame = tk.Frame(self._slider_frame)
            self._sync_slider_frame.pack(fill=tk.X)

            tk.Label(
                self._sync_slider_frame, text="缩放比例:", font=("", 13),
            ).pack(side=tk.LEFT, padx=(0, 4))

            self._sync_scale = tk.Scale(
                self._sync_slider_frame,
                from_=SCALE_MIN, to=SCALE_MAX, orient=tk.HORIZONTAL,
                variable=self._square_scale_var, resolution=1,
                command=self._on_sync_scale_changed,
            )
            self._sync_scale.pack(side=tk.LEFT, fill=tk.X, expand=True)

            self._sync_label = tk.Label(
                self._sync_slider_frame,
                text=f"{int(self._square_scale_var.get())}%",
                width=5, font=("", 13),
            )
            self._sync_label.pack(side=tk.LEFT)  # no extra padding here

            # Keep round in sync
            self._round_scale_var.set(self._square_scale_var.get())
        else:
            # Independent mode: two sliders side by side
            # --- Left (square) ---
            self._square_slider_frame = tk.Frame(self._slider_frame)
            self._square_slider_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 4))

            tk.Label(
                self._square_slider_frame, text="方形缩放:", font=("", 13),
            ).pack(side=tk.LEFT, padx=(0, 2))
            tk.Scale(
                self._square_slider_frame,
                from_=SCALE_MIN, to=SCALE_MAX, orient=tk.HORIZONTAL,
                variable=self._square_scale_var, resolution=1,
                command=lambda v: self._on_scale_changed("square", float(v)),
            ).pack(side=tk.LEFT, fill=tk.X, expand=True)
            self._square_label = tk.Label(
                self._square_slider_frame,
                text=f"{int(self._square_scale_var.get())}%", width=5,
            )
            self._square_label.pack(side=tk.LEFT)

            # --- Right (round) ---
            self._round_slider_frame = tk.Frame(self._slider_frame)
            self._round_slider_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(4, 0))

            tk.Label(
                self._round_slider_frame, text="圆形缩放:", font=("", 13),
            ).pack(side=tk.LEFT, padx=(0, 2))
            tk.Scale(
                self._round_slider_frame,
                from_=SCALE_MIN, to=SCALE_MAX, orient=tk.HORIZONTAL,
                variable=self._round_scale_var, resolution=1,
                command=lambda v: self._on_scale_changed("round", float(v)),
            ).pack(side=tk.LEFT, fill=tk.X, expand=True)
            self._round_label = tk.Label(
                self._round_slider_frame,
                text=f"{int(self._round_scale_var.get())}%", width=5,
            )
            self._round_label.pack(side=tk.LEFT)

    # ================================================================
    # Row 5: Action buttons
    # ================================================================

    def _build_action_row(self) -> None:
        row = tk.Frame(self.root)
        row.pack(fill=tk.X, pady=(4, 8))

        # Center the buttons
        inner = tk.Frame(row)
        inner.pack(anchor=tk.CENTER)

        tk.Button(inner, text="重置", command=self._do_reset, width=8).pack(
            side=tk.LEFT, padx=4
        )
        tk.Button(inner, text="导出", command=self._do_export, width=8).pack(
            side=tk.LEFT, padx=4
        )

    # ================================================================
    # Event Handlers
    # ================================================================

    def _on_sync_scale_changed(self, value: str) -> None:
        """Sync-mode slider changed. Updates both square & round scale."""
        v = float(value)
        self._round_scale_var.set(v)
        if self._sync_label:
            self._sync_label.config(text=f"{int(v)}%")
        self.square_preview.set_scale(v / 100.0)
        self.round_preview.set_scale(v / 100.0)

    def _on_scale_changed(self, which: str, value: float) -> None:
        """Independent-mode scale change. Updates label and preview."""
        if which == "square" and self._square_label:
            self._square_label.config(text=f"{int(value)}%")
        elif which == "round" and self._round_label:
            self._round_label.config(text=f"{int(value)}%")
        if which == "square":
            self.square_preview.set_scale(value / 100.0)
        else:
            self.round_preview.set_scale(value / 100.0)

    def _on_mode_changed(self) -> None:
        """Rebuild sliders when mode toggles."""
        if self._sync_var.get():
            # Switching to sync: bring round scale in line with square
            self._round_scale_var.set(self._square_scale_var.get())
            self.round_preview.set_offset(
                self.square_preview.offset_x, self.square_preview.offset_y
            )
        # else: independent keeps current values

        self._build_sliders()
        self._slider_frame.update_idletasks()
        self._update_previews()

    def _on_offset_changed(self, event: tk.Event) -> None:
        if self._sync_var.get():
            src = event.widget
            if src is self.square_preview:
                self.round_preview.set_offset(
                    self.square_preview.offset_x, self.square_preview.offset_y
                )
            else:
                self.square_preview.set_offset(
                    self.round_preview.offset_x, self.round_preview.offset_y
                )

    def _update_previews(self) -> None:
        self.square_preview.set_scale(self._square_scale_var.get() / 100.0)
        self.round_preview.set_scale(self._round_scale_var.get() / 100.0)

    # ================================================================
    # Actions
    # ================================================================

    def _do_reset(self) -> None:
        self._square_scale_var.set(SCALE_DEFAULT)
        self._round_scale_var.set(SCALE_DEFAULT)
        self._sync_var.set(True)
        self._build_sliders()
        self._slider_frame.update_idletasks()
        self.square_preview.scale = 1.0
        self.square_preview.offset_x = 0
        self.square_preview.offset_y = 0
        self.square_preview._redraw()
        self.round_preview.scale = 1.0
        self.round_preview.offset_x = 0
        self.round_preview.offset_y = 0
        self.round_preview._redraw()

    def _do_export(self) -> None:
        selected = [p for p, v in self._platform_vars.items() if v.get()]
        if not selected:
            messagebox.showwarning("未选择平台", "请至少选择一个目标平台后再导出。")
            return

        try:
            from src.core.platform import (
                create_output_directory, compute_adjusted_content,
                render_android, render_ios, render_macos,
            )
            from src.core.icns import generate_icns
            from src.models.types import OutputManifest, MACOS_SPEC

            sq_scale = self._square_scale_var.get() / 100.0
            rd_scale = self._round_scale_var.get() / 100.0
            sq_ox = self.square_preview.offset_x
            sq_oy = self.square_preview.offset_y
            rd_ox = self.round_preview.offset_x
            rd_oy = self.round_preview.offset_y

            output_dir, orig = create_output_directory(
                self._output_base, self.source_path
            )
            manifest = OutputManifest(
                output_dir=output_dir, original_copy=orig, detected_margin=0,
            )

            for platform in selected:
                if platform == Platform.ANDROID:
                    files = render_android(
                        self._pure_content, output_dir,
                        square_scale=sq_scale,
                        square_offset_x=sq_ox, square_offset_y=sq_oy,
                        round_scale=rd_scale,
                        round_offset_x=rd_ox, round_offset_y=rd_oy,
                    )
                elif platform == Platform.IOS:
                    files = render_ios(
                        self._pure_content, output_dir,
                        scale=sq_scale, offset_x=sq_ox, offset_y=sq_oy,
                    )
                elif platform == Platform.MACOS:
                    files = render_macos(
                        self._pure_content, output_dir,
                        scale=sq_scale, offset_x=sq_ox, offset_y=sq_oy,
                    )
                    eff = compute_adjusted_content(
                        self._pure_content, MACOS_SPEC.content_area,
                        scale=sq_scale, offset_x=sq_ox, offset_y=sq_oy,
                    )
                    icns = generate_icns(eff, output_dir / "macos")
                    files.append(icns)
                manifest.platforms[platform] = files

            messagebox.showinfo(
                "导出完成",
                f"已导出到 {output_dir}/\n"
                f"方形缩放: {int(sq_scale * 100)}%\n"
                f"圆形缩放: {int(rd_scale * 100)}%",
            )
        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("导出失败", str(e))

    def _on_close(self) -> None:
        self.root.destroy()

    def run(self) -> None:
        self.root.mainloop()
