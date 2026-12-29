// SPDX-License-Identifier: GPL-2.0-or-later
import Adw from 'gi://Adw';
import Gio from 'gi://Gio';
import Gtk from 'gi://Gtk';
import {ExtensionPreferences} from 'resource:///org/gnome/Shell/Extensions/js/extensions/prefs.js';

export default class SatinPreferences extends ExtensionPreferences {
    fillPreferencesWindow(window) {
        const prefs = this.getSettings('org.gnome.shell.extensions.scarlet-satin');
        const page = new Adw.PreferencesPage({title: 'Satin', icon_name: 'preferences-desktop-wallpaper-symbolic'});
        const material = new Adw.PreferencesGroup({
            title: 'Black satin',
            description: 'Choose Satin.png with Zoom framing in GNOME. The original Plasma setting is Fast with a 30% glow.',
        });
        const power = new Adw.PreferencesGroup({title: 'Motion and power'});
        const toggle = (group, key, title, subtitle) => {
            const row = new Adw.SwitchRow({title, subtitle});
            prefs.bind(key, row, 'active', Gio.SettingsBindFlags.DEFAULT);
            group.add(row);
        };
        const intensity = (key, title, upper) => {
            const row = new Adw.SpinRow({
                title, digits: 0,
                adjustment: new Gtk.Adjustment({lower: 0, upper, step_increment: 1, page_increment: 5}),
            });
            prefs.bind(key, row, 'value', Gio.SettingsBindFlags.DEFAULT);
            material.add(row);
        };
        const speed = new Adw.ComboRow({
            title: 'Light speed',
            model: Gtk.StringList.new(['Still', 'Slow', 'Normal', 'Fast']),
        });
        prefs.bind('speed', speed, 'selected', Gio.SettingsBindFlags.DEFAULT);
        material.add(speed);
        intensity('glow', 'Reflection intensity (%)', 100);
        intensity('dim', 'Surface dimming (%)', 75);
        toggle(material, 'clock', 'Desktop clock', 'Local time in 24-hour format with the abbreviated date');
        toggle(power, 'reduce-motion', 'Still reflections', 'GNOME’s reduced motion preference also takes priority.');
        toggle(power, 'pause-covered', 'Pause under maximized windows', 'Keep the other displays moving.');
        toggle(power, 'battery-saver', 'Battery saver', 'Pause reflections while unplugged below 20%.');
        page.add(material);
        page.add(power);
        window.add(page);
    }
}
