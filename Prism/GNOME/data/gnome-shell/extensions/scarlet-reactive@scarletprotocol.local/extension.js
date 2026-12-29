// SPDX-License-Identifier: GPL-2.0-or-later
// The base and reflection are two independent Qt Quick renders of the Plasma
// Satin material. Move only its light, on the existing desktop's background layer.
import Clutter from 'gi://Clutter';
import GLib from 'gi://GLib';
import Gio from 'gi://Gio';
import St from 'gi://St';
import UPower from 'gi://UPowerGlib';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

const schema = 'org.gnome.shell.extensions.scarlet-satin';
const cuts = [[0.415, 3.45, 9], [0.585, 7.7, 11.79]];
const shear = 0.46630766;
const clamp = (x, low, high) => Math.max(low, Math.min(high, x));

export default class Satin extends Extension {
    enable() {
        this._signals = [];
        this._screens = [];
        this._seconds = 0;
        this._prefs = this.getSettings(schema);
        this._desktop = new Gio.Settings({schema_id: 'org.gnome.desktop.background'});
        this._ui = new Gio.Settings({schema_id: 'org.gnome.desktop.interface'});
        this._battery = Main.panel.statusArea.quickSettings?._system?._systemItem?.powerToggle?._proxy;
        const refresh = () => this._build();
        const sync = () => this._sync();
        const watch = (obj, name, cb) => {
            if (obj)
                this._signals.push([obj, obj.connect(name, cb)]);
        };
        try {
            watch(Main.layoutManager, 'monitors-changed', refresh);
            watch(this._prefs, 'changed', refresh);
            watch(this._desktop, 'changed', refresh);
            watch(this._ui, 'changed::color-scheme', refresh);
            watch(this._ui, 'changed::enable-animations', sync);
            watch(Main.sessionMode, 'updated', sync);
            watch(global.display, 'in-fullscreen-changed', sync);
            watch(global.display, 'restacked', sync);
            watch(global.workspace_manager, 'active-workspace-changed', sync);
            watch(Main.overview, 'showing', sync);
            watch(Main.overview, 'hidden', sync);
            watch(this._battery, 'g-properties-changed', sync);
            this._build();
        } catch (e) {
            this.disable();
            throw e;
        }
    }

    _build() {
        this._clear();
        const dark = this._ui.get_string('color-scheme') === 'prefer-dark';
        const uri = this._desktop.get_string(dark ? 'picture-uri-dark' : 'picture-uri');
        if (uri !== Gio.File.new_for_path(GLib.build_filenamev([GLib.get_user_data_dir(), 'backgrounds', 'ScarletProtocol10GNOME', 'Satin.png'])).get_uri() || this._desktop.get_string('picture-options') !== 'zoom')
            return;
        const group = Main.layoutManager._backgroundGroup;
        if (!group)
            return;
        const texture = this.dir.get_child('Reflection.png');
        const glow = this._prefs.get_int('glow') / 100;
        this._rate = [0, 0.5, 1, 1.85][this._prefs.get_int('speed')];
        this._motion = glow > 0 && this._rate > 0 && !this._prefs.get_boolean('reduce-motion');
        this._pause = this._prefs.get_boolean('pause-covered');
        this._save = this._prefs.get_boolean('battery-saver');
        this._clock = this._prefs.get_boolean('clock');
        const dim = this._prefs.get_int('dim') / 100;
        for (const m of Main.layoutManager.monitors) {
            const {x, y, width, height} = m;
            // Mirror GNOME's centered zoom crop exactly, including portrait monitors.
            const scale = Math.max(width / 2560, height / 1600);
            const layer = new Clutter.Actor({
                name: 'scarlet-satin', x, y, width, height,
                reactive: false, clip_to_allocation: true,
            });
            group.add_child(layer);
            const screen = {layer, width, height, scale, index: m.index, lamps: []};
            this._screens.push(screen);
            for (const [origin, offset, period] of cuts) {
                // St changes image size and opacity when the asynchronous
                // decode finishes. Apply opacity and scale to a fixed parent.
                const light = new Clutter.Actor({
                    width: 1664, height: 1320, scale_x: scale, scale_y: scale,
                    reactive: false, opacity: Math.round(255 * Math.min(glow, 1)),
                });
                const ink = St.TextureCache.get_default().load_file_async(
                    texture, 1664, 1320, 1, 1);
                ink.reactive = false;
                ink.set_size(1664, 1320);
                light.add_child(ink);
                layer.add_child(light);
                screen.lamps.push({light, origin, offset, period});
            }
            if (dim > 0) {
                layer.add_child(new St.Widget({width, height, reactive: false,
                    style: 'background-color: rgba(4,5,8,' + dim + ');'}));
            }
            if (this._clock) {
                const px = Math.round(clamp(width * 0.044, 24, 68));
                const datePx = Math.round(clamp(width * 0.010, 10, 15));
                const label = (top, size, weight, color) => {
                    const l = new St.Label({
                        reactive: false, x: Math.round(width * 0.072), y: Math.round(top),
                        style: 'font-family: Lato, sans-serif; font-size: ' + size +
                            'px; font-weight: ' + weight + '; color: ' + color + ';',
                    });
                    layer.add_child(l);
                    return l;
                };
                screen.time = label(height * 0.16, px, 300, '#ff4567');
                screen.date = label(height * 0.16 + px * 1.21, datePx, 400, '#ff7186');
            }
        }
        this._paint();
        this._sync();
    }

