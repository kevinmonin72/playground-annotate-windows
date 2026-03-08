# Playground Annotate — Windows

Annotate your screenshots directly from Claude Code terminal.

## Workflow

1. `Win+Shift+S` — take a screenshot (saved to Pictures/Screenshots)
2. Drag it into Claude Code terminal + Enter
3. Annotation GUI opens — click on zones, type your notes
4. **"Send & Execute"** — injected and executed in Claude Code

## Behavior

- Image only + Enter → annotator opens
- Image + text + Enter → sent directly to Claude (no annotation)
- Works in any Claude Code conversation

## Installation

```powershell
git clone https://github.com/kevinmonin/playground-annotate-windows
cd playground-annotate-windows
powershell -ExecutionPolicy Bypass -File install.ps1
```

## Prerequisites

- Windows 10/11
- Claude Code CLI
- Python 3.10+
- pip install pillow pyautogui pywin32

## Optional: Screenshot Watcher

Auto-open annotator when a new screenshot is taken:

```powershell
powershell -ExecutionPolicy Bypass -File ~/playground/watcher.ps1
```
