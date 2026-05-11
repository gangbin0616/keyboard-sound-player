# Virtual Audio Driver Research

## Problem

Discord needs an input device. To make this app appear directly as a microphone, Windows must expose a virtual capture endpoint.

## Likely Starting Point

Microsoft SysVAD is the standard sample for virtual audio device drivers.

Repository:

```text
https://github.com/microsoft/Windows-driver-samples/tree/main/audio/sysvad
```

## Requirements

- Visual Studio with Desktop development tools.
- Windows Driver Kit.
- Driver signing certificate or test-signing mode during development.
- Administrator permissions for install/uninstall.
- Reboot may be required during driver work.

## Risks

- Driver crashes can destabilize audio or the OS.
- Unsigned drivers are not practical for normal users.
- Debugging is much slower than app-level development.
- Distribution is significantly more complex than a normal Python app.

## Open Questions

- Can the first prototype expose only a virtual capture endpoint?
- What is the simplest app-to-driver PCM transport?
- Can physical mic mixing stay in user mode?
- What signing path is realistic for a public GitHub project?

## Practical Interim Plan

Use Voicemeeter for real Discord routing while the app handles:

- Clip editing.
- Soundboard playback.
- Device selection.
- User guidance.

