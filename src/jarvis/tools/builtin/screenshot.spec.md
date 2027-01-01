# Screenshot and OCR tool

`screenshot` captures the screen and returns any text recognised in it. It has
no input properties. The tool returns raw OCR text; the reply model decides
how to use it.

## Capture backends

The tool chooses a backend by capability, not by hard-coded language or
platform assumptions beyond the operating-system mechanisms themselves:

1. When `screencapture` is on `PATH` (macOS), the tool runs
   `screencapture -i <path>` so the user selects a region interactively.
2. Otherwise it captures the full virtual screen with Pillow
   (`PIL.ImageGrab.grab(all_screens=True)`) and saves a temporary PNG. This is
   the Windows and X11 path and also covers macOS without the system binary.

The capture helper returns a boolean and never raises into the tool. A
headless or locked session where Pillow cannot grab the screen is a capture
failure.

## OCR

After a successful capture the tool runs Tesseract through `pytesseract` only
when the `tesseract` binary is on `PATH`. Missing Tesseract, an unreadable
image or an OCR exception yields an empty string rather than a tool crash.
The temporary PNG is removed in a `finally` block together with its temporary
directory.

## Results

- Capture succeeded and OCR produced text: successful result whose
  `reply_text` is the stripped recognised text.
- Capture succeeded but no text was recognised or OCR is unavailable:
  successful result with an empty `reply_text`, because a screen can
  legitimately contain no readable text.
- No capture backend succeeded: failed result with an actionable error
  message. The tool never claims a screenshot was taken when capture failed.

## Privacy

Capture is initiated only by an assistant tool call in response to the user's
request. The image is transient: it is written to a temporary file, OCR'd and
deleted in the same call. No image is uploaded; OCR is local. Tests substitute
the capture and OCR helpers and never capture the real screen.
