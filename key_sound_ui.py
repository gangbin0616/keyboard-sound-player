import json
import os
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

# DirectSound exposes named output devices on Windows more reliably for pygame.
os.environ.setdefault("SDL_AUDIODRIVER", "directsound")

import pygame
import pygame._sdl2.audio as sdl2_audio
from pynput import keyboard


APP_DIR = Path(__file__).resolve().parent
CONFIG_FILE = APP_DIR / "soundboard_config.json"
KEYS = ("q", "w", "e", "r")


class AudioClipEditor:
    def __init__(self, app, key):
        self.app = app
        self.key = key
        self.data = app.key_map[key]
        self.path = self.data["path"]
        self.sound = None
        self.raw = b""
        self.length = 0.0
        self.drag_anchor = None
        self.cursor_time = 0.0
        self.canvas_width = 860
        self.canvas_height = 190
        self.margin = 16

        self.window = tk.Toplevel(app.root)
        self.window.title(f"Edit {key.upper()} clip")
        self.window.geometry("940x430")
        self.window.resizable(False, False)
        self.window.transient(app.root)

        self.start_var = tk.StringVar(value=self.app.format_time_value(self.data["start"]))
        self.end_var = tk.StringVar(value=self.app.format_time_value(self.data["end"]))
        self.cursor_var = tk.StringVar(value="Cursor: 0.000s")
        self.selection_var = tk.StringVar(value="")
        self.file_var = tk.StringVar(value=self.path or "No MP3 selected")

        self.build_ui()
        if self.path:
            self.load_file(self.path)
        self.refresh_selection_label()
        self.show_window()

    def build_ui(self):
        outer = ttk.Frame(self.window, padding=16)
        outer.pack(fill="both", expand=True)

        top = ttk.Frame(outer)
        top.pack(fill="x")
        ttk.Label(top, textvariable=self.file_var).pack(side="left", fill="x", expand=True)
        ttk.Button(top, text="Choose MP3", command=self.choose_file).pack(side="right")

        self.canvas = tk.Canvas(
            outer,
            width=self.canvas_width,
            height=self.canvas_height,
            bg="#111827",
            highlightthickness=1,
            highlightbackground="#9ca3af",
        )
        self.canvas.pack(pady=(14, 8))
        self.canvas.bind("<Button-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<Motion>", self.on_motion)

        info = ttk.Frame(outer)
        info.pack(fill="x")
        ttk.Label(info, textvariable=self.cursor_var, width=20).pack(side="left")
        ttk.Label(info, textvariable=self.selection_var).pack(side="left", padx=(12, 0))

        fields = ttk.Frame(outer)
        fields.pack(fill="x", pady=(14, 0))
        ttk.Label(fields, text="Start").pack(side="left")
        ttk.Entry(fields, textvariable=self.start_var, width=10).pack(side="left", padx=(6, 14))
        ttk.Label(fields, text="End").pack(side="left")
        ttk.Entry(fields, textvariable=self.end_var, width=10).pack(side="left", padx=(6, 14))
        ttk.Button(fields, text="Draw Selection", command=self.draw_waveform).pack(side="left")
        ttk.Button(fields, text="Clear", command=self.clear_selection).pack(side="left", padx=(8, 0))

        buttons = ttk.Frame(outer)
        buttons.pack(fill="x", pady=(18, 0))
        ttk.Button(buttons, text="Play Full", command=self.play_full).pack(side="left")
        ttk.Button(buttons, text="Play Selection", command=self.play_selection).pack(
            side="left", padx=(8, 0)
        )
        ttk.Button(buttons, text="Use This Clip", command=self.apply_selection).pack(
            side="right"
        )

    def show_window(self):
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        x = max(0, (screen_width - width) // 2)
        y = max(0, (screen_height - height) // 2)
        self.window.geometry(f"{width}x{height}+{x}+{y}")
        self.window.lift()
        self.window.focus_force()

    def choose_file(self):
        filename = filedialog.askopenfilename(
            title=f"Select MP3 for {self.key.upper()}",
            filetypes=[("MP3 files", "*.mp3"), ("All files", "*.*")],
        )
        if filename:
            self.load_file(filename)

    def load_file(self, path):
        try:
            self.sound = pygame.mixer.Sound(path)
        except Exception as exc:
            messagebox.showerror("Load error", str(exc), parent=self.window)
            return

        self.path = path
        self.raw = self.sound.get_raw()
        self.length = self.sound.get_length()
        self.file_var.set(path)

        if not self.start_var.get().strip():
            self.start_var.set("0")
        self.draw_waveform()

    def on_press(self, event):
        if not self.sound:
            return
        self.drag_anchor = self.x_to_time(event.x)
        self.start_var.set(self.app.format_time_value(self.drag_anchor))
        self.end_var.set("")
        self.draw_waveform()

    def on_drag(self, event):
        if not self.sound or self.drag_anchor is None:
            return
        current = self.x_to_time(event.x)
        start = min(self.drag_anchor, current)
        end = max(self.drag_anchor, current)
        self.start_var.set(self.app.format_time_value(start))
        self.end_var.set(self.app.format_time_value(end))
        self.cursor_time = current
        self.draw_waveform()

    def on_release(self, event):
        if not self.sound or self.drag_anchor is None:
            return
        current = self.x_to_time(event.x)
        if abs(current - self.drag_anchor) < 0.03:
            self.start_var.set(self.app.format_time_value(current))
            self.end_var.set("")
        self.drag_anchor = None
        self.draw_waveform()

    def on_motion(self, event):
        if not self.sound:
            return
        self.cursor_time = self.x_to_time(event.x)
        self.cursor_var.set(f"Cursor: {self.cursor_time:.3f}s")

    def x_to_time(self, x):
        if self.length <= 0:
            return 0.0
        usable_width = self.canvas_width - self.margin * 2
        ratio = (x - self.margin) / usable_width
        ratio = max(0.0, min(1.0, ratio))
        return ratio * self.length

    def time_to_x(self, seconds):
        if self.length <= 0:
            return self.margin
        usable_width = self.canvas_width - self.margin * 2
        return self.margin + (seconds / self.length) * usable_width

    def draw_waveform(self):
        self.canvas.delete("all")
        self.canvas.create_text(
            self.canvas_width // 2,
            self.canvas_height // 2,
            text="Choose an MP3 file",
            fill="#d1d5db",
            font=("Segoe UI", 14, "bold"),
        )
        if not self.sound or not self.raw or self.length <= 0:
            return

        self.canvas.delete("all")
        mid_y = self.canvas_height // 2
        usable_width = self.canvas_width - self.margin * 2
        self.canvas.create_line(self.margin, mid_y, self.canvas_width - self.margin, mid_y, fill="#374151")

        frequency, sample_format, channels = pygame.mixer.get_init()
        bytes_per_sample = abs(sample_format) // 8
        bytes_per_frame = bytes_per_sample * channels
        total_frames = len(self.raw) // bytes_per_frame
        frames_per_column = max(1, total_frames // usable_width)

        for column in range(usable_width):
            frame_index = column * frames_per_column
            byte_index = frame_index * bytes_per_frame
            peak = 0
            end_byte = min(len(self.raw), byte_index + frames_per_column * bytes_per_frame)
            step = max(bytes_per_frame, ((end_byte - byte_index) // 24 // bytes_per_frame) * bytes_per_frame)

            for pos in range(byte_index, end_byte, step):
                sample = int.from_bytes(self.raw[pos:pos + 2], byteorder="little", signed=True)
                peak = max(peak, abs(sample))

            height = max(1, int((peak / 32768) * (self.canvas_height * 0.42)))
            x = self.margin + column
            self.canvas.create_line(x, mid_y - height, x, mid_y + height, fill="#60a5fa")

        start, end = self.safe_trim_values()
        if start is not None:
            start_x = self.time_to_x(start)
            self.canvas.create_line(start_x, 0, start_x, self.canvas_height, fill="#22c55e", width=2)
        if end is not None:
            end_x = self.time_to_x(end)
            self.canvas.create_line(end_x, 0, end_x, self.canvas_height, fill="#ef4444", width=2)
        if start is not None and end is not None:
            self.canvas.create_rectangle(
                self.time_to_x(start),
                0,
                self.time_to_x(end),
                self.canvas_height,
                fill="#1d4ed8",
                stipple="gray25",
                outline="",
            )
            self.canvas.tag_lower("all")

        for tick in range(int(self.length) + 1):
            if tick % max(1, int(self.length // 8) or 1) == 0:
                x = self.time_to_x(tick)
                self.canvas.create_line(x, self.canvas_height - 18, x, self.canvas_height, fill="#9ca3af")
                self.canvas.create_text(x, self.canvas_height - 28, text=f"{tick}s", fill="#d1d5db")

        self.refresh_selection_label()

    def safe_trim_values(self):
        try:
            return self.app.parse_time_value(self.start_var.get(), 0.0), self.app.parse_time_value(
                self.end_var.get(), None
            )
        except Exception:
            return None, None

    def refresh_selection_label(self):
        start, end = self.safe_trim_values()
        if start is None:
            self.selection_var.set("Selection: invalid")
        elif end is None:
            self.selection_var.set(f"Selection: {start:.3f}s -> end")
        else:
            self.selection_var.set(f"Selection: {start:.3f}s -> {end:.3f}s ({end - start:.3f}s)")

    def clear_selection(self):
        self.start_var.set("0")
        self.end_var.set("")
        self.draw_waveform()

    def play_full(self):
        if self.sound:
            self.sound.play()

    def play_selection(self):
        if not self.sound:
            return
        try:
            start, end = self.app.validate_trim_values(self.start_var.get(), self.end_var.get())
            clipped = self.app.trim_sound(self.sound, start, end)
            clipped.set_volume(self.data["volume"])
            clipped.play()
        except Exception as exc:
            messagebox.showerror("Selection error", str(exc), parent=self.window)

    def apply_selection(self):
        if not self.path:
            messagebox.showwarning("No file", "Choose an MP3 file first.", parent=self.window)
            return
        try:
            start, end = self.app.validate_trim_values(self.start_var.get(), self.end_var.get())
        except Exception as exc:
            messagebox.showerror("Selection error", str(exc), parent=self.window)
            return

        self.data["path"] = self.path
        self.data["start"] = start
        self.data["end"] = end if end is not None else ""
        self.app.update_row_from_data(self.key)
        self.app.load_sound(self.key)
        self.app.save_config()
        self.window.destroy()


class KeySoundApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Discord Soundboard")
        self.root.geometry("900x430")
        self.root.resizable(False, False)

        self.key_map = {
            key: {"path": "", "sound": None, "volume": 0.7, "start": 0.0, "end": ""}
            for key in KEYS
        }
        self.rows = {}
        self.devices = []
        self.listener = None
        self.is_running = False
        self.selected_device = ""

        self.init_audio()
        self.load_config()
        self.build_ui()
        self.show_window()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def init_audio(self, device_name=None):
        pygame.mixer.quit()
        pygame.quit()
        pygame.init()
        pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=512)
        pygame.mixer.init(devicename=device_name)
        pygame.mixer.set_num_channels(32)

    def get_output_devices(self):
        try:
            devices = list(sdl2_audio.get_audio_device_names(False))
        except Exception:
            devices = []

        unique = []
        for device in devices:
            if device not in unique:
                unique.append(device)
        return unique

    def build_ui(self):
        outer = ttk.Frame(self.root, padding=18)
        outer.pack(fill="both", expand=True)

        ttk.Label(outer, text="Discord Soundboard", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        ttk.Label(
            outer,
            text="This app can play sound effects. Discord mic mixing still needs a virtual audio device.",
            foreground="#555",
        ).pack(anchor="w", pady=(4, 18))

        device_frame = ttk.LabelFrame(outer, text="Sound effect output", padding=12)
        device_frame.pack(fill="x")

        self.device_var = tk.StringVar(value=self.selected_device)
        self.device_combo = ttk.Combobox(
            device_frame,
            textvariable=self.device_var,
            state="readonly",
            width=82,
        )
        self.device_combo.pack(side="left", fill="x", expand=True)
        ttk.Button(device_frame, text="Refresh", command=self.refresh_devices).pack(side="left", padx=(10, 0))
        self.refresh_devices(select_saved=True)

        sound_frame = ttk.LabelFrame(outer, text="Keys", padding=12)
        sound_frame.pack(fill="x", pady=(16, 0))

        headers = ("Key", "File", "Clip", "Edit", "Preview", "Volume")
        for column, header in enumerate(headers):
            ttk.Label(sound_frame, text=header, font=("Segoe UI", 9, "bold")).grid(
                row=0, column=column, sticky="w", padx=(0, 8), pady=(0, 6)
            )

        for index, key in enumerate(KEYS):
            row_index = index + 1
            ttk.Label(sound_frame, text=key.upper(), font=("Segoe UI", 11, "bold")).grid(
                row=row_index, column=0, sticky="w", padx=(0, 10), pady=8
            )

            file_var = tk.StringVar()
            clip_var = tk.StringVar()
            ttk.Label(sound_frame, textvariable=file_var, width=34).grid(
                row=row_index, column=1, sticky="w", pady=8
            )
            ttk.Label(sound_frame, textvariable=clip_var, width=20).grid(
                row=row_index, column=2, sticky="w", padx=(0, 8), pady=8
            )
            ttk.Button(
                sound_frame,
                text="Edit",
                command=lambda current_key=key: self.open_editor(current_key),
            ).grid(row=row_index, column=3, padx=(0, 8), pady=8)
            ttk.Button(
                sound_frame,
                text="Play",
                command=lambda current_key=key: self.preview_key(current_key),
            ).grid(row=row_index, column=4, padx=(0, 12), pady=8)

            volume_var = tk.IntVar(value=int(self.key_map[key]["volume"] * 100))
            slider = ttk.Scale(sound_frame, from_=0, to=100, orient="horizontal")
            slider.set(volume_var.get())
            slider.grid(row=row_index, column=5, sticky="ew", pady=8)

            volume_label = ttk.Label(sound_frame, text=f"{volume_var.get()}%", width=5)
            volume_label.grid(row=row_index, column=6, sticky="e", pady=8)

            self.rows[key] = {
                "file_var": file_var,
                "clip_var": clip_var,
                "slider": slider,
                "volume_label": volume_label,
            }
            slider.config(
                command=lambda value, current_key=key: self.update_volume(current_key, value)
            )
            self.update_row_from_data(key)

        sound_frame.columnconfigure(5, weight=1)

        control_frame = ttk.Frame(outer)
        control_frame.pack(fill="x", pady=(20, 0))

        self.toggle_button = ttk.Button(control_frame, text="Start hotkeys", command=self.toggle_running, width=18)
        self.toggle_button.pack(side="left")
        ttk.Button(control_frame, text="Stop all sounds", command=pygame.mixer.stop).pack(side="left", padx=(10, 0))

        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(control_frame, textvariable=self.status_var).pack(side="left", padx=(18, 0))

    def show_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = max(0, (screen_width - width) // 2)
        y = max(0, (screen_height - height) // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
        self.root.attributes("-topmost", True)
        self.root.after(800, lambda: self.root.attributes("-topmost", False))

    def refresh_devices(self, select_saved=False):
        self.devices = self.get_output_devices()
        self.device_combo["values"] = self.devices

        if not self.devices:
            self.device_var.set("")
            return

        if select_saved and self.selected_device in self.devices:
            self.device_var.set(self.selected_device)
            return

        preferred = [
            device for device in self.devices
            if "voicemeeter aux input" in device.lower()
        ]
        if not preferred:
            preferred = [
                device for device in self.devices
                if "voicemeeter" in device.lower()
            ]
        self.device_var.set(preferred[0] if preferred else self.devices[0])

    def open_editor(self, key):
        AudioClipEditor(self, key)

    def update_row_from_data(self, key):
        if key not in self.rows:
            return
        path = self.key_map[key]["path"]
        self.rows[key]["file_var"].set(Path(path).name if path else "No file")
        start = self.key_map[key]["start"]
        end = self.key_map[key]["end"]
        if not path:
            clip = "-"
        elif end in ("", None):
            clip = f"{self.format_time_value(start)}s -> end"
        else:
            clip = f"{self.format_time_value(start)}s -> {self.format_time_value(end)}s"
        self.rows[key]["clip_var"].set(clip)

    def update_volume(self, key, value):
        volume = max(0, min(100, int(float(value)))) / 100
        self.key_map[key]["volume"] = volume
        if key in self.rows:
            self.rows[key]["volume_label"].config(text=f"{int(volume * 100)}%")
        if self.key_map[key]["sound"]:
            self.key_map[key]["sound"].set_volume(volume)
        self.save_config()

    def load_sound(self, key):
        path = self.key_map[key]["path"]
        if not path:
            self.key_map[key]["sound"] = None
            return
        if not Path(path).exists():
            raise FileNotFoundError(path)

        start, end = self.validate_trim_values(self.key_map[key]["start"], self.key_map[key]["end"])
        source = pygame.mixer.Sound(path)
        sound = self.trim_sound(source, start, end)
        sound.set_volume(self.key_map[key]["volume"])
        self.key_map[key]["sound"] = sound
        self.key_map[key]["start"] = start
        self.key_map[key]["end"] = end if end is not None else ""
        self.update_row_from_data(key)

    def validate_trim_values(self, start_value, end_value):
        start = self.parse_time_value(start_value, default=0.0)
        end = self.parse_time_value(end_value, default=None)
        if start < 0:
            raise ValueError("Start time cannot be negative.")
        if end is not None and end <= start:
            raise ValueError("End time must be greater than start time.")
        return start, end

    def trim_sound(self, sound, start, end):
        if start == 0 and end is None:
            return sound

        frequency, sample_format, channels = pygame.mixer.get_init()
        bytes_per_sample = abs(sample_format) // 8
        bytes_per_frame = bytes_per_sample * channels
        raw = sound.get_raw()
        total_frames = len(raw) // bytes_per_frame

        start_frame = min(total_frames, int(start * frequency))
        end_frame = total_frames if end is None else min(total_frames, int(end * frequency))
        if end_frame <= start_frame:
            raise ValueError("Selected audio range is empty.")

        start_byte = start_frame * bytes_per_frame
        end_byte = end_frame * bytes_per_frame
        return pygame.mixer.Sound(buffer=raw[start_byte:end_byte])

    def parse_time_value(self, value, default):
        if value in ("", None):
            return default
        value = str(value).strip()
        if ":" not in value:
            return float(value)
        parts = [float(part) for part in value.split(":")]
        if len(parts) == 2:
            minutes, seconds = parts
            return minutes * 60 + seconds
        if len(parts) == 3:
            hours, minutes, seconds = parts
            return hours * 3600 + minutes * 60 + seconds
        raise ValueError("Use seconds, mm:ss, or hh:mm:ss.")

    def format_time_value(self, value):
        if value in ("", None):
            return ""
        numeric = float(value)
        return str(int(numeric)) if numeric.is_integer() else f"{numeric:.3f}".rstrip("0").rstrip(".")

    def preview_key(self, key):
        if not self.key_map[key]["path"]:
            self.open_editor(key)
            return
        try:
            self.load_sound(key)
        except Exception as exc:
            messagebox.showerror("Preview error", str(exc))
            return
        self.key_map[key]["sound"].play()
        self.save_config()

    def load_all_sounds(self):
        loaded = 0
        failed = []
        for key in KEYS:
            if not self.key_map[key]["path"]:
                self.key_map[key]["sound"] = None
                continue
            try:
                self.load_sound(key)
                loaded += 1
            except Exception as exc:
                print(f"Cannot load {key.upper()}: {exc}")
                failed.append(key.upper())

        if failed:
            messagebox.showwarning("Load failed", f"Cannot load sound for: {', '.join(failed)}")
        return loaded

    def on_press(self, key):
        if not self.is_running:
            return
        try:
            char = key.char.lower()
        except AttributeError:
            return
        if char in self.key_map and self.key_map[char]["sound"]:
            self.key_map[char]["sound"].play()

    def toggle_running(self):
        if self.is_running:
            self.stop()
        else:
            self.start()

    def start(self):
        selected_device = self.device_var.get()
        try:
            self.init_audio(selected_device or None)
        except Exception as exc:
            messagebox.showerror("Audio device error", str(exc))
            return

        loaded = self.load_all_sounds()
        if loaded == 0:
            messagebox.showwarning("No sound", "Add at least one MP3 file.")
            return

        self.selected_device = selected_device
        self.save_config()
        self.is_running = True
        self.toggle_button.config(text="Stop hotkeys")
        self.status_var.set(f"Running on: {selected_device or 'default output'}")
        self.listener = keyboard.Listener(on_press=self.on_press)
        self.listener.start()

    def stop(self):
        self.is_running = False
        if self.listener:
            self.listener.stop()
            self.listener = None
        pygame.mixer.stop()
        self.toggle_button.config(text="Start hotkeys")
        self.status_var.set("Stopped")

    def load_config(self):
        if not CONFIG_FILE.exists():
            return
        try:
            config = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except Exception:
            return

        self.selected_device = config.get("output_device", "")
        sounds = config.get("sounds", {})
        for key in KEYS:
            data = sounds.get(key, {})
            self.key_map[key]["path"] = data.get("path", "")
            self.key_map[key]["volume"] = float(data.get("volume", 0.7))
            self.key_map[key]["start"] = data.get("start", 0.0)
            self.key_map[key]["end"] = data.get("end", "")

    def save_config(self):
        config = {
            "output_device": self.device_var.get() if hasattr(self, "device_var") else "",
            "sounds": {
                key: {
                    "path": self.key_map[key]["path"],
                    "volume": self.key_map[key]["volume"],
                    "start": self.key_map[key]["start"],
                    "end": self.key_map[key]["end"],
                }
                for key in KEYS
            },
        }
        CONFIG_FILE.write_text(json.dumps(config, indent=2), encoding="utf-8")

    def on_close(self):
        if self.is_running:
            self.stop()
        self.save_config()
        pygame.mixer.quit()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = KeySoundApp(root)
    root.mainloop()
