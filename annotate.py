#!/usr/bin/env python3
"""Image annotation tool for Claude Code — Windows version.

Opens a GUI to annotate screenshots with numbered markers and notes.
Saves annotated image and injects structured text into Claude Code.
"""

import tkinter as tk
from tkinter import simpledialog, messagebox
from PIL import Image, ImageTk, ImageDraw
import sys
import os
import subprocess
import tempfile
import unicodedata

# Unicode circled numbers for annotation markers
CIRCLES = ["\u2460", "\u2461", "\u2462", "\u2463", "\u2464", "\u2465", "\u2466", "\u2467", "\u2468", "\u2469"]

MAX_DISPLAY_WIDTH = 1200
MAX_DISPLAY_HEIGHT = 800
MARKER_RADIUS_DISPLAY = 18
MARKER_RADIUS_FULL = 24
MARKER_COLOR = (220, 50, 50)
MARKER_OUTLINE = (255, 255, 255)
OUTPUT_PATH = os.path.join(tempfile.gettempdir(), "annotated.png")
WINDOW_ID_PATH = os.path.join(tempfile.gettempdir(), "claude_target_window.txt")


def compute_scale(img_width, img_height):
    """Compute scale ratio to fit image within display bounds."""
    return min(MAX_DISPLAY_WIDTH / img_width, MAX_DISPLAY_HEIGHT / img_height, 1.0)


def draw_marker(draw, x, y, radius, idx):
    """Draw a red circle with a white number at the given position."""
    draw.ellipse(
        [x - radius, y - radius, x + radius, y + radius],
        fill=MARKER_COLOR,
        outline=MARKER_OUTLINE,
        width=2,
    )
    draw.text((x, y), CIRCLES[idx], fill="white", anchor="mm")


def build_clipboard_text(annotations, out_path):
    """Build structured text for clipboard from annotations list."""
    lines = [
        f"Voici une capture annotee : {out_path}",
        "",
        "Annotations :",
    ]
    for annotation in annotations:
        lines.append(f"{CIRCLES[annotation['idx']]} {annotation['note']}")
    lines.append("")
    lines.append("Applique ces modifications.")
    return "\n".join(lines)


def copy_to_clipboard_windows(text):
    """Copy text to Windows clipboard via clip command."""
    process = subprocess.Popen(
        ["clip"],
        stdin=subprocess.PIPE,
        shell=True,
    )
    process.communicate(input=text.encode("utf-16"))


def inject_into_claude(text):
    """Windows: paste into active window and press Enter using pyautogui."""
    import time

    copy_to_clipboard_windows(text)
    time.sleep(0.3)

    try:
        import pyautogui

        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.2)
        pyautogui.press("enter")
    except ImportError:
        print("pyautogui not installed — text copied to clipboard, paste manually.")
        print("Install with: pip install pyautogui")


