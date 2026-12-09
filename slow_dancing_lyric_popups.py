import os
import sys
import tkinter as tk
from typing import Dict, List, Optional, Tuple

# Optional Pillow import for smooth resizing of external animated GIFs
try:
    from PIL import Image, ImageSequence, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


# ==============================================================================
# Configuration & Song Lyrics ("SLOW DANCING IN THE DARK" - Joji)
# ==============================================================================
WINDOW_TITLE = "SLOW DANCING IN THE DARK"

# Each tuple: (lyric_line, duration_in_seconds, animation_style)
# animation_style can be "vibe" (gentle head bob), "smash" (energetic bounce), or "slow" (melancholy sway)
LYRIC_SEQUENCE: List[Tuple[str, float, str]] = [
    ("When I'm around slow dancing in the dark...", 3.4, "slow"),
    ("Don't follow me, you'll end up in my arms", 3.2, "vibe"),
    ("You done made up your mind", 2.2, "vibe"),
    ("I don't need no more signs", 2.4, "vibe"),
    ("Can you?", 1.8, "smash"),
    ("Can you?", 2.0, "smash"),
    ("Give me reasons we should be complete", 4.0, "slow"),
    ("You should be with him, I can't compete", 4.0, "slow"),
    ("You looked at me like I was someone else, oh well", 4.5, "slow"),
    ("Can't you see?", 2.6, "smash"),
    ("I don't wanna slow dance...", 3.8, "slow"),
    ("In the dark...", 3.5, "slow"),
    ("Dark...", 3.5, "slow"),
    ("In the dark...", 3.5, "slow"),
    ("Dark...", 3.8, "slow"),
]

# Optional: Map animation keys to local .gif file paths if you have custom GIF files.
# If a file does not exist locally, the built-in pixel-art animated duck is used automatically.
CUSTOM_GIFS: Dict[str, str] = {
    "vibe": "duck_headphones.gif",
    "smash": "gif_smash.gif",
    "slow": "duck_slow.gif",
}

# Set AUTO_ADVANCE = True to automatically close & spawn the next pop-up on timer,
# or False to wait until you click "OK" (you can also click "OK" anytime in Auto mode).
AUTO_ADVANCE = False
TYPEWRITER_SPEED_MS = 45  # Milliseconds per character for lyric text animation


# ==============================================================================
# Built-in Pixel-Art Animated Duck Renderer (16x16 grid scaled to 48x48)
# ==============================================================================
# Palette characters:
# '.' = transparent
# 'K' = dark outline / headphone band (#1E1E1E)
# 'B' = headphone earcup blue/teal (#2B6CB0)
# 'C' = headphone highlight (#63B3ED)
# 'Y' = duck body yellow (#F6E05E)
# 'G' = duck shading gold (#D69E2E)
# 'O' = duck beak orange (#DD6B20)
# 'W' = eye white sparkle (#FFFFFF)
# 'N' = floating musical note (#805AD5)

PALETTE: Dict[str, Optional[str]] = {
    ".": None,
    "K": "#1E1E1E",
    "B": "#2B5B84",
    "C": "#63B3ED",
    "Y": "#FACC15",
    "G": "#EAB308",
    "O": "#F97316",
    "W": "#FFFFFF",
    "N": "#6B46C1",
}

DUCK_FRAME_UP = [
    "..NN.........NN.",
    ".N..N..KKKKKK.N.",
    "......KYYYYYYK..",
    ".....KYYYYYYYYK.",
    "....BCCCCCCCCB..",
    "...BCYYYYYYYYK..",
    "...BCYYYYWKYYK..",
    "...BCYYYYKKYYOOO",
    "....BYYYYYYYYOOO",
    ".....KGGGGGGK...",
    "....KYYYYYYYYK..",
    "...KYYYYGYYYYYK.",
    "...KYYYYGGYYYYK.",
    "....KGGGGGGGGK..",
    ".....KKKKKKKK...",
    "......OO..OO....",
]

DUCK_FRAME_DOWN = [
    ".............NN.",
    "..NN............",
    ".N..N..KKKKKK...",
    "......KYYYYYYK..",
    ".....KYYYYYYYYK.",
    "....BCCCCCCCCB..",
    "...BCYYYYYYYYK..",
    "...BCYYYYWKYYOOO",
    "...BCYYYYKKYYOOO",
    "....BGGGGGGGGK..",
    "...KYYYYYYYYYYK.",
    "...KYYYYGYYYYYK.",
    "...KYYYYGGYYYYK.",
    "....KGGGGGGGGK..",
    ".....KKKKKKKK...",
    ".....OO....OO...",
]


