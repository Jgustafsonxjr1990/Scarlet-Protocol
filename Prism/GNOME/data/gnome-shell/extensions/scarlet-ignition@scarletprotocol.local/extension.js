// SPDX-License-Identifier: GPL-2.0-or-later
// Scarlet Protocol 10.8. Paint only our own background, underneath the desktop.
import Clutter from 'gi://Clutter';
import Cogl from 'gi://Cogl';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import St from 'gi://St';
import UPower from 'gi://UPowerGlib';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

const now = () => GLib.get_monotonic_time() / 1e6;
const aspect = 1585 / 992;

export default class Ignition extends Extension {
    enable() {
        this.layers = [];
        this.signals = [];
        this.idle = this.tick = this.syncId = 0;
        this.phase = 0;
        this.last = now();
        this.boot = this.last;
        const text = new TextDecoder().decode(
            this.dir.get_child('glass.glsl').load_contents(null)[1]);
        const [declarations, body] = text.split('// fragment\n');
        this.shader = Cogl.Snippet.new(Cogl.SnippetHook.FRAGMENT, declarations, body);
        this.settings = this.getSettings('org.gnome.shell.extensions.scarlet-ignition');
        this.bg = new Gio.Settings({schema_id: 'org.gnome.desktop.background'});
        this.lockBg = new Gio.Settings({schema_id: 'org.gnome.desktop.screensaver'});
        this.ui = new Gio.Settings({schema_id: 'org.gnome.desktop.interface'});
        this.profile = Gio.PowerProfileMonitor.dup_default();
        this.battery = null;
        const watch = (obj, name, fn) => this.signals.push([obj, obj.connect(name, fn)]);
        const rebuild = () => this.refresh();
        const sync = () => this._schedule();
        for (const [obj, name] of [
            [Main.sessionMode, 'updated'], [Main.layoutManager, 'monitors-changed'],
            [this.bg, 'changed'], [this.lockBg, 'changed::picture-uri'],
            [this.ui, 'changed::color-scheme'], [Main.overview, 'showing'],
            [Main.overview, 'hidden'], [global.display, 'in-fullscreen-changed'],
        ])
            watch(obj, name, rebuild);
        for (const [obj, name] of [
            [this.settings, 'changed'], [this.ui, 'changed::enable-animations'],
            [St.Settings.get(), 'notify::reduced-motion'],
            [this.profile, 'notify::power-saver-enabled'],
            [global.display, 'restacked'], [global.window_manager, 'size-changed'],
            [global.workspace_manager, 'active-workspace-changed'],
            [global.window_manager, 'minimize'], [global.window_manager, 'unminimize'],
        ])
            watch(obj, name, sync);
        const request = new Gio.Cancellable();
        this.request = request;
        UPower.Client.new_async(request, (_object, result) => {
            try {
                const client = UPower.Client.new_finish(result);
                if (this.request !== request)
                    return;
                this.battery = client;
                watch(client, 'notify::on-battery', sync);
                sync();
            } catch (error) {
                // Missing UPower is not fatal. GLib's power profile still applies.
                if (!request.is_cancelled())
                    console.debug('Prism battery readings unavailable', error.message);
            }
        });
        this.refresh();
    }

    _selected(uri) {
        // Never cover a personal image merely because its basename is Ignition.png.
        const base = Gio.File.new_for_path(GLib.get_user_data_dir()).get_child('backgrounds');
        return ['ScarletProtocol10GNOME/Ignition.png', 'Scarlet-Ignition.xml', 'Ignition.png']
            .some(name => base.resolve_relative_path(name).get_uri() === uri);
    }

    refresh() {
        this.clear();
        this.idle = GLib.idle_add(GLib.PRIORITY_DEFAULT_IDLE, () => {
            this.idle = 0;
            const lock = Main.sessionMode.currentMode === 'unlock-dialog';
            if (Main.sessionMode.isGreeter)
                return GLib.SOURCE_REMOVE;
            if (lock) {
                if (!this._selected(this.lockBg.get_string('picture-uri')))
                    return GLib.SOURCE_REMOVE;
            } else {
                const key = this.ui.get_string('color-scheme') === 'prefer-dark'
                    ? 'picture-uri-dark' : 'picture-uri';
                if (Main.sessionMode.currentMode !== 'user' || Main.overview.visible ||
                    !this._selected(this.bg.get_string(key)) ||
                    this.bg.get_string('picture-options') !== 'zoom')
                    return GLib.SOURCE_REMOVE;
            }
            const parent = lock ? Main.screenShield?._dialog?._backgroundGroup
                : Main.layoutManager._backgroundGroup;
            if (parent)
                this.paint(parent, lock);
            return GLib.SOURCE_REMOVE;
        });
    }

