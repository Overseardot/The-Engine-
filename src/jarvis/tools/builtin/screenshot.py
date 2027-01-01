"""Screenshot capture and OCR tool.

macOS uses the interactive ``screencapture -i`` region selector. Every other
platform (and macOS without ``screencapture``) captures the full virtual
screen through Pillow's ``ImageGrab``. OCR runs through Tesseract when its
binary is installed. See ``screenshot.spec.md``.
"""

from typing import Dict, Any, Optional
import os
import tempfile
import subprocess
import shutil

from ...debug import debug_log
from ..base import Tool, ToolContext
from ..types import ToolExecutionResult


def _ocr_png(png_path: str) -> str:
    """OCR one PNG with Tesseract when available; never raises."""
    if not shutil.which("tesseract"):
        return ""
    try:
        import pytesseract  # type: ignore
        from PIL import Image  # type: ignore

        with Image.open(png_path) as image:
            text = pytesseract.image_to_string(image)
        return text.strip() if text and text.strip() else ""
    except Exception as exc:
        debug_log(f"screenshot OCR failed: {type(exc).__name__}", "screenshot")
        return ""


def _capture_with_screencapture(screencapture_path: str, png_path: str) -> bool:
    """Run the macOS interactive region capture."""
    try:
        completed = subprocess.run([screencapture_path, "-i", png_path])
    except Exception as exc:
        debug_log(f"screencapture failed: {type(exc).__name__}", "screenshot")
        return False
    return bool(
        completed is not None
        and getattr(completed, "returncode", 1) == 0
        and os.path.exists(png_path)
    )


def _capture_screen_pillow(png_path: str) -> bool:
    """Capture the full virtual screen with Pillow (Windows, macOS, X11)."""
    try:
        from PIL import ImageGrab  # type: ignore
    except Exception as exc:
        debug_log(f"Pillow ImageGrab unavailable: {type(exc).__name__}", "screenshot")
        return False
    try:
        image = ImageGrab.grab(all_screens=True)
        image.save(png_path, format="PNG")
    except Exception as exc:
        debug_log(f"Pillow screen capture failed: {type(exc).__name__}", "screenshot")
        return False
    return os.path.exists(png_path)


def _capture(png_path: str) -> bool:
    """Select the platform capture path and write ``png_path``."""
    screencapture_path = shutil.which("screencapture")
    if screencapture_path:
        return _capture_with_screencapture(screencapture_path, png_path)
    return _capture_screen_pillow(png_path)


class ScreenshotTool(Tool):
    """Tool for capturing screenshots and performing OCR."""

    @property
    def name(self) -> str:
        return "screenshot"

    @property
    def description(self) -> str:
        return (
            "Capture the screen and OCR its text. On macOS the user selects a "
            "region; other platforms capture the full screen. Use only if the "
            "on-screen text will materially help."
        )

    @property
    def inputSchema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {},
            "required": []
        }

    def run(self, args: Optional[Dict[str, Any]], context: ToolContext) -> ToolExecutionResult:
        """Capture the screen, OCR it, and return the raw text."""
        context.user_print("📸 Capturing a screenshot for OCR…")
        debug_log("screenshot: capturing OCR...", "screenshot")

        tmpdir = tempfile.mkdtemp(prefix="jarvis_ocr_")
        png_path = os.path.join(tmpdir, "shot.png")
        ocr_text = ""
        captured = False
        try:
            captured = _capture(png_path)
            if captured:
                ocr_text = _ocr_png(png_path)
        finally:
            try:
                if os.path.exists(png_path):
                    os.remove(png_path)
                os.rmdir(tmpdir)
            except Exception:
                pass

        if not captured:
            debug_log("screenshot: no capture backend succeeded", "screenshot")
            context.user_print("⚠️ Screenshot capture is unavailable on this device.")
            return ToolExecutionResult(
                success=False,
                reply_text=None,
                error_message=(
                    "Screenshot capture is unavailable. macOS needs screencapture; "
                    "Windows and Linux need a working Pillow screen-grab session "
                    "(an interactive desktop, not a headless session)."
                ),
            )

        debug_log(f"screenshot: ocr_chars={len(ocr_text)}", "screenshot")
        context.user_print("✅ Screenshot processed.")
        # Return raw OCR text as tool result (no LLM processing here).
        return ToolExecutionResult(success=True, reply_text=ocr_text)
