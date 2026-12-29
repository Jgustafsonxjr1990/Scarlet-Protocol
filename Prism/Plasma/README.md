# Scarlet Protocol 10.3 for Plasma 6

Black Glass brings scarlet reflections to Plasma panels, window frames and menus. It includes the Afterglow launcher and splash, four animated wallpapers, eight KWin effects, Pointer Light for X11, and matching application and terminal colors. The Plasma components keep their own 10.3 version numbers in the Prism suite.

## Install the choices

Open a terminal in this `Plasma` directory. Use your normal desktop account with Python 3.9 or later on Linux. Keep this directory for verification and removal.

```sh
python3 install.py plan
python3 install.py install
python3 install.py verify
```

These commands copy files into your per-user XDG directories. They leave your settings, login, layout, shell files and running session alone. **Nothing is enabled automatically.** Reopen System Settings after installing. If choices are missing, sign out and back in when convenient.

To install fewer components, append one or more group names to the command, for example `python3 install.py install desktop effects`. Use the same groups for verification.

| Group | Included |
| --- | --- |
| `desktop` | Global theme, colors, Plasma style, Aurorae decoration, splash, Afterglow launcher, animated wallpapers and a Black Glass still |
| `effects` | Eight optional KWin effects |
| `toolkits` | Kvantum theme, Qt5ct and Qt6ct palettes, GTK 3 and 4 theme with source notices |
| `pointer` | Pointer Light for a composited local Plasma X11 session |
| `terminal` | Konsole colors and tab style, Neovim, Zsh and Vivid palettes |

The installer expects ordinary directories under your home, including the XDG locations. It checks the whole selection for conflicts before copying. A matching existing component stays yours. A different or linked component stops installation. You can leave that group out. The receipt at `${XDG_STATE_HOME:-$HOME/.local/state}/scarlet-protocol-plasma/10.3.json` records only components the installer added.

## Apply without replacing your layout

1. Note your current selections so you can switch back. In **System Settings → Colors & Themes**, choose **Scarlet Protocol • Afterglow** individually under **Colors**, **Plasma Style** and **Window Decorations**. The decoration needs the Plasma 6 Aurorae engine. Choose the matching **Splash Screen** if desired.
2. If using **Global Theme**, keep **Desktop and window layout** unchecked. Applying a global theme can also reset wallpaper and pointer choices. Recheck them after applying. This package ships no panel layout.
3. Right-click the desktop and open **Configure Desktop and Wallpaper**. Try **Scarlet Protocol • Satin** with **Fast** motion, **30%** glow, **Center** placement and **Show time and date** enabled. **Black Glass** adds rain and reflections. **Instrument** pairs a rotating ring with a clock or local CPU and memory readings. The latter use the KDE System Monitor sensor module. **Afterglow** adds a skyline, storm and moving lights. Each scene includes a still setting. For a plain image use `data/wallpapers/ScarletAfterglow/contents/images/1586x992.png`.
4. To try the optional launcher, use **Add Widgets** and search for **Afterglow Launcher**. Keep your usual launcher until you are happy with the new one. Pinned and recent applications are local to the widget.
5. Select your preferred icons separately. The shared Prism artwork works without a GNOME session or Shell extensions.

### Optional Prism icons

If **Scarlet Protocol 10.8 • Prism** is already available under **Colors & Themes → Icons**, you can select it directly. For the dedicated Plasma variant with Breeze fallback, use the [shared artwork](../GNOME/data/icons/ScarletProtocol10GNOME/) and [Plasma index](../GNOME/tools/icons/index-plasma.theme) from the full suite. Run this from the `Plasma` directory.

```sh
icons="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
mkdir -p "$icons" &&
mkdir "$icons/ScarletProtocol10" &&
cp -R -- ../GNOME/data/icons/ScarletProtocol10GNOME/. "$icons/ScarletProtocol10/" &&
cp -- ../GNOME/tools/icons/index-plasma.theme "$icons/ScarletProtocol10/index.theme"
```

The second `mkdir` stops the copy if that theme ID already exists. Leave an existing installation intact. After a successful copy, select **Scarlet Protocol 10.8 • Prism (Plasma)**. This copy uses about 75 MiB on a typical Linux filesystem.

### Effects and pointer

In **Desktop Effects**, search for **Scarlet Protocol 10**. Enable the effects you want. Use one provider for each animation to avoid overlapping transitions.

| Effect | Motion |
| --- | --- |
| Ignition | Window open and close |
| Overdrive | Maximize and restore |
| Recall | Minimize to and restore from the task manager |
| Slipstream | Move overlapping windows aside when raising another |
| Contour | Trace the newly focused frame |
| Inertia | Reflections during moves and resizes |
| Aperture | Illuminate the launcher, popups and menus |
| Transit | Switch virtual desktops |

