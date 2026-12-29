# Scarlet Protocol 10.3 for Chrome

The native Black Glass theme, animated dashboard and optional website lighting are independent. You can use the browser theme alone or pair it with any of the extras below.

## Load a component

1. Extract this directory to a permanent location. If upgrading, export your current dashboard settings first. The export includes your notes, tasks, shortcuts and saved city. Keep it private.
2. Open `chrome://extensions`, enable **Developer mode**, and choose **Load unpacked**. Select **one numbered folder containing a manifest** from the table. Repeat only for the components you want.
3. For the dashboard, open a new tab and confirm **Keep it** if prompted. Only one extension can control New Tab. Disable any conflicting override before testing this one. The dashboard toolbar button also opens it directly.

| Load unpacked | Result |
| --- | --- |
| `01-Theme` | Original Blackout Glow colors, 32 px slits and static ruby lighting along the native tabs and toolbar |
| `02-Animated-New-Tab` | Moving reflections, clock, search, shortcuts, system readings, weather, focus timer, checklist and scratchpad |
| `05-Web-Edges-Optional` | A thin scarlet rim and button highlights on ordinary HTTP and HTTPS sites. This extension requests access to those pages. |

The outer directory and folders 03, 04 and 06 are companion files. Chrome cannot load them as extensions. Chrome controls its native tab geometry, Settings colors and internal pages.

## Dashboard

- Open **Customize** or right-click the dashboard toolbar button and select **Options**. Choose the clock, second time zone, glow, motion, background dimmer and widgets. **Show background only** hides the dashboard until you press **Esc**. Hidden tabs pause motion. System reduced motion takes priority.
- Press **Alt+K** for commands or **/** for search while the page has focus. The **Checklist** holds 30 tasks. Add up to 24 shortcuts. **Focus timer** offers 15, 25 and 50 minute sessions and a five-minute break. Enable and test the local completion sound if desired. Keep a dashboard tab open to hear it.
- The **System** panel uses Chrome's CPU and memory APIs. CPU needs two samples. The graph button opens a history of up to 30 samples held in this tab. High usage starts at 80% and clears below 70%.
- **Open tabs** requests optional access to tab titles and addresses when enabled. It supports switching, pinning, muting and closing tabs in the current window.
- Notes and dashboard state stay in the browser's local storage. Searches use your chosen provider. Weather sends city queries and forecast coordinates to Open-Meteo after permission. Use **Choose city → Remove saved city** to clear the saved location and local forecast. The optional Web Edges component draws in the top page, makes no network requests and stores nothing.

### Optional Linux sensors

CPU and memory work without this helper. For GPU usage, temperature and local traffic, open **Connect sensors**. Copy the displayed command into a terminal opened in `03-Linux-Sensors`. It should contain your dashboard's 32-letter ID from `chrome://extensions`. Replace `DASHBOARD_ID` in the examples with that value. Add `--browser chromium` to every command for Chromium.

```sh
python3 install.py DASHBOARD_ID
python3 install.py DASHBOARD_ID --verify
```

Choose **Connect** on the dashboard and approve the optional native messaging permission. A tab refresh may be needed on the first grant. The helper runs as your user and registers only this extension ID. It reads local Linux counters from `/sys` and `/proc`. It can use the installed system tools `nvidia-smi` and `iw` when present. Hardware support varies. Traffic rates come from byte counters. They measure current use, without running a speed test.

Registration uses `org.scarletprotocol.sensors` in your browser's per-user `NativeMessagingHosts` directory. The helper is copied under `${XDG_DATA_HOME:-$HOME/.local/share}/scarlet-protocol/sensors/`. The installer targets standard Linux Chrome and Chromium profiles, requires Python 3 and refuses conflicting files or linked destinations. Sandboxed browsers and custom profile roots may use different native messaging paths. Older sensor helpers use a different registration, so run the included installer for this edition.

### Optional Plasma controls and Clear New Tab

- **04-KDE-Window-Controls** contains the classic Blackout Aurorae frame. If you use the [Plasma 10.3 frame](../Plasma/README.md), you can simply enable **Use system title bar and borders** in Chrome's Appearance settings. For the older frame, copy `ScarletProtocolGlobal` from folder 04 into `${XDG_DATA_HOME:-$HOME/.local/share}/aurorae/themes/` only if absent. Select **Scarlet Protocol — Blackout** under Plasma **Window Decorations**. This affects other system-decorated windows too.
- **06-Clear-New-Tab-Optional** contains a looping wallpaper for people who already use Clear New Tab. Choose `Scarlet-Protocol-Animated.gif` in that extension's wallpaper picker. Disable the Scarlet dashboard override while using it. Clear New Tab is a separate product and is not bundled.

## Upgrade and remove

Chrome uses the unpacked directory path to derive an extension ID. When changing directories, export from the old dashboard before switching, then import into the new one. Import replaces dashboard data, pauses imported timers and disconnects optional sensors. Check your data before removing the old dashboard. For in-place file changes, close old dashboard tabs and use **Reload** at `chrome://extensions`.

1. Before changing the dashboard ID or removing the extension, choose **Manage sensors → Disconnect** if connected. From the original `03-Linux-Sensors` directory, run `python3 install.py DASHBOARD_ID --remove` with the original ID and the same browser option. The helper stops on a mismatch to preserve changes.
2. Export any dashboard data you want to keep. Disable or remove the dashboard and optional Web Edges at `chrome://extensions`. Reload websites after disabling Web Edges. Use **Settings → Appearance → Reset to default** to remove the theme.
3. Restore your previous window decoration before removing any Blackout folder you copied. Restore the prior wallpaper in Clear New Tab if you changed it.

## Source and notices

The 29 December 2026 package includes a revised sensor registration, a new local timer cue and Plasma 6 metadata for the classic window controls. The original browser palette uses `#101116`, `#e41951` and `#ff0051`. From this directory, `python3 01-Theme/generate.py` regenerates the ten native textures using `rsvg-convert`. The dashboard texture comes from `satin.svg`. The short focus cue is the suite's Scarlet Vault `outcome-success.oga`, with renderer and score in [Scarlet Vault](../GNOME/data/sounds/scarlet-vault/) at the suite root. Folder 06 includes the wallpaper generator, which needs Python and Pillow. These generators are optional and rewrite only their generated artwork.

The bundled DejaVu Sans Condensed and DejaVu Sans Mono fonts retain the [original notices](02-Animated-New-Tab/fonts/LICENSE.txt) and the embedded [display](02-Animated-New-Tab/fonts/display-LICENSE.txt) and [mono](02-Animated-New-Tab/fonts/mono-LICENSE.txt) license texts, including the Arev attribution. The classic Aurorae decoration retains [CC0](04-KDE-Window-Controls/CC0-1.0.txt). Individual component notices and the suite's license apply.
