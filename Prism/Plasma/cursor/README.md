# Scarlet Protocol • Pointer light

A local X11 companion for Scarlet Protocol 10.3.0. A fine red filament follows
motion, with a second reflection during drags. Left presses have a single
ring, right presses use two opposing arcs, and middle presses show an iris.
The light fades away at rest. Your existing pointer theme, hotspot and size
stay in control.

## Controls

Keep the executable and its Python files together. Run these commands from
the cursor directory inside your Plasma X11 session.

| Command | Result |
| --- | --- |
| `./scarlet-cursor` | Start the light. A second launch reports the running instance. |
| `./scarlet-cursor --settings` | Preview or change the lighting. With the service stopped, this only edits preferences for next time. |
| `./scarlet-cursor --status` | Print one JSON line. Exit 0 means running, exit 3 means stopped. |
| `./scarlet-cursor --reload` | Re-read saved preferences. Exit 3 means stopped. |
| `./scarlet-cursor --stop` | Stop this instance, including its settings window. Also succeeds if already stopped. |

The **Enabled** switch pauses the light while keeping the controller
available. **Apply** saves changes and updates the running light. **OK**
also closes the panel. **Cancel** discards any changes since the last save.
To restore the inherited colors, sizes and timings, choose **Use KWin
settings** and **Apply**. This also restores the companion's own controls
to their defaults. No KWin or pointer theme configuration is written.

**Reduced motion** removes the trail and replaces the animated rings with a
stationary 135 ms click indicator. Turn off **Click rings** to remove this
indicator as well. The KDE setting `[KDE] AnimationDurationFactor=0` in
`kdeglobals` forces reduced motion at startup or reload.

## Local preferences

The optional file `$XDG_CONFIG_HOME/scarlet10/cursor.ini` defaults to
`~/.config/scarlet10/cursor.ini`. The settings window writes only differences
from the inherited defaults, using an atomic save. The file is unnecessary
for normal startup. For example, to keep a shorter, softer trail with brief
click feedback, set the following values and run the reload command.

```ini
[Light]
Intensity=82
TrailLength=156
TrailLife=310
ClickLife=570
```

Names use the capitalization shown. Values outside numerical limits are
clamped. Lengths are in physical pixels. The editable color is the center
of the filament or ring. Scarlets `#ff0051` and `#e41951` continue to tint
the outer reflections.

| Option | Range or type | Default without KWin preferences |
| --- | --- | --- |
| `Enabled`, `TrailEnabled`, `DragFeedback`, `ClickEnabled` | boolean | true |
| `ReduceMotion`, `DragOnly` | boolean | false |
| `Intensity` | 0–150% | 100 |
| `TrailLength` | 60–288 px | 216 |
| `TrailWidth` | 10–60 tenths of a pixel | 25 |
| `TrailLife` | 100–750 ms | 402 |
| `Spacing` | 2–12 px between geometry samples | 6 |
| `TrailColor` | #RRGGBB | `#ff0051` |
| `TrailGlow`, `ClickGlow` | 0–150% | 100 |
| `TrailOpacity`, `ClickOpacity` | 0–100% | 100 |
| `ClickSize` | 14–65 px of radial expansion | 33 |
| `ClickLife` | 200–1300 ms | 760 |
| `Stroke` | 15–75 units, 25 per pixel | 46 |
| `Color0`, `Color1`, `Color2` | left, right, middle in #RRGGBB | `#ff0051`, `#e41951`, `#ff6384` |

The `[Effect-scarletpointer]` group in `kwinrc` supplies matching colors,
glows, opacities, lifetimes, `TrailWidth`, `DragOnly`, `Spacing`, `ClickSize`
and `Stroke` before local overrides. The companion has its own rendering
styles and uses pointer presses directly. The original plugin's style
numbers, triggers and keyboard shortcuts are unused.

## Runtime and privacy

Uses the system Python 3, PyQt6 with QtWidgets and QtDBus, Qt's XCB platform
plugin and python3-xcffib. Requires a local X11 display with alpha visuals,
Shape 1.1, XFixes and XInput 2.1, an active compositing manager, a session
D-Bus and a compatible screen locker.

The transparent surface is at most 638 × 638 px. It cannot take focus.
Qt input transparency and an independently checked empty X Shape input
region let clicks pass through. The surface hides when the last effect
expires and the frame timer stops. Only a periodic session health check
continues alongside event notifications.

The renderer uses passive XInput pointer notifications, samples the current
pointer position, and remembers up to 72 recent motion samples and six
presses for drawing. Data expires in memory or clears immediately on
suspension. There are no keyboard subscriptions, input grabs, event logs,
screen captures, audio or network requests. The settings preview uses
synthetic curves. One process owns `org.scarletprotocol.Cursor` on the
session bus. The object `/Cursor` exposes `Status`, `Settings`, `Reload`
and `Stop` on the interface of the same name as the service.

## Status and limits

- `ready` means lighting is armed. `overlayVisible` is normally false when idle.
- `locked` and `unknown-lock` suppress rendering and pointer subscriptions.
  The locker must answer `org.freedesktop.ScreenSaver.GetActive` at
  `/ScreenSaver` with a fresh false reply. Owner loss and lock signals close
  the gate immediately. Health checks run every 1.25 s with a 350 ms timeout.
- `fullscreen` follows the active window's EWMH fullscreen state. A borderless
  app that omits that flag may still show the light. `unknown-focus` and
  `no-compositor` also pause rendering.
- `disabled` means no visible channel is enabled. `stopped` means there is
  no running instance. Session or display connection errors stop the client.
- A fast sweep may run ahead of the latest composited frame. Distant rings
  fade out at the edge of the moving surface. Multiple presses of the same
  button within one frame may merge. Wheel events do not create rings.
- The companion targets local X11 sessions. It does not register a KWin
  plugin, modify startup settings or provide a Wayland implementation.

The Python source is licensed under GPL-3.0-or-later. It uses the system
Qt, PyQt6 and xcffib packages. No pointer artwork or third-party executable
is bundled.
