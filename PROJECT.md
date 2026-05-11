# Project Notes

## Goal

Build a Windows soundboard for Discord that lets users:

- Bind sound effects to Q/W/E/R.
- Use MP3 files.
- Trim clips visually.
- Preview clips before assigning them.
- Control volume per sound.
- Play overlapping sounds.
- Route sound effects into Discord voice.

## Current Architecture

The app is a Python/Tkinter desktop app using:

- `pygame` for MP3 loading and playback.
- `pynput` for global Q/W/E/R hotkeys.
- Tkinter Canvas for a lightweight waveform/clip editor.

## Important Constraint

Discord only accepts audio from Windows input devices. A normal desktop app cannot appear as a microphone without a virtual audio driver or an existing virtual audio mixer.

Current practical routing:

```text
Soundboard app -> Voicemeeter AUX Input -> Voicemeeter Output -> Discord input
Physical mic   -> Voicemeeter Hardware Input 1 -> Voicemeeter Output -> Discord input
```

Long-term idea:

- Investigate a dedicated virtual audio driver based on Microsoft SysVAD.
- Keep the app usable with Voicemeeter while driver work is researched.

## Non-Goals For Now

- No kernel driver install from the app yet.
- No bundled copyrighted audio files.
- No automatic Discord setting changes.

