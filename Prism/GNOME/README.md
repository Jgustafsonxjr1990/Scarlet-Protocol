# Scarlet Protocol 10.8 · Prism for GNOME 51

![The floating bar, dock and quick controls](preview/Files-and-Quick-Settings.png)

Three slashes open Activities. The shield opens the app grid. Follow the red edge across overlapping windows when you change focus. Drag a window to see its corner trails. Minimize, maximize and close each have their own motion.

## Install on GNOME 51

Use the extracted directory in a permanent location. You need GNOME Shell 51, the User Themes extension, GSettings, Python 3 with PyGObject, GTK 4, libadwaita and GNOME desktop schemas. Dash to Dock is optional. Save work before signing out. Run as the desktop user.

```sh
sha256sum --check --quiet SHA256SUMS
./desktop-theme apply
./desktop-theme verify
```

The installer links this folder to your user theme, icons, sounds, wallpaper and extensions. It selects dark mode, the red accent and the GNOME Terminal palette where available, and adds a GTK 4 stylesheet import. Keep the folder in place. If an earlier Scarlet installation is active, undo it from its original folder first. Sign out and back in to load new Shell code. Reopen applications for GTK changes. Sandboxed apps and apps drawing their own controls may keep their original styling.

## Personalize

Open **Scarlet Protocol** in Activities or run `./scarlet studio`. Pick Cruise, Prism, Overdrive or Still. Tune individual animations, drag distance, pointer light, slider illumination and wallpaper. Save a profile, load it or undo the last change. GNOME's reduced motion preference takes precedence.

- `./scarlet ignition` selects the animated glass scene. `./scarlet satin` switches to the reactive surface. Both update light and dark wallpaper choices.
- `./scarlet motion`, `./scarlet lighting` and `./scarlet prism` open the extension preferences. `./scarlet status` lists active components.
- `./launcher-icons plan` lists supported iCloud and Gemini Snap shortcuts with hard-coded artwork. `./launcher-icons apply` creates per-user overrides. Run `./launcher-icons undo` before a Snap upgrade, then reapply to refresh. The desktop installer never requires this optional step.

![Effects controls](preview/Studio.png)
![iCloud icons](preview/iCloud-Prism.png)
![Window effects recorded in an isolated GNOME 51 session](preview/Motion.webp)

## Restore

Run `./desktop-theme undo` from this folder, then sign out and back in. The installer stores its recovery record under the user state directory in `scarlet51`. It retains later user edits. If a launcher conflicts, save your edited copy before reconciling it with the generated file. The system login and boot files are separate.

## Optional login artwork

The included `login-theme` targets the Kali GNOME 51 GDM paths only. Run `./login-theme test` without root to test the overlay. Review the helper and your distribution's configuration before any privileged installation. A desktop install never restarts the display manager or changes the bootloader.

See the adjacent license and attribution files, including [icon sources](data/icons/ScarletProtocol10GNOME/ATTRIBUTION.md) and [toolkit notices](data/themes/Scarlet-Protocol-10-GNOME/licenses/). Application names identify compatible launchers. This is an independent theme.

![Navigation and notification controls](preview/Arrows.png)
![Volume and brightness](preview/Sliders.png)
