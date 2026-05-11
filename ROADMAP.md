# Roadmap

## Phase 1: Usable Soundboard

- Q/W/E/R hotkeys.
- MP3 loading.
- Visual clip selection.
- Preview selected clip.
- Per-key volume.
- Overlapping playback.
- Device selection.

## Phase 2: Easier Audio Routing

- Prefer `Voicemeeter AUX Input` automatically when available.
- Warn if output is likely set to desktop/default instead of a virtual input.
- Add an app panel explaining:
  - App output device.
  - Voicemeeter B1 routing.
  - Discord input device.
- Add simple "test tone" button.

## Phase 3: Better App Packaging

- Package as `.exe`.
- Add app icon.
- Store config in a user app data directory.
- Add portable release ZIP.

## Phase 4: Virtual Driver Research

- Study Microsoft SysVAD sample.
- Determine minimum viable virtual capture endpoint.
- Decide app-to-driver audio transport:
  - Shared memory.
  - Named pipe.
  - Loopback render endpoint.
- Document driver signing requirements.
- Build a prototype in a separate driver project.

## Phase 5: Integrated Virtual Mic

- Installer for app + signed driver.
- App routes soundboard output directly into virtual mic.
- Optional physical mic mixing.
- Discord sees one dedicated input device.

