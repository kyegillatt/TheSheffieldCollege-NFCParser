# Sheffield College NFC UID Viewer

## Quick summary

A small utility to extract NFC UIDs from `.nfc` dumps produced by a Flipper Zero. The app focuses on finding and displaying the UID even when other tools do not expose it directly.

## Features

- Drag-and-drop support for `.nfc` files
- Heuristic parsing to locate a UID in text or binary dumps
- Nicely formatted colon-separated HEX output for UIDs
- File preview of initial bytes for quick inspection
- Copy UID to clipboard with one click

## Requirements

- Python 3.8 or newer
- PySide6 >= 6.5

## Installation

Install dependencies with pip:

```bash
python3 -m pip install -r requirements.txt
```

## Usage

Run the application from the project folder:

```bash
python main.py
```

Or, if you prefer an explicit interpreter:

```bash
python3 main.py
```

Then either drag a `.nfc` file into the main window or use the "Open .nfc" button. The app will attempt to find and display the UID in a human-friendly format. Use the "Copy UID" button to copy the result to your clipboard.

> Note: the original README suggested `python3 -m main.py`. That form expects a module and is not required here; running `python main.py` is the intended usage.

## Parsing notes

The tool uses several heuristics to find likely UID candidates:

- Text-based searches for common UID patterns (hex with separators, 0x-prefixed hex)
- Heuristic hex matches inside the text portion of the file
- Short binary scans for plausible UID lengths

If a UID is not detected, try inspecting the dump in a hex editor to confirm its contents.

## Example workflow

1. Export an NFC dump from your Flipper Zero as a `.nfc` file.
2. Open the file with this tool.
3. Read or copy the displayed UID.

(powered by 2 cans of redbull and ~3 hours of sleep <3)