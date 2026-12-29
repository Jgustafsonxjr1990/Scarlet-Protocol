// SPDX-License-Identifier: GPL-3.0-or-later
import Adw from 'gi://Adw';
import Gio from 'gi://Gio';
import Gdk from 'gi://Gdk';
import Gtk from 'gi://Gtk';
import {ExtensionPreferences} from 'resource:///org/gnome/Shell/Extensions/js/extensions/prefs.js';

export default class ScarletPreferences extends ExtensionPreferences {
    fillPreferencesWindow(window) {
        const settings = this.getSettings('org.gnome.shell.extensions.scarlet-motion51');
        const group = (page, title, description) => {
            const g = new Adw.PreferencesGroup({title, description});
            page.add(g);
            return g;
        };
        const switches = (g, list) => {
            for (const [key, title, subtitle] of list) {
                const row = new Adw.SwitchRow({title, subtitle});
                settings.bind(key, row, 'active', Gio.SettingsBindFlags.DEFAULT);
                g.add(row);
            }
        };
        const windows = new Adw.PreferencesPage({title: 'Desktop', icon_name: 'preferences-desktop-display-symbolic'});
        switches(group(windows, 'Prism • Window effects', 'Window lighting follows the GNOME animation and reduced motion settings.'), [
            ['ignition', 'Open', 'Separate two illuminated bevels to reveal a new window'],
            ['blackout', 'Power down on close', 'Close the shutters into one glowing line that cuts out at the center'],
            ['recall', 'Minimize and restore', 'Compress the window into three glass slits that travel to the dock'],
            ['overdrive', 'Maximize and unmaximize', 'Expand a luminous frame and lock its corners into place'],
            ['inertia', 'Move and resize', 'Light the leading edge when moving. Ruler marks follow the edge you resize.'],
            ['wake', 'Trailing corners', 'Trace the moving corners with staggered red brackets. Requires Move and resize.'],
            ['contour', 'Contour', 'Trace the edges of a newly focused window'],
            ['slipstream', 'Raise overlapping windows', 'Click a background window to sweep three scarlet tracks across the overlap.'],
            ['transit', 'Transit', 'Light the front window when changing workspaces'],
        ]);
        const optics = group(windows, 'Window lighting', 'Use shorter transitions for faster motion. The desktop’s reduced motion setting takes priority.');
        for (const [key, label, lo, hi] of [['timing', 'Duration (%)', 70, 160], ['window-light', 'Glow (%)', 30, 150]]) {
            const row = Adw.SpinRow.new_with_range(lo, hi, 5);
            row.title = label;
            settings.bind(key, row, 'value', Gio.SettingsBindFlags.DEFAULT);
            optics.add(row);
        }
        switches(group(windows, 'Panel', 'Sound follows the desktop event sound setting.'), [
            ['panel-rails', 'Panel illumination', 'Send light down both edges when the pointer enters the top bar'],
            ['prism-sliders', 'Illuminated sliders', 'Add scarlet lighting and three glowing slits to the volume and brightness controls in Quick Settings.'],
            ['aperture', 'Aperture', 'Reflect a line of light across panel menus'],
            ['panel-sound', 'Menu sound', 'Play the selected theme’s menu sound'],
        ]);
        const detail = new Adw.PreferencesPage({title: 'Timing', icon_name: 'preferences-system-time-symbolic'});
        const traces = group(detail, 'Drag and focus', 'Choose how far the illuminated brackets travel and how windows appear when selected.');
        const speed = group(detail, 'Individual timings', 'These percentages multiply Duration on the Desktop page. The effective range is 65–175%.');
        for (const [key, label, lo, hi, step, dest] of [
            ['drag-traces', 'Sets of corners', 1, 3, 1, traces],
            ['drag-distance', 'Trail distance (%)', 35, 150, 5, traces],
            ['launch-time', 'Open (%)', 65, 160, 5, speed],
            ['close-time', 'Close (%)', 65, 160, 5, speed],
            ['sweep-time', 'Focus and overlap (%)', 65, 160, 5, speed],
            ['drag-time', 'Drag lighting decay (%)', 65, 160, 5, speed],
            ['dock-time', 'Minimize (%)', 65, 160, 5, speed],
            ['restore-time', 'Restore from dock (%)', 65, 160, 5, speed],
            ['size-time', 'Maximize and unmaximize (%)', 65, 160, 5, speed],
            ['panel-time', 'Panel and menus (%)', 65, 160, 5, speed],
            ['panel-light', 'Panel brightness (%)', 20, 150, 5, traces],
        ]) {
            const row = Adw.SpinRow.new_with_range(lo, hi, step);
            row.title = label;
            settings.bind(key, row, 'value', Gio.SettingsBindFlags.DEFAULT);
            dest.add(row);
        }
        const direction = new Adw.ComboRow({title: 'Overlap direction',
            model: Gtk.StringList.new(['Follow the windows', 'From the left', 'From the right', 'From the top', 'From the bottom'])});
        settings.bind('sweep-direction', direction, 'selected', Gio.SettingsBindFlags.DEFAULT);
        traces.add(direction);
        const pointer = new Adw.PreferencesPage({title: 'Pointer Light', icon_name: 'input-mouse-symbolic'});
        switches(group(pointer, 'Pointer Light', 'Lighting follows your existing pointer. Full-screen windows and the lock screen hide the effects.'), [
            ['trail', 'Filament', 'Trace motion with a tapered scarlet reflection'],
            ['drag', 'Pointer drag', 'Hold a mouse button while moving to add a second filament'],
            ['drag-only', 'Only while dragging', 'Hide the filament during free movement'],
            ['clicks', 'Click rings', 'Left iris, right brackets and middle aperture'],
        ]);
        const fine = group(pointer, 'Tuning', 'Distances are in logical pixels. Changes take effect immediately.');
        for (const [key, title, lo, hi, step] of [
            ['intensity', 'Brightness (%)', 0, 150, 5],
            ['trail-length', 'Trail length (px)', 60, 288, 4],
            ['trail-life', 'Trail fade (ms)', 100, 750, 10],
            ['trail-width', 'Filament width (tenths of a pixel)', 10, 60, 1],
            ['click-size', 'Ring size (px)', 14, 65, 1],
            ['click-life', 'Ring fade (ms)', 200, 1300, 10],
        ]) {
            const row = Adw.SpinRow.new_with_range(lo, hi, step);
            row.title = title;
            settings.bind(key, row, 'value', Gio.SettingsBindFlags.DEFAULT);
            fine.add(row);
        }
        const palette = group(pointer, 'Light colors', 'Outer reflections keep the Scarlet Protocol accent.');
        for (const [key, title] of [['trail-color', 'Filament'], ['primary-color', 'Left click'],
            ['secondary-color', 'Right click'], ['middle-color', 'Middle click']]) {
            const row = new Adw.ActionRow({title});
            const rgba = new Gdk.RGBA();
            if (!rgba.parse(settings.get_string(key)))
                rgba.parse(settings.get_default_value(key).deep_unpack());
            const button = new Gtk.ColorDialogButton({dialog: new Gtk.ColorDialog({with_alpha: false}),
                valign: Gtk.Align.CENTER, rgba});
            button.connect('notify::rgba', () => {
                const c = button.rgba;
                const hex = [c.red, c.green, c.blue].map(v => Math.round(v * 255).toString(16).padStart(2, '0'));
                settings.set_string(key, '#' + hex.join(''));
            });
            row.add_suffix(button);
            row.activatable_widget = button;
            palette.add(row);
        }
        window.add(windows);
        window.add(detail);
        window.add(pointer);
    }
}
