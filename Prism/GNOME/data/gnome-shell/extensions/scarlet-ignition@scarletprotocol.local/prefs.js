// SPDX-License-Identifier: GPL-2.0-or-later
import Adw from 'gi://Adw';
import Gio from 'gi://Gio';
import Gtk from 'gi://Gtk';

import {ExtensionPreferences} from 'resource:///org/gnome/Shell/Extensions/js/extensions/prefs.js';

const SCHEMA = 'org.gnome.shell.extensions.scarlet-ignition';
const KEYS = ['animated', 'speed', 'brightness', 'rain', 'power-save', 'fps'];

export default class PrismPreferences extends ExtensionPreferences {
    fillPreferencesWindow(window) {
        const settings = this.getSettings(SCHEMA);
        const flags = Gio.SettingsBindFlags.DEFAULT;

        const addSwitch = (group, key, title, subtitle) => {
            const row = new Adw.SwitchRow({title, subtitle});
            settings.bind(key, row, 'active', flags);
            group.add(row);
            return row;
        };

        const addSpin = (group, key, title, subtitle, [min, max, step]) => {
            const row = Adw.SpinRow.new_with_range(min, max, step);
            row.title = title; row.subtitle = subtitle;
            settings.bind(key, row, 'value', flags);
            group.add(row);
            return row;
        };

        const page = new Adw.PreferencesPage({
            title: 'Prism',
            icon_name: 'preferences-desktop-appearance-symbolic',
        });

        const lighting = new Adw.PreferencesGroup({
            title: 'Dynamic Lighting',
            description: 'Light drifts through three glass lamp banks. Changes are applied automatically.',
        });
        addSwitch(lighting, 'animated', 'Animate Lighting',
            'Move light gently across the lamp banks. The system reduced motion setting always overrides this.');
        const speed = addSpin(lighting, 'speed', 'Speed',
            'Pace of the moving light, as a percentage of normal', [40, 160, 5]);
        addSpin(lighting, 'brightness', 'Brightness',
            'Intensity of the glow behind the glass, as a percentage of normal', [30, 140, 5]);
        page.add(lighting);

        const glass = new Adw.PreferencesGroup({title: 'Glass'});
        addSwitch(glass, 'rain', 'Droplets',
            'Animate drops sliding down the glass');
        page.add(glass);

        const performance = new Adw.PreferencesGroup({
            title: 'Performance',
            description: 'Balance smooth movement with energy use.',
        });
        addSwitch(performance, 'power-save', 'Save Power on Battery',
            'Limit the effect to 12 fps on battery and pause it in Power Saver');
        const fps = addSpin(performance, 'fps', 'Frame Rate',
            'Maximum frames per second. Lower values use less power', [10, 30, 1]);
        page.add(performance);

        for (const row of [speed, fps])
            settings.bind('animated', row, 'sensitive', Gio.SettingsBindFlags.GET);

        const resetGroup = new Adw.PreferencesGroup();
        const resetRow = new Adw.ActionRow({
            title: 'Reset to Defaults',
            subtitle: 'Restore every Prism setting to its original value',
        });
        const resetButton = new Gtk.Button({
            label: 'Reset',
            valign: Gtk.Align.CENTER,
            tooltip_text: 'Reset all Prism settings',
            css_classes: ['destructive-action'],
        });
        resetButton.connect('clicked', () => {
            KEYS.forEach(key => settings.reset(key));
            window.add_toast(new Adw.Toast({title: 'Defaults restored'}));
        });
        resetRow.add_suffix(resetButton);
        resetRow.set_activatable_widget(resetButton);
        resetGroup.add(resetRow);
        page.add(resetGroup);

        window.set_title('Prism');
        window.add(page);
    }
}