    _paint() {
        for (const s of this._screens) {
            if (s.covered)
                continue;
            for (const {light, origin, offset, period} of s.lamps) {
                const p = 0.5 - 0.5 * Math.cos(Math.PI * (this._seconds + offset) / period);
                const dy = 1920 * (0.096 + 0.728 * p - 0.5);
                const dx = (origin - 0.5) * 2560 - shear * dy;
                light.translation_x = s.width / 2 + (dx - 768) * s.scale;
                light.translation_y = s.height / 2 + (dy - 660) * s.scale;
            }
        }
    }

    _sync() {
        if (!this._screens.length)
            return;
        const hidden = !Main.sessionMode.hasWindows || Main.sessionMode.isLocked ||
            Main.sessionMode.isGreeter || Main.overview.visible;
        const ws = global.workspace_manager.get_active_workspace();
        const blocked = new Set();
        if (!hidden && this._pause && ws) {
            for (const w of ws.list_windows()) {
                if (w.showing_on_its_workspace() && (w.is_fullscreen() || w.is_maximized()))
                    blocked.add(w.get_monitor());
            }
        }
        for (const s of this._screens) {
            s.layer.visible = !hidden;
            s.covered = blocked.has(s.index);
        }
        const saving = this._save && this._battery?.State === UPower.DeviceState.DISCHARGING &&
            this._battery.Percentage < 20;
        const animate = !hidden && this._motion && !saving &&
            this._ui.get_boolean('enable-animations') && this._screens.some(s => !s.covered);
        if (animate && !this._tick) {
            let last = GLib.get_monotonic_time();
            this._tick = GLib.timeout_add(GLib.PRIORITY_DEFAULT_IDLE, 33, () => {
                const t = GLib.get_monotonic_time();
                this._seconds += Math.min((t - last) / 1000000, 0.075) * this._rate;
                last = t;
                this._paint();
                return GLib.SOURCE_CONTINUE;
            });
        } else if (!animate) {
            this._cancel('_tick');
        }
        if (hidden)
            this._cancel('_minute');
        else if (this._clock && !this._minute)
            this._stamp();
    }

    _stamp() {
        const now = GLib.DateTime.new_now_local();
        for (const s of this._screens) {
            s.time.text = now.format('%H:%M');
            s.date.text = now.format('%a, %-d %b').toUpperCase();
        }
        this._minute = GLib.timeout_add(GLib.PRIORITY_DEFAULT, 60040 - Date.now() % 60000, () => {
            this._minute = 0;
            this._stamp();
            return GLib.SOURCE_REMOVE;
        });
    }

    _cancel(key) {
        if (this[key])
            GLib.Source.remove(this[key]);
        this[key] = 0;
    }

    _clear() {
        this._cancel('_tick');
        this._cancel('_minute');
        for (const {layer} of this._screens)
            layer.destroy();
        this._screens = [];
    }

    disable() {
        for (const [object, id] of this._signals)
            object.disconnect(id);
        this._signals = [];
        this._clear();
        this._desktop = this._prefs = this._ui = this._battery = null;
    }
}
