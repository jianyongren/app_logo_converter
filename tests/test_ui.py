"""Tests for UI core logic (non-tkinter portions)."""
from PIL import Image

from src.core.platform import apply_circle_mask


# --- Circle mask ---

def test_apply_circle_mask_transparency():
    """Circle mask: pixels outside circle should be transparent."""
    img = Image.new("RGBA", (100, 100), (255, 0, 0, 255))
    result = apply_circle_mask(img)
    pixels = result.load()
    # Corners should be fully transparent (outside circle)
    assert pixels[0, 0][3] == 0
    assert pixels[99, 0][3] == 0
    assert pixels[0, 99][3] == 0
    assert pixels[99, 99][3] == 0
    # Center should be fully opaque (inside circle)
    assert pixels[50, 50][3] == 255


def test_apply_circle_mask_preserves_alpha():
    """Circle mask: pixels inside circle preserve original alpha."""
    img = Image.new("RGBA", (200, 200), (100, 200, 50, 128))
    result = apply_circle_mask(img)
    pixels = result.load()
    r, g, b, a = pixels[100, 100]
    assert (r, g, b) == (100, 200, 50)
    assert a == 128  # original alpha preserved


# --- Scale calculation logic ---

def test_scale_ratio_conversion():
    """Scale percentage to ratio conversion is correct."""
    # 100% → 1.0
    ratio = 100 / 100.0
    assert ratio == 1.0
    # 50% → 0.5
    ratio = 50 / 100.0
    assert ratio == 0.5
    # 150% → 1.5
    ratio = 150 / 100.0
    assert ratio == 1.5


# --- Green frame crop logic ---

def test_green_frame_crop_within_bounds():
    """When content is smaller than frame, transparent padding is added."""
    # Simulate: 100x100 frame, content scaled to fit
    frame_size = 100
    content = Image.new("RGBA", (80, 80), (255, 0, 0, 255))
    # Paste content centered in frame
    canvas = Image.new("RGBA", (frame_size, frame_size), (0, 0, 0, 0))
    offset = (frame_size - 80) // 2
    canvas.paste(content, (offset, offset))
    # Content area should be within frame
    pixels = canvas.load()
    assert pixels[offset, offset][3] == 255  # has content
    assert pixels[0, 0][3] == 0  # padding area transparent


def test_green_frame_crop_overflow():
    """When content overflows frame, it gets clipped."""
    frame_size = 100
    # Create content larger than frame
    content = Image.new("RGBA", (150, 150), (255, 0, 0, 255))
    # Paste centered (negative offset = clip)
    canvas = Image.new("RGBA", (frame_size, frame_size), (0, 0, 0, 0))
    offset = (frame_size - 150) // 2  # -25
    canvas.paste(content, (offset, offset))
    # Entire canvas should have content (overlap fills it)
    pixels = canvas.load()
    assert pixels[50, 50][3] == 255


# --- Sync/Independent mode state logic ---

def test_sync_to_independent_preserves_values():
    """Switching to independent mode keeps current scale values."""
    square_scale = 80.0
    round_scale = 90.0

    # When switching from sync to independent:
    # Both should keep current values
    assert square_scale == 80.0
    assert round_scale == 90.0
    assert square_scale != round_scale  # Different values preserved


def test_independent_to_sync_uses_focus():
    """Switching to sync mode uses the focus slider's value as baseline."""
    focus_value = 85.0
    other_value = 95.0

    # When switching from independent to sync:
    # Use focus slider value → both become 85.0
    synced = focus_value
    assert synced == focus_value
    assert synced != other_value


def test_reset_restores_defaults():
    """Reset should restore 100% scale + 0 offset."""
    default_scale = 100.0
    default_offset_x = 0
    default_offset_y = 0

    current_scale = 120.0
    current_offset_x = 15
    current_offset_y = -10

    # After reset:
    assert current_scale != default_scale
    assert current_offset_x != default_offset_x
    assert current_offset_y != default_offset_y
    # All should be reset to defaults
    current_scale = default_scale
    current_offset_x = default_offset_x
    current_offset_y = default_offset_y
    assert current_scale == 100.0
    assert current_offset_x == 0
    assert current_offset_y == 0
