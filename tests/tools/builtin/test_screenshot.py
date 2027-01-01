"""Tests for screenshot tool."""

import pytest
from unittest.mock import Mock, patch
import sys

import jarvis.tools.builtin.screenshot as screenshot_module
from jarvis.tools.builtin.screenshot import ScreenshotTool
from jarvis.tools.base import ToolContext
from jarvis.tools.types import ToolExecutionResult


class TestScreenshotTool:
    """Test screenshot tool functionality."""

    def setup_method(self):
        """Set up test fixtures."""
        self.tool = ScreenshotTool()
        self.context = Mock(spec=ToolContext)
        self.context.user_print = Mock()

    def test_tool_properties(self):
        """Test tool metadata properties."""
        assert self.tool.name == "screenshot"
        assert "capture" in self.tool.description.lower()
        assert self.tool.inputSchema["type"] == "object"
        assert self.tool.inputSchema["required"] == []

    @patch('shutil.which')
    @patch('subprocess.run')
    def test_run_success(self, mock_run, mock_which):
        """Test successful screenshot capture with inlined OCR logic."""
        # Lightweight stubs so dynamic imports succeed without heavy deps.
        # Saved and restored so the stubs don't leak into later tests that
        # import the real pytesseract / PIL modules.
        _saved_modules = {name: sys.modules.get(name) for name in
                          ("pytesseract", "PIL", "PIL.Image")}
        class _StubImgCtx:
            def __enter__(self):
                return self
            def __exit__(self, *a):
                return False
        class _StubImage:
            @staticmethod
            def open(*a, **k):
                return _StubImgCtx()

        sys.modules['pytesseract'] = type('StubTess', (), {
            'image_to_string': staticmethod(lambda *a, **k: 'Sample OCR text')
        })
        sys.modules['PIL'] = type('StubPIL', (), {'Image': _StubImage})
        sys.modules['PIL.Image'] = _StubImage

        # Indicate tools exist
        def which_side_effect(name):
            return f"/usr/bin/{name}" if name in ("screencapture", "tesseract") else None
        mock_which.side_effect = which_side_effect

        mock_proc = Mock()
        mock_proc.returncode = 0
        mock_run.return_value = mock_proc

        try:
            with patch('tempfile.mkdtemp', return_value='/tmp/jarvis_ocr_test'), \
                 patch('os.path.exists', return_value=True), \
                 patch('os.remove'), \
                 patch('os.rmdir'):
                result = self.tool.run({}, self.context)
        finally:
            for _name, _saved in _saved_modules.items():
                if _saved is None:
                    sys.modules.pop(_name, None)
                else:
                    sys.modules[_name] = _saved

        assert isinstance(result, ToolExecutionResult)
        assert result.success is True
        assert result.reply_text == 'Sample OCR text'
        self.context.user_print.assert_called()

    @patch('shutil.which')
    @patch('subprocess.run')
    def test_run_empty_ocr(self, mock_run, mock_which):
        """Test screenshot with empty OCR result (tesseract missing)."""
        # screencapture present, tesseract missing
        def which_side_effect(name):
            if name == 'screencapture':
                return '/usr/bin/screencapture'
            return None
        mock_which.side_effect = which_side_effect
        mock_proc = Mock(); mock_proc.returncode = 0; mock_run.return_value = mock_proc
        with patch('tempfile.mkdtemp') as mock_tmp, \
             patch('os.path.exists') as mock_exists:
            mock_tmp.return_value = '/tmp/jarvis_ocr_test'
            mock_exists.return_value = True
            result = self.tool.run({}, self.context)
        assert isinstance(result, ToolExecutionResult)
        assert result.success is True
        assert result.reply_text == ''


class TestCrossPlatformCapture:
    """Non-macOS hosts capture through Pillow instead of screencapture."""

    def _context(self):
        context = Mock(spec=ToolContext)
        context.user_print = Mock()
        return context

    def test_pillow_fallback_captures_and_ocrs(self, monkeypatch):
        captured = {}

        def fake_grab(png_path):
            with open(png_path, "wb") as handle:
                handle.write(b"fake-png")
            captured["path"] = png_path
            return True

        monkeypatch.setattr(screenshot_module.shutil, "which", lambda name: None)
        monkeypatch.setattr(screenshot_module, "_capture_screen_pillow", fake_grab)
        monkeypatch.setattr(screenshot_module, "_ocr_png", lambda path: "Windows screen text")

        result = ScreenshotTool().run({}, self._context())

        assert result.success is True
        assert result.reply_text == "Windows screen text"
        assert captured["path"].endswith("shot.png")

    def test_capture_failure_returns_honest_error(self, monkeypatch):
        monkeypatch.setattr(screenshot_module.shutil, "which", lambda name: None)
        monkeypatch.setattr(screenshot_module, "_capture_screen_pillow", lambda path: False)

        result = ScreenshotTool().run({}, self._context())

        assert result.success is False
        assert result.error_message
        assert "screenshot" in result.error_message.lower()

    def test_ocr_helper_without_tesseract_returns_empty(self, monkeypatch):
        monkeypatch.setattr(screenshot_module.shutil, "which", lambda name: None)
        assert screenshot_module._ocr_png("unused.png") == ""

    def test_pillow_grab_saves_a_png(self, monkeypatch, tmp_path):
        from PIL import Image, ImageGrab

        png_path = tmp_path / "grab.png"

        def fake_grab(all_screens=True):
            return Image.new("RGB", (8, 8), color=(120, 30, 30))

        monkeypatch.setattr(ImageGrab, "grab", fake_grab)
        assert screenshot_module._capture_screen_pillow(str(png_path)) is True
        assert png_path.exists() and png_path.stat().st_size > 0