    paint(parent, lock) {
        const ink = this.dir.get_child('Glass.png').get_uri();
        this.lock = lock;
        for (const m of Main.layoutManager.monitors) {
            if (!lock && global.display.get_monitor_in_fullscreen(m.index))
                continue;
            const layer = new Clutter.Actor({name: 'scarlet-ignition', x: m.x, y: m.y,
                width: m.width, height: m.height, clip_to_allocation: true, reactive: false});
            const width = Math.ceil(Math.max(m.width, m.height * aspect));
            const height = Math.ceil(width / aspect);
            const art = new St.Widget({reactive: false, width, height,
                x: Math.floor((m.width - width) * .87), y: Math.floor((m.height - height) / 2),
                style: 'background-image:url("' + ink + '");background-size:cover;background-color:#101116;'});
            layer.add_child(art);
            if (lock)
                layer.add_child(new St.Widget({width: m.width, height: m.height, reactive: false,
                    style: 'background-color:rgba(6,5,11,0.46);box-shadow:inset 0 0 13px 0 #7d002d;'}));
            parent.add_child(layer);
            const item = {layer, art, index: m.index, effect: null, covered: false};
            layer.connect('destroy', () => {
                item.layer = item.art = item.effect = null;
            });
            this.layers.push(item);
        }
        this._sync();
    }

    _schedule() {
        if (this.syncId || this.idle || !this.layers.length)
            return;
        this.syncId = GLib.idle_add(GLib.PRIORITY_DEFAULT_IDLE, () => {
            this.syncId = 0;
            this._sync();
            return GLib.SOURCE_REMOVE;
        });
    }

    _sync() {
        const economy = this.settings.get_boolean('power-save');
        const motion = this.settings.get_boolean('animated') &&
            this.ui.get_boolean('enable-animations') &&
            St.Settings.get().reduced_motion !== St.ReducedMotion.REDUCE &&
            !(economy && this.profile.power_saver_enabled);
        this.speed = this.settings.get_int('speed') / 100;
        const cap = this.lock || (economy && this.battery?.on_battery) ? 12 : 30;
        const interval = Math.ceil(1000 / Math.min(cap, this.settings.get_int('fps')));
        const gain = this.settings.get_int('brightness') / 100;
        const rain = this.settings.get_boolean('rain') ? 1 : 0;
        // No frame polling while maximized. Resume on a WM signal.
        const covered = new Set();
        if (!this.lock) {
            for (const a of global.get_window_actors()) {
                const w = a.meta_window;
                if (w && a.visible && !w.minimized && w.showing_on_its_workspace() &&
                    (w.is_maximized() || w.is_fullscreen()))
                    covered.add(w.get_monitor());
            }
        }
        for (const item of this.layers) {
            if (!item.layer)
                continue;
            item.covered = covered.has(item.index);
            if (!motion) {
                if (item.effect)
                    item.art.remove_effect(item.effect);
                item.effect = null;
                continue;
            }
            if (!item.effect) {
                const fx = Clutter.ShaderEffect.new_with_snippet(this.shader);
                fx.set_uniform_float('seconds', 1, [this.phase]);
                fx.set_uniform_float('startup', 1, [Math.min(1, (now() - this.boot) / 1.35)]);
                item.art.add_effect_with_name('scarlet-lens', fx);
                item.effect = fx;
            }
            item.effect.set_uniform_float('power', 1, [gain]);
            item.effect.set_uniform_float('rain', 1, [rain]);
        }
        const running = this.layers.some(o => o.effect && !o.covered);
        if (this.tick && (this.interval !== interval || !running)) {
            GLib.Source.remove(this.tick);
            this.tick = 0;
        }
        if (!running || this.tick)
            return;
        this.last = now();
        this.interval = interval;
        this.tick = GLib.timeout_add(GLib.PRIORITY_DEFAULT_IDLE, interval, () => {
            if (!this.layers.some(o => o.effect && !o.covered)) {
                this.tick = 0;
                return GLib.SOURCE_REMOVE;
            }
            const t = now();
            this.phase = (this.phase + Math.min(.25, t - this.last) * this.speed) % 24;
            this.last = t;
            for (const {layer, effect, covered: occluded} of this.layers) {
                if (!layer?.mapped || !effect || occluded)
                    continue;
                effect.set_uniform_float('startup', 1, [Math.min(1, (t - this.boot) / 1.35)]);
                effect.set_uniform_float('seconds', 1, [this.phase]);
                effect.queue_repaint();
            }
            return GLib.SOURCE_CONTINUE;
        });
    }

    clear() {
        for (const id of [this.idle, this.tick, this.syncId]) {
            if (id)
                GLib.Source.remove(id);
        }
        this.idle = this.tick = this.syncId = 0;
        for (const item of this.layers)
            item.layer?.destroy();
        this.layers = [];
    }

    disable() {
        this.request?.cancel();
        this.request = null;
        for (const [obj, id] of this.signals)
            obj.disconnect(id);
        this.signals = [];
        this.clear();
        this.settings = this.bg = this.lockBg = this.ui = null;
        this.shader = this.profile = this.battery = null;
    }
}
