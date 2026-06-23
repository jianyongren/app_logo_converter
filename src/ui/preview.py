"""Preview panel component for square and circle icon display."""
from __future__ import annotations

import tkinter as tk
from tkinter import Canvas

from PIL import Image, ImageDraw, ImageTk


# Display size for preview panels
PREVIEW_SIZE = 256

# Colors
GREEN_FRAME = "#4CAF50"
MASK_COLOR = (128, 128, 128, 120)  # Semi-transparent gray overlay


class PreviewPanel(tk.Frame):
    """Preview panel showing a single icon variant (square or circle).

    Displays the icon image with a green content area frame and
    semi-transparent overlay for regions outside the frame.
    Supports drag interaction for position offset and scale changes.
    """

    PREVIEW_SIZE = PREVIEW_SIZE

    def __init__(self, parent, is_round: bool = False, **kwargs):
        super().__init__(parent, **kwargs)
        self.is_round = is_round
        self.scale = 1.0  # 100% default
        self.offset_x = 0
        self.offset_y = 0
        self._pure_content: Image.Image | None = None
        self._canvas_img_id: int | None = None
        self._drag_start = None

        # Create canvas
        self.canvas = Canvas(
            self,
            width=PREVIEW_SIZE,
            height=PREVIEW_SIZE,
            bg="white",
            highlightthickness=0,
        )
        self.canvas.pack()

        # Bind drag events
        self.canvas.bind("<ButtonPress-1>", self._on_drag_start)
        self.canvas.bind("<B1-Motion>", self._on_drag_move)
        self.canvas.bind("<ButtonRelease-1>", self._on_drag_end)

        # Label
        label_text = "圆形预览" if is_round else "方形预览"
        tk.Label(
            self, text=label_text, font=("", 13), pady=4
        ).pack()

    def set_content(self, pure_content: Image.Image) -> None:
        """Set the pure content image to display."""
        self._pure_content = pure_content
        self.scale = 1.0
        self.offset_x = 0
        self.offset_y = 0
        self._redraw()

    def set_scale(self, scale: float) -> None:
        """Set the image scale (1.0 = 100%%)."""
        self.scale = scale
        self._redraw()

    def set_offset(self, offset_x: int, offset_y: int) -> None:
        """Set the image position offset in pixels."""
        self.offset_x = offset_x
        self.offset_y = offset_y
        self._redraw()

    def _on_drag_start(self, event: tk.Event) -> None:
        self._drag_start = (event.x, event.y)

    def _on_drag_move(self, event: tk.Event) -> None:
        if self._drag_start is None:
            return
        dx = event.x - self._drag_start[0]
        dy = event.y - self._drag_start[1]
        self._drag_start = (event.x, event.y)
        self.offset_x += dx
        self.offset_y += dy
        self._redraw()
        # Notify parent about position change
        self.event_generate("<<OffsetChanged>>")

    def _on_drag_end(self, event: tk.Event) -> None:
        self._drag_start = None

    def _redraw(self) -> None:
        """Redraw the preview canvas with current scale and offset."""
        self.canvas.delete("all")

        if self._pure_content is None:
            return

        # Calculate content area (green frame) size based on platform spec
        # The green frame is at platform-appropriate margin from the canvas edges
        # For square: 10% margin, for round: 5% margin
        if self.is_round:
            margin_pct = 0.05
        else:
            margin_pct = 0.10

        margin_px = int(PREVIEW_SIZE * margin_pct)
        frame_size = PREVIEW_SIZE - 2 * margin_px

        # Corner radius for rounded rectangle (20% of preview size, matching
        # the approximate OS-level icon mask corner radius on all platforms)
        corner_radius = int(PREVIEW_SIZE * 0.20)

        # Draw semi-transparent overlay (outside green frame)
        overlay = Image.new(
            "RGBA", (PREVIEW_SIZE, PREVIEW_SIZE), MASK_COLOR
        )
        overlay_draw = ImageDraw.Draw(overlay)

        if self.is_round:
            # Cut out circle from overlay
            overlay_draw.ellipse(
                [margin_px, margin_px, margin_px + frame_size - 1,
                 margin_px + frame_size - 1],
                fill=(0, 0, 0, 0),
            )
        else:
            # Cut out rounded rectangle from overlay
            overlay_draw.rounded_rectangle(
                [margin_px, margin_px, margin_px + frame_size - 1,
                 margin_px + frame_size - 1],
                radius=corner_radius,
                fill=(0, 0, 0, 0),
            )

        # Create empty canvas image and paste scaled content at offset
        canvas_img = Image.new(
            "RGBA", (PREVIEW_SIZE, PREVIEW_SIZE), (0, 0, 0, 0)
        )

        # Scale the content: 100% means content fills the frame
        content_display_size = int(frame_size * self.scale)
        if content_display_size > 0:
            scaled_content = self._pure_content.resize(
                (content_display_size, content_display_size), Image.LANCZOS
            )
            # Center + offset within the frame
            paste_x = margin_px + (frame_size - content_display_size) // 2 + self.offset_x
            paste_y = margin_px + (frame_size - content_display_size) // 2 + self.offset_y
            canvas_img.paste(scaled_content, (paste_x, paste_y), scaled_content)

        # Composite overlay on top
        canvas_img = Image.alpha_composite(canvas_img, overlay)

        # Draw green frame outline on the composited image
        frame_draw = ImageDraw.Draw(canvas_img)
        if self.is_round:
            frame_draw.ellipse(
                [margin_px, margin_px,
                 margin_px + frame_size - 1, margin_px + frame_size - 1],
                outline=GREEN_FRAME, width=2,
            )
        else:
            frame_draw.rounded_rectangle(
                [margin_px, margin_px,
                 margin_px + frame_size - 1, margin_px + frame_size - 1],
                radius=corner_radius,
                outline=GREEN_FRAME, width=2,
            )

        self._photo = ImageTk.PhotoImage(canvas_img)
        self._canvas_img_id = self.canvas.create_image(
            PREVIEW_SIZE // 2, PREVIEW_SIZE // 2, image=self._photo
        )

    def get_state(self) -> dict:
        """Get current preview state."""
        return {
            "scale": self.scale,
            "offset_x": self.offset_x,
            "offset_y": self.offset_y,
        }

    def set_state(self, state: dict) -> None:
        """Set preview state from dict."""
        self.scale = state.get("scale", 1.0)
        self.offset_x = state.get("offset_x", 0)
        self.offset_y = state.get("offset_y", 0)
        self._redraw()
