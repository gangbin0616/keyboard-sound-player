# Progress

## 2026-05-12

### Done

- Built initial Q/W/E/R soundboard app.
- Added per-key MP3 assignment.
- Added per-key volume.
- Added overlapping playback.
- Added selectable audio output device.
- Added config persistence through `soundboard_config.json`.
- Reworked clip trimming into a visual editor:
  - Choose MP3.
  - Display waveform.
  - Show cursor time.
  - Drag to select a clip.
  - Preview full file or selected clip.
  - Save selected clip back to key.
- Centered and foregrounded the app window on launch.
- Cleaned README.

### Current State

The app works as a local soundboard and can output to Voicemeeter. Discord routing still depends on Voicemeeter or another virtual audio device.

### Next

- Create GitHub repository and push initial code.
- Improve app setup flow for Voicemeeter users.
- Add an in-app routing checklist.
- Research Windows virtual microphone driver options.

### GitHub Publishing

- Local Git repository is initialized.
- Initial commit exists on `main`.
- `origin` is set to `https://github.com/gangbin0616/keyboard-sound-player.git`.
- Added `scripts/publish_github.ps1` to create/push the GitHub repo when GitHub CLI is available.