class GifOrPixelAnimator:
    """Renders either a local .gif file or the built-in pixel-art headphone duck on a Canvas."""

    def __init__(self, canvas: tk.Canvas, gif_path: Optional[str], style: str = "vibe"):
        self.canvas = canvas
        self.style = style
        self.frames: List[tk.PhotoImage] = []
        self.frame_idx = 0
        self.anim_after_id: Optional[str] = None
        self.use_custom_gif = False

        if gif_path and os.path.isfile(gif_path):
            self._load_gif(gif_path, target_size=(44, 44))

    def _load_gif(self, path: str, target_size: Tuple[int, int]) -> None:
        """Loads frames from an external animated GIF if available."""
        try:
            if HAS_PIL:
                pil_img = Image.open(path)
                for frame in ImageSequence.Iterator(pil_img):
                    rgba = frame.convert("RGBA").resize(target_size, Image.Resampling.NEAREST)
                    self.frames.append(ImageTk.PhotoImage(rgba))
            else:
                idx = 0
                while True:
                    frame = tk.PhotoImage(file=path, format=f"gif -index {idx}")
                    self.frames.append(frame)
                    idx += 1
        except Exception:
            pass

        if self.frames:
            self.use_custom_gif = True

    def start(self) -> None:
        self._animate_step()

    def stop(self) -> None:
        if self.anim_after_id is not None:
            try:
                self.canvas.after_cancel(self.anim_after_id)
            except Exception:
                pass
            self.anim_after_id = None

    def _animate_step(self) -> None:
        if not self.canvas.winfo_exists():
            return

        self.canvas.delete("all")

        if self.use_custom_gif and self.frames:
            img = self.frames[self.frame_idx % len(self.frames)]
            self.canvas.create_image(26, 26, image=img)
            self.frame_idx += 1
            delay = 90
        else:
            # Draw the built-in pixel-art duck wearing headphones
            grid = DUCK_FRAME_UP if (self.frame_idx % 2 == 0) else DUCK_FRAME_DOWN
            pixel_size = 3
            offset_x = 2
            offset_y = 2
            if self.style == "smash" and (self.frame_idx % 2 == 1):
                offset_y += 2

            for r, row in enumerate(grid):
                for c, ch in enumerate(row):
                    color = PALETTE.get(ch)
                    if color:
                        x1 = offset_x + c * pixel_size
                        y1 = offset_y + r * pixel_size
                        self.canvas.create_rectangle(
                            x1, y1, x1 + pixel_size, y1 + pixel_size,
                            fill=color, outline=color
                        )

            self.frame_idx += 1
            delay = 180 if self.style == "smash" else (380 if self.style == "slow" else 260)

        self.anim_after_id = self.canvas.after(delay, self._animate_step)


