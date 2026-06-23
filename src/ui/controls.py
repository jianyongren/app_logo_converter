"""Control panel with sync/independent toggle, platform checkboxes, and scale slider."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox

from src.models.types import Platform


SCALE_MIN = 50   # percentage
SCALE_MAX = 150  # percentage
SCALE_DEFAULT = 100


class ControlPanel(tk.Frame):
    """Control panel for the logo converter UI.

    Provides sync/independent toggle, platform checkboxes,
    scale slider, reset button, and export button.
    """

    def __init__(self, parent, on_export=None, on_reset=None, **kwargs):
        super().__init__(parent, **kwargs)
        self._on_export = on_export
        self._on_reset = on_reset
        self._sync_var = tk.BooleanVar(value=True)
        self._square_scale_var = tk.DoubleVar(value=SCALE_DEFAULT)
        self._round_scale_var = tk.DoubleVar(value=SCALE_DEFAULT)
        self._platform_vars: dict[Platform, tk.BooleanVar] = {}

        self._build_platform_row()
        self._build_mode_row()
        self._build_slider_row()
        self._build_action_row()

    def _build_platform_row(self) -> None:
        """Build platform checkbox row."""
        row = tk.Frame(self)
        row.pack(fill=tk.X, pady=(4, 2))

        tk.Label(row, text="目标平台:", font=("", 10)).pack(side=tk.LEFT, padx=(4, 8))

        for platform in Platform:
            var = tk.BooleanVar(value=True)
            self._platform_vars[platform] = var
            cb = tk.Checkbutton(
                row, text=platform.value.capitalize(), variable=var
            )
            cb.pack(side=tk.LEFT, padx=4)

    def _build_mode_row(self) -> None:
        """Build sync/independent toggle row."""
        row = tk.Frame(self)
        row.pack(fill=tk.X, pady=(2, 2))

        tk.Label(row, text="调整模式:", font=("", 10)).pack(side=tk.LEFT, padx=(4, 8))

        self._sync_rb = tk.Radiobutton(
            row, text="同步", variable=self._sync_var, value=True,
            command=self._on_mode_changed,
        )
        self._sync_rb.pack(side=tk.LEFT, padx=4)

        self._indep_rb = tk.Radiobutton(
            row, text="独立", variable=self._sync_var, value=False,
            command=self._on_mode_changed,
        )
        self._indep_rb.pack(side=tk.LEFT, padx=4)

    def _build_slider_row(self) -> None:
        """Build scale slider row."""
        # Square slider (shown in independent mode)
        sf = tk.Frame(self)
        sf.pack(fill=tk.X, pady=(2, 2))
        tk.Label(sf, text="方形缩放:", font=("", 9)).pack(side=tk.LEFT, padx=(4, 4))
        self._square_scale = tk.Scale(
            sf, from_=SCALE_MIN, to=SCALE_MAX, orient=tk.HORIZONTAL,
            variable=self._square_scale_var, resolution=1,
            command=lambda v: self._on_scale_changed("square", float(v)),
        )
        self._square_scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 4))
        self._square_label = tk.Label(sf, text=f"{SCALE_DEFAULT}%", width=5)
        self._square_label.pack(side=tk.LEFT)

        # Round slider (shown in independent mode)
        rf = tk.Frame(self)
        rf.pack(fill=tk.X, pady=(2, 2))
        tk.Label(rf, text="圆形缩放:", font=("", 9)).pack(side=tk.LEFT, padx=(4, 4))
        self._round_scale = tk.Scale(
            rf, from_=SCALE_MIN, to=SCALE_MAX, orient=tk.HORIZONTAL,
            variable=self._round_scale_var, resolution=1,
            command=lambda v: self._on_scale_changed("round", float(v)),
        )
        self._round_scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 4))
        self._round_label = tk.Label(rf, text=f"{SCALE_DEFAULT}%", width=5)
        self._round_label.pack(side=tk.LEFT)

        # Show/hide based on mode
        self._update_slider_visibility()

    def _build_action_row(self) -> None:
        """Build action buttons row."""
        row = tk.Frame(self)
        row.pack(fill=tk.X, pady=(8, 4))

        reset_btn = tk.Button(
            row, text="重置", command=self._do_reset, width=10,
        )
        reset_btn.pack(side=tk.LEFT, padx=(8, 4))

        export_btn = tk.Button(
            row, text="导出", command=self._do_export, width=8,
        )
        export_btn.pack(side=tk.RIGHT, padx=(4, 8))

    def _on_scale_changed(self, which: str, value: float) -> None:
        """Handle scale slider change."""
        if which == "square":
            self._square_label.config(text=f"{int(value)}%")
        else:
            self._round_label.config(text=f"{int(value)}%")

        if self._sync_var.get():
            # Sync mode: keep both sliders in sync
            if which == "square":
                self._round_scale_var.set(value)
            else:
                self._square_scale_var.set(value)

        # Notify parent
        self.event_generate("<<ScaleChanged>>")

    def _on_mode_changed(self) -> None:
        """Handle sync/independent mode toggle."""
        sync = self._sync_var.get()
        if sync:
            # Sync mode: copy square scale to round
            self._round_scale_var.set(self._square_scale_var.get())
        # else: independent mode — keep current values

        self._update_slider_visibility()
        self.event_generate("<<ModeChanged>>")

    def _update_slider_visibility(self) -> None:
        """Show/hide sliders based on sync mode."""
        if self._sync_var.get():
            # Sync mode: show only square slider (labeled as general scale)
            self._square_scale.master.pack()
            self._round_scale.master.pack_forget()
        else:
            # Independent mode: show both sliders
            self._square_scale.master.pack()
            self._round_scale.master.pack()

    def _do_reset(self) -> None:
        """Reset all settings to defaults."""
        self._square_scale_var.set(SCALE_DEFAULT)
        self._round_scale_var.set(SCALE_DEFAULT)
        self._square_label.config(text=f"{SCALE_DEFAULT}%")
        self._round_label.config(text=f"{SCALE_DEFAULT}%")
        self._sync_var.set(True)
        self._update_slider_visibility()
        if self._on_reset:
            self._on_reset()

    def _do_export(self) -> None:
        """Handle export button click."""
        selected = self.get_selected_platforms()
        if not selected:
            messagebox.showwarning(
                "未选择平台", "请至少选择一个目标平台后再导出。"
            )
            return
        if self._on_export:
            self._on_export()

    def get_selected_platforms(self) -> list[Platform]:
        """Get list of currently selected platforms."""
        return [
            p for p, var in self._platform_vars.items() if var.get()
        ]

    def get_square_scale(self) -> float:
        """Get square scale as ratio (1.0 = 100%%)."""
        return self._square_scale_var.get() / 100.0

    def get_round_scale(self) -> float:
        """Get round scale as ratio (1.0 = 100%%)."""
        return self._round_scale_var.get() / 100.0

    def is_sync_mode(self) -> bool:
        """Check if sync mode is active."""
        return self._sync_var.get()

    def set_sync_mode(self, sync: bool) -> None:
        """Set sync/independent mode."""
        self._sync_var.set(sync)
        self._update_slider_visibility()

    def set_square_scale(self, value: float) -> None:
        """Set square scale percentage."""
        self._square_scale_var.set(value)
        self._square_label.config(text=f"{int(value)}%")

    def set_round_scale(self, value: float) -> None:
        """Set round scale percentage."""
        self._round_scale_var.set(value)
        self._round_label.config(text=f"{int(value)}%")

    def set_platforms(self, platforms: list[Platform]) -> None:
        """Set initial platform selection."""
        # Deselect all first
        for var in self._platform_vars.values():
            var.set(False)
        # Select specified ones
        for p in platforms:
            if p in self._platform_vars:
                self._platform_vars[p].set(True)