The effects target KWin 6 with OpenGL compositing. The original desktop targeted Plasma 6.7 on X11. KWin versions and graphics drivers can affect the animations. Wayland behavior has not been verified.

**Pointer Light works only on local X11.** It keeps the existing pointer theme. It needs system Python 3, PyQt6 with QtWidgets and QtDBus, xcffib, the Qt XCB plugin, a compositor, a session bus and a compatible screen locker. From a terminal use the following commands separately.

```sh
pointer="${XDG_DATA_HOME:-$HOME/.local/share}/scarlet10/cursor/scarlet-cursor"
"$pointer" --settings
"$pointer" &
"$pointer" --status
"$pointer" --stop
```

Start and stop take effect in your session. Settings are kept separately. See [Pointer Light](cursor/README.md) for local data use, reduced motion and lock behavior.

### Applications and terminals

Use Kvantum Manager to select **ScarletProtocol10** if you already use Kvantum. Select the matching colors in Qt5ct or Qt6ct only where those applications manage Qt settings. GTK applications that support theme selection can use **Scarlet Protocol • Afterglow**. Some toolkit versions and sandboxed applications choose their own styles. No global CSS imports are installed.

The terminal group adds **Scarlet Protocol 10 • Black Glass** to Konsole's profile appearance choices. Edit a copy of your normal profile. If desired, select `tabs.css` as the tab bar stylesheet. The remaining files live in `${XDG_DATA_HOME:-$HOME/.local/share}/scarlet10/terminal`.

- In Neovim, try these two lines without editing your configuration. The scheme also uses `base16-colorscheme` when available.

  ```vim
  :lua vim.opt.runtimepath:prepend((vim.env.XDG_DATA_HOME or vim.fn.expand("~/.local/share")) .. "/scarlet10/terminal/nvim")
  :colorscheme scarlet-protocol-10
  ```

- In a fresh Zsh, try `source "${XDG_DATA_HOME:-$HOME/.local/share}/scarlet10/terminal/scarlet-protocol-10-highlighting.zsh"` after loading your syntax highlighting plugins. This palette supports both Fast Syntax Highlighting and zsh-syntax-highlighting. `prompt-colors.zsh` supplies color variables for custom prompts.
- With Vivid installed, use `vivid generate "${XDG_DATA_HOME:-$HOME/.local/share}/scarlet10/terminal/scarlet-protocol-10.yml"` to print the palette. `palette.json` lists the semantic and ANSI colors for other tools.

## Switch back or remove

First select the previous colors, style, decoration, splash, wallpaper, toolkit settings, terminal profile and icons you changed. Disable the Scarlet effects and re-enable your prior effects. Remove the optional launcher widget, stop Pointer Light and undo any lines you personally saved in shell or editor configurations. Then run the following command from this same package.

```sh
python3 install.py uninstall
```

A group argument limits removal to that group. The installer compares recorded destinations, original sources and installed contents before removing anything. If a component has changed, back up your edits and review the reported path. Unchanged groups can be removed separately. Personal settings, independently installed components, the shared icons and empty parent directories remain. After switching away from the optional icon themes on every desktop that uses them, remove only the copies you created under `icons/`. The dedicated Plasma copy is `ScarletProtocol10` and the optional local overlay is `ScarletPrismLocalKDE`.

## Source and notices

The 29 December 2026 package keeps editable QML, GLSL, JavaScript, vector art, Python and palettes. **Instrument** uses new Scarlet lettering and its own package ID. The installer omits profile selection and automatic startup. The look-and-feel defaults omit wallpaper, icon and sound overrides. The two original shader programs are beside their compiled Qt resources. With Qt Shader Baker 6.11.2, run `qsb --qt6 -o glass.frag.qsb glass.frag` in either Black Glass shader directory, or substitute `storm.frag` for Afterglow. The Aurorae `decoration.svgz` is a gzip copy of the adjacent SVG.

Component notices apply independently. See [MIT](licenses/MIT.txt) for Ignition, Overdrive and Recall, [GPL version 2](licenses/GPL-2.txt) or later for the other KWin effects, Plasma wallpapers, launcher and global theme, [CC0](licenses/CC0-1.0.txt) for the Plasma style and Aurorae frame, and [GPL version 3](licenses/GPL-3.txt) or later for the installer, Pointer Light and Neovim colorscheme. See the [Kvantum attribution](config/Kvantum/ScarletProtocol10/README.md) and [GTK source notices](data/themes/ScarletProtocol10/licenses/) for the adapted toolkit themes. The GTK package preserves its upstream LGPL notices. System Qt, KDE, GTK, Python and font packages are external dependencies.