# ==============================================================================
# Classic Retro JOptionPane-Style Lyric Pop-Up Manager
# ==============================================================================
class LyricPopupPlayer:
    """Spawns sequential retro JOptionPane-style pop-up windows for each lyric line."""

    # Classic Windows / Java Swing Metal dialog color scheme
    BG_MAIN = "#ECE9D8"       # Classic dialog surface grey
    BG_BUTTON = "#E1DFD2"     # Button face grey
    TEXT_COLOR = "#111111"
    FONT_LYRIC = ("Segoe UI", 10)
    FONT_BUTTON = ("Segoe UI", 9)

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.withdraw()  # Hide root container so each lyric spawns as a true dialog popup
        self.current_index = 0
        self.current_dialog: Optional[tk.Toplevel] = None
        self.animator: Optional[GifOrPixelAnimator] = None
        self.typewriter_after_id: Optional[str] = None
        self.auto_advance_after_id: Optional[str] = None

    def start(self) -> None:
        self._show_next_popup()

    def _cancel_timers(self) -> None:
        if self.animator:
            self.animator.stop()
            self.animator = None
        if self.current_dialog and self.current_dialog.winfo_exists():
            if self.typewriter_after_id:
                try:
                    self.current_dialog.after_cancel(self.typewriter_after_id)
                except Exception:
                    pass
            if self.auto_advance_after_id:
                try:
                    self.current_dialog.after_cancel(self.auto_advance_after_id)
                except Exception:
                    pass
        self.typewriter_after_id = None
        self.auto_advance_after_id = None

    def _advance(self, event: Optional[tk.Event] = None) -> None:
        """Closes current pop-up and opens the next lyric pop-up."""
        self._cancel_timers()
        if self.current_dialog and self.current_dialog.winfo_exists():
            self.current_dialog.destroy()

        self.current_index += 1
        if self.current_index < len(LYRIC_SEQUENCE):
            # Brief 90ms pause between pop-ups for the crisp Java JOptionPane re-pop effect
            self.root.after(90, self._show_next_popup)
        else:
            self.root.quit()

    def _quit_all(self) -> None:
        """Exits the entire lyric program when the user clicks the window X button."""
        self._cancel_timers()
        if self.current_dialog and self.current_dialog.winfo_exists():
            self.current_dialog.destroy()
        self.root.quit()

    def _show_next_popup(self) -> None:
        lyric_text, duration_sec, style = LYRIC_SEQUENCE[self.current_index]

        dialog = tk.Toplevel(self.root)
        self.current_dialog = dialog
        dialog.title(WINDOW_TITLE)
        dialog.configure(bg=self.BG_MAIN)
        dialog.resizable(False, False)
        dialog.attributes("-topmost", True)
        dialog.protocol("WM_DELETE_WINDOW", self._quit_all)

        # Measure and center the pop-up on screen (just like JOptionPane parentComponent: null)
        win_width = 330
        win_height = 128
        screen_w = dialog.winfo_screenwidth()
        screen_h = dialog.winfo_screenheight()
        pos_x = (screen_w - win_width) // 2
        pos_y = (screen_h - win_height) // 2
        dialog.geometry(f"{win_width}x{win_height}+{pos_x}+{pos_y}")

        # Top content row: [Animated Icon] + [Lyric Message]
        content_frame = tk.Frame(dialog, bg=self.BG_MAIN, padx=16, pady=14)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Left Icon Canvas (52x52 area)
        icon_canvas = tk.Canvas(
            content_frame,
            width=52,
            height=52,
            bg=self.BG_MAIN,
            highlightthickness=0,
            bd=0,
        )
        icon_canvas.pack(side=tk.LEFT, padx=(0, 14), anchor="center")

        gif_path = CUSTOM_GIFS.get(style)
        self.animator = GifOrPixelAnimator(icon_canvas, gif_path=gif_path, style=style)
        self.animator.start()

        # Right Lyric Text Label (with typewriter effect)
        lyric_label = tk.Label(
            content_frame,
            text="",
            bg=self.BG_MAIN,
            fg=self.TEXT_COLOR,
            font=self.FONT_LYRIC,
            justify=tk.LEFT,
            anchor="w",
            wraplength=225,
        )
        lyric_label.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, anchor="center")

        # Bottom Button Row: Centered retro 3D "OK" button
        btn_frame = tk.Frame(dialog, bg=self.BG_MAIN, pady=8)
        btn_frame.pack(fill=tk.X, side=tk.BOTTOM)

        ok_button = tk.Button(
            btn_frame,
            text="OK",
            width=8,
            bg=self.BG_BUTTON,
            fg=self.TEXT_COLOR,
            activebackground="#D4D0C8",
            font=self.FONT_BUTTON,
            relief=tk.RAISED,
            bd=2,
            cursor="hand2",
            command=self._advance,
        )
        ok_button.pack(anchor="center")
        ok_button.focus_set()

        # Keyboard bindings (Enter / Space / Escape)
        dialog.bind("<Return>", self._advance)
        dialog.bind("<space>", self._advance)
        dialog.bind("<Escape>", lambda e: self._quit_all())

        # Start typewriter animation for the lyric text
        self._start_typewriter(lyric_label, lyric_text, 0)

        # Schedule auto-advance if enabled
        if AUTO_ADVANCE:
            self.auto_advance_after_id = dialog.after(
                int(duration_sec * 1000), self._advance
            )

    def _start_typewriter(self, label: tk.Label, full_text: str, char_idx: int) -> None:
        if not label.winfo_exists():
            return
        if char_idx <= len(full_text):
            label.config(text=full_text[:char_idx])
            self.typewriter_after_id = label.after(
                TYPEWRITER_SPEED_MS,
                self._start_typewriter,
                label,
                full_text,
                char_idx + 1,
            )


def main() -> None:
    root = tk.Tk()
    player = LyricPopupPlayer(root)
    player.start()
    root.mainloop()


if __name__ == "__main__":
    main()