class Annotator:
    """GUI window for annotating an image with numbered markers."""

    def __init__(self, image_path):
        self.image_path = image_path
        self.annotations = []  # list of dicts: {x, y, note, idx}

        self.root = tk.Tk()
        self.root.title("Annotate -> Claude Code")

        # Load and resize image to fit display
        img = Image.open(image_path)
        self.scale = compute_scale(img.width, img.height)
        new_w = int(img.width * self.scale)
        new_h = int(img.height * self.scale)
        self.display_img = img.resize((new_w, new_h), Image.LANCZOS)
        self.orig_img = img.copy()

        self.tk_image = ImageTk.PhotoImage(self.display_img)

        # Canvas
        self.canvas = tk.Canvas(
            self.root, width=new_w, height=new_h, cursor="crosshair"
        )
        self.canvas.pack()
        self.canvas.create_image(0, 0, anchor="nw", image=self.tk_image)
        self.canvas.bind("<Button-1>", self._on_click)

        # Button bar
        btn_frame = tk.Frame(self.root, bg="#f0f0f0", pady=8)
        btn_frame.pack(fill="x")

        tk.Label(
            btn_frame,
            text="Click on the image to annotate",
            fg="#555555",
            bg="#f0f0f0",
            font=("Arial", 11),
        ).pack(side="left", padx=12)

        tk.Button(
            btn_frame,
            text="↩  Undo",
            bg="#e0e0e0",
            fg="#222222",
            font=("Arial", 11),
            relief="flat",
            padx=10,
            pady=6,
            cursor="hand2",
            command=self._undo,
        ).pack(side="left", padx=6)

        tk.Button(
            btn_frame,
            text="⚡  Send & Execute",
            bg="#FFD600",
            fg="#111111",
            font=("Arial", 13, "bold"),
            relief="flat",
            padx=16,
            pady=8,
            cursor="hand2",
            command=self._send_to_claude,
        ).pack(side="right", padx=12)

        self.root.mainloop()

    def _on_click(self, event):
        """Handle click: prompt for annotation note and add marker."""
        idx = len(self.annotations)
        if idx >= len(CIRCLES):
            messagebox.showinfo("Max", "Maximum 10 annotations reached")
            return

        note = simpledialog.askstring(
            "Annotation",
            f"What should be changed here? (zone {CIRCLES[idx]})",
            parent=self.root,
        )

        if note:
            self.annotations = [
                *self.annotations,
                {"x": event.x, "y": event.y, "note": note, "idx": idx},
            ]
            self._redraw()

    def _undo(self):
        """Remove the last annotation and redraw."""
        if self.annotations:
            self.annotations = self.annotations[:-1]
            self._redraw()

    def _redraw(self):
        """Redraw image with all current annotation markers."""
        img = self.display_img.copy()
        draw = ImageDraw.Draw(img)

        for annotation in self.annotations:
            draw_marker(
                draw,
                annotation["x"],
                annotation["y"],
                MARKER_RADIUS_DISPLAY,
                annotation["idx"],
            )

        self.tk_image = ImageTk.PhotoImage(img)
        self.canvas.create_image(0, 0, anchor="nw", image=self.tk_image)

    def _send_to_claude(self):
        """Save annotated image at full resolution and inject text into Claude."""
        if not self.annotations:
            messagebox.showwarning("Empty", "Add at least one annotation")
            return

        # Draw markers on full-resolution image
        img_full = self.orig_img.copy()
        draw = ImageDraw.Draw(img_full)

        for annotation in self.annotations:
            # Convert display coordinates to original image coordinates
            x_full = int(annotation["x"] / self.scale)
            y_full = int(annotation["y"] / self.scale)
            r_full = int(MARKER_RADIUS_FULL / self.scale)
            draw_marker(draw, x_full, y_full, r_full, annotation["idx"])

        img_full.save(OUTPUT_PATH)

        # Build text and inject directly into Claude Code terminal
        text = build_clipboard_text(self.annotations, OUTPUT_PATH)
        self.root.destroy()
        inject_into_claude(text)


class DropZone:
    """Small floating window -- drop a screenshot on it to open the annotator."""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Drop")
        self.root.attributes("-topmost", True)
        self.root.resizable(False, False)
        self.root.geometry("160x60+20+20")

        lbl = tk.Label(
            self.root,
            text="Drop here",
            bg="#1e1e1e",
            fg="#aaaaaa",
            font=("Arial", 13),
            relief="flat",
        )
        lbl.pack(fill="both", expand=True)
        self.root.configure(bg="#1e1e1e")

        # Enable drag & drop via tkinterdnd2 if available
        try:
            self.root.drop_target_register("DND_Files")
            self.root.dnd_bind("<<Drop>>", self._on_drop)
        except Exception:
            # Fallback: click to pick file
            lbl.bind("<ButtonRelease-1>", lambda e: self._pick_file())

        self.root.mainloop()

    def _on_drop(self, event):
        path = event.data.strip().strip("{}")
        self._open_annotator(path)

    def _pick_file(self):
        from tkinter import filedialog

        path = filedialog.askopenfilename(
            filetypes=[("Images", "*.png *.jpg *.jpeg")]
        )
        if path:
            self._open_annotator(path)

    def _open_annotator(self, path):
        for norm in ("NFD", "NFC"):
            p = unicodedata.normalize(norm, path)
            if os.path.exists(p):
                self.root.destroy()
                Annotator(p)
                return
        print(f"File not found: {path}")


def main():
    if len(sys.argv) >= 2:
        # Called with a file path directly (from watcher)
        path = unicodedata.normalize("NFD", sys.argv[1])
        if not os.path.exists(path):
            path = unicodedata.normalize("NFC", sys.argv[1])
        if not os.path.exists(path):
            print(f"File not found: {sys.argv[1]}")
            sys.exit(1)
        Annotator(path)
    else:
        # No argument -> open the drop zone
        try:
            from tkinterdnd2 import TkinterDnD

            root = TkinterDnD.Tk()
            root.destroy()
        except Exception:
            pass
        DropZone()


if __name__ == "__main__":
    main()
