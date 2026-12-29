// SPDX-License-Identifier: GPL-3.0-or-later
// Scarlet Protocol 10.8 • Prism for GNOME 51. Mutter owns all window geometry, stacking and
// completion callbacks. Only our paint effects and non-reactive panes are removed.
import Clutter from 'gi://Clutter';
import Cogl from 'gi://Cogl';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import Meta from 'gi://Meta';
import St from 'gi://St';

import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import {PointerLight} from './pointer.js';
import {PrismSliders} from './sliders.js';

const TYPES = [Meta.WindowType.NORMAL, Meta.WindowType.DIALOG, Meta.WindowType.MODAL_DIALOG];
const SHADERS = ['aperture', 'ignition', 'recall', 'overdrive', 'contour', 'reveal',
    'edge', 'transit', 'inertia', 'blackout', 'crossing', 'veil', 'panel'];
const clock = () => GLib.get_monotonic_time() / 1000;
// Cap a presentation at one 4K client plus decorations. Account for HiDPI in
// device pixels. Oversize / offstage windows retain the stock animation.
const MAX_PIXELS = 9 * 1024 * 1024;
function fits(actor, width = actor.width, height = actor.height) {
    const scale = Math.max(1, actor.get_resource_scale());
    return width > 0 && height > 0 && Math.max(width, height)*scale <= 8192 &&
        width * height * scale * scale <= MAX_PIXELS;
}

function intersect(a, b) {
    const x = Math.max(a.x, b.x), y = Math.max(a.y, b.y);
    const width = Math.min(a.x+a.width, b.x+b.width)-x;
    const height = Math.min(a.y+a.height, b.y+b.height)-y;
    return width > 0 && height > 0 ? {x, y, width, height} : null;
}

const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
function smooth(a, b, x) {
    const u = clamp((x-a)/(b-a), 0, 1);
    return u*u*(3-2*u);
}

function uniforms(effect, values) {
    for (const [name, value] of Object.entries(values)) {
        const data = Array.isArray(value) ? value : [value];
        effect.set_uniform_float(name, data.length, data);
    }
}

function geometry(actor) {
    const w = Math.max(1, actor.width);
    const h = Math.max(1, actor.height);
    const rect = actor.meta_window?.get_frame_rect();
    const frame = rect ? [rect.x - actor.x, rect.y - actor.y, rect.width, rect.height] : [0, 0, w, h];
    return {size: [w, h], frame};
}

function visible(win) {
    return win && TYPES.includes(win.get_window_type()) && !win.minimized &&
        !win.is_fullscreen() && win.showing_on_its_workspace() &&
        win.located_on_workspace(global.workspace_manager.get_active_workspace()) &&
        win.get_compositor_private()?.mapped;
}

function nativeTransition(actor) {
    return actor.get_transition('opacity') ?? actor.get_transition('scale-x') ??
        actor.get_transition('scale-y');
}

export default class ScarletMotion extends Extension {
    enable() {
        this._connections = [];
        this._effects = new Map();
        this._pending = new Map();
        this._sizes = new WeakMap();
        this._focus = global.display.focus_window;
        this._lastSound = this._lastSwitch = -Infinity;
        this._snippets = new Map();
        this._grab = null;
        this._animations = St.Settings.get();
        this._settings = this.getSettings('org.gnome.shell.extensions.scarlet-motion51');
        this._sounds = new Gio.Settings({schema_id: 'org.gnome.desktop.sound'});
        for (const name of SHADERS) {
            const file = this.dir.get_child('shaders').get_child(name + '.glsl');
            const source = new TextDecoder().decode(file.load_contents(null)[1]);
            const [declarations, code] = source.split('// fragment\n');
            if (!code)
                throw new Error('Missing Scarlet fragment ' + name);
            // Cache the snippet once. Uniforms live on each short-lived effect.
            this._snippets.set(name, Cogl.Snippet.new(Cogl.SnippetHook.FRAGMENT, declarations, code));
        }

        this._pointer = new PointerLight(this._settings, () => this._active() &&
            !global.display.focus_window?.is_fullscreen(), () => this._motion());
        this._watch(global.stage, 'captured-event', (_stage, event) => {
            // Read coordinates only for motion and the three pointer buttons.
            this._pointer.event(event);
            // A new press takes precedence over old presentation layers.
            if (event.type() === Clutter.EventType.BUTTON_PRESS ||
                event.type() === Clutter.EventType.TOUCH_BEGIN) {
                for (const owner of this._shots.keys())
                    this._dismiss(owner);
            }
            if (event.type() === Clutter.EventType.MOTION || event.type() === Clutter.EventType.BUTTON_PRESS)
                this._rail(event);
            return Clutter.EVENT_PROPAGATE;
        });
        this._sliders = new PrismSliders();
        this._watch(this._settings, 'changed', (_, key) => {
            if (key === 'prism-sliders') {
                this._syncSliders();
                return;
            }
            this._clear();
            this._pointer.reload();
        });
        this._watch(this._animations, 'notify::high-contrast', () => this._syncSliders());
        this._watch(Main.sessionMode, 'updated', () => this._syncSliders());
        for (const [target, signal] of [
            [Main.sessionMode, 'updated'], [Main.overview, 'showing'],
            [Main.layoutManager, 'monitors-changed'],
            [this._animations, 'notify::enable-animations'],
            [this._animations, 'notify::reduced-motion'],
        ])
            this._watch(target, signal, () => this._clear());

        // Mutter can emit in-fullscreen-changed on the first ordinary map.
        // Clearing unconditionally would cancel that window's opening pass.
        this._watch(global.display, 'in-fullscreen-changed', () => {
            if (Main.layoutManager.monitors.some(mon => global.display.get_monitor_in_fullscreen(mon.index)))
                this._clear();
        });
        const wm = global.window_manager;
        this._shots = new Map();
        this._stack = this._order();
        this._rise = null;
        this._warnings = new Set();
        this._watch(wm, 'map', (_, actor) => {
            this._forget(actor);
            if (TYPES.includes(actor.meta_window?.get_window_type())) {
                for (const owner of this._shots.keys())
                    this._dismiss(owner);
            }
            // Start on the next allocation, even when no native transition is attached.
            this._later(actor, () => {
                if (actor.visible)
                    this._surface(actor, 'ignition', false);
            });
        }, true);
        for (const [signal, name, reverse] of [
            ['destroy', 'blackout', false], ['minimize', 'recall', false],
            ['unminimize', 'recall', true],
        ]) {
            this._watch(wm, signal, (_, actor) => {
                this._forget(actor);
                this._departure(actor, name, reverse);
            }, true);
        }
        this._watch(wm, 'size-change', (_, actor, change) => {
            this._forget(actor);
            if (change === Meta.SizeChange.MAXIMIZE || change === Meta.SizeChange.UNMAXIMIZE)
                this._sizes.set(actor, change);
        }, true);
        this._watch(wm, 'size-changed', (_, actor) => {
            const change = this._sizes.get(actor);
            this._sizes.delete(actor);
            const clone = actor.__animationInfo?.clone;
            // Tiling Assistant may call Shell's resize setup directly.
            if (change === undefined && (!clone || this._effects.get(actor)?.name === 'overdrive'))
                return;
            if (this._grab?.win === actor.meta_window)
                this._endDrag();
            const reverse = change === Meta.SizeChange.UNMAXIMIZE ||
                (change === undefined && !actor.meta_window?.is_maximized());
            this._surface(actor, 'overdrive', reverse, clone);
        }, true);
        this._watch(wm, 'kill-window-effects', (_, actor) => this._forget(actor), true);
        this._watch(global.display, 'notify::focus-window', () => this._focusChanged());
        this._watch(global.display, 'restacked', () => this._restacked());
        this._watch(global.display, 'grab-op-begin', (_, win, op) => this._beginDrag(win, op));
        this._watch(global.display, 'grab-op-end', (_, win) => {
            if (this._grab?.win === win)
                this._endDrag();
        });
        this._workspace = global.workspace_manager.get_active_workspace_index();
        this._watch(global.workspace_manager, 'active-workspace-changed', () => this._transit());

        const menus = new Set();
        for (const button of Object.values(Main.panel.statusArea)) {
            const menu = button?.menu;
            if (!menu?.actor || !menu.connect || menus.has(menu))
                continue;
            menus.add(menu);
            this._watch(menu, 'open-state-changed', (_menu, open) => {
                if (open && menu === Main.panel.statusArea.quickSettings?.menu)
                    this._syncSliders();
                this._menu(menu.actor, open);
            });
        }
        this._syncSliders();
    }

    _syncSliders() {
        const enabled = this._active() && !this._animations.high_contrast &&
            this._settings.get_boolean('prism-sliders');
        this._sliders.sync(enabled ? Main.panel.statusArea.quickSettings?.menu : null);
    }

    _watch(object, name, callback, after = false) {
        const id = after ? object.connect_after(name, callback) : object.connect(name, callback);
        this._connections.push([object, id]);
    }

    _active() {
        return Main.sessionMode.currentMode === 'user' && !Main.sessionMode.isLocked &&
            !Main.sessionMode.isGreeter;
    }

    _motion() {
        return this._animations.enable_animations &&
            this._animations.reduced_motion !== St.ReducedMotion.REDUCE;
    }

    _can(key) {
        return this._active() && this._motion() && !Main.overview.visible &&
            this._settings.get_boolean(key);
    }

    _later(actor, callback) {
        this._cancel(actor);
        const id = GLib.idle_add(GLib.PRIORITY_DEFAULT_IDLE, () => {
            const queued = this._pending.get(actor);
            this._pending.delete(actor);
            actor.disconnect(queued.destroy);
            callback();
            return GLib.SOURCE_REMOVE;
        });
        const destroy = actor.connect('destroy', () => this._cancel(actor, true));
        this._pending.set(actor, {id, destroy});
    }

    _cancel(actor, dying = false) {
        const q = this._pending.get(actor);
        if (!q)
            return;
        this._pending.delete(actor);
        GLib.Source.remove(q.id);
        if (!dying)
            actor.disconnect(q.destroy);
    }

    _play(actor, name, duration, initial, update, native = null, finish = null) {
        this._stop(actor);
        const effect = Clutter.ShaderEffect.new_with_snippet(this._snippets.get(name));
        const timeline = native ?? new Clutter.Timeline({actor, duration});
        const state = {effect, timeline, native, finish, name};
        uniforms(effect, initial);
        update(effect, 0);
        actor.add_effect_with_name('scarlet-' + name, effect);
        this._effects.set(actor, state);
        state.frame = timeline.connect('new-frame', () => {
            const t = timeline.get_elapsed_time() / Math.max(1, timeline.get_duration());
            update(effect, Math.min(1, Math.max(0, t)));
            if (this._effects.get(actor) === state)
                effect.queue_repaint();
        });
        state.stopped = timeline.connect('stopped', () => this._stop(actor));
        state.destroy = actor.connect('destroy', () => this._stop(actor, true));
        if (!native)
            timeline.start();
        return state;
    }

    _stop(actor, dying = false) {
        const s = this._effects.get(actor);
        if (!s)
            return;
        this._effects.delete(actor);
        s.timeline.disconnect(s.frame);
        s.timeline.disconnect(s.stopped);
        if (!s.native)
            s.timeline.stop();
        if (!dying) {
            actor.disconnect(s.destroy);
            actor.remove_effect(s.effect);
        }
        s.finish?.(dying);
    }

    _forget(actor) {
        this._dismiss(actor);
        this._cancel(actor);
        this._stop(actor);
        this._sizes.delete(actor);
    }

    _gain() {
        return this._settings.get_int('window-light') / 100;
    }

    _duration(ms, group = null) {
        const ratio = group ? this._settings.get_int(group + '-time') / 100 : 1;
        // Keep the optical pass bounded even if both time controls are at their limits.
        return Math.round(ms * clamp(ratio * this._settings.get_int('timing') / 100, .65, 1.75));
    }

    _panelGain() {
        return Math.min(1.6, this._gain() * this._settings.get_int('panel-light') / 100);
    }

    _surface(actor, name, reverse, clone = null) {
        const win = actor.meta_window;
        if (!this._can(name) || !win || !TYPES.includes(win.get_window_type()) || win.is_fullscreen())
            return;
        const apply = (a, duration) => {
            if (!fits(a))
                return;
            const {size, frame} = geometry(a);
            const [w, h] = size;
            const init = {uSize: size, uLight: this._gain(), uLeft: frame[0] / w,
                uTop: frame[1] / h, uWidth: frame[2] / w, uHeight: frame[3] / h};
            const key = name === 'ignition' ? 'uReveal' : 'uTravel';
            this._play(a, name, duration, init, (effect, t) =>
                uniforms(effect, {[key]: reverse ? 1 - t : t}));
        };
        // WindowManager's clone obscures the original for the first 250 ms.
        // Light both sides of the handoff on our own timeline.
        const ms = this._duration(name === 'ignition' ? 325 : 515, name === 'ignition' ? 'launch' : 'size');
        apply(actor, ms);
        if (clone?.get_parent())
            apply(clone, ms);
    }

    _snapshot(actor, frame) {
        try {
            const content = actor.paint_to_content(frame);
            if (content)
                return new St.Widget({content, reactive: false, can_focus: false,
                    x: frame.x, y: frame.y, width: frame.width, height: frame.height});
        } catch (e) {
            if (!this._warnings.has('capture')) {
                console.warn('Scarlet Prism: window capture unavailable, using native rendering', e);
                this._warnings.add('capture');
            }
        }
        return null;
    }

    _dismiss(owner, dying = false) {
        const shot = this._shots.get(owner);
        if (!shot)
            return;
        this._shots.delete(owner);
        if (shot.expiry)
            GLib.Source.remove(shot.expiry);
        if (shot.veil) {
            owner.disconnect(shot.death);
            owner.remove_effect(shot.veil);
            shot.veil = null;
        }
        this._stop(shot.widget);
        if (!dying)
            shot.widget.destroy();
    }

    _present(owner, widget, name, ms, init, update) {
        widget.name = 'scarlet-' + name;
        const group = global.window_group;
        group.get_parent().insert_child_above(widget, group);
        const state = {name, widget, veil: null, expiry: 0};
        this._shots.set(owner, state);
        try {
            // Only the owned texture receives geometry changes. The real window
            // continues its native animation and sends its own completion.
            this._play(widget, name, ms, init, update, null, dying => this._dismiss(owner, dying));
            const veil = Clutter.ShaderEffect.new_with_snippet(this._snippets.get('veil'));
            uniforms(veil, {uOpacity: 0});
            owner.add_effect_with_name('scarlet-veil', veil);
            state.veil = veil;
            state.death = owner.connect('destroy', () => {
                state.veil = null;
                // Power-down can finish after the client surface is gone.
                if (name !== 'blackout')
                    this._dismiss(owner);
            });
            // A stopped frame clock must never leave the real actor masked.
            state.expiry = GLib.timeout_add(GLib.PRIORITY_DEFAULT, ms + 250, () => {
                state.expiry = 0;
                this._dismiss(owner);
                return GLib.SOURCE_REMOVE;
            });
        } catch (e) {
            this._dismiss(owner);
            throw e;
        }
    }

    _restoring(actor, frame) {
        // At the start of unminimize GNOME has already moved and scaled the
        // actor, sometimes to 0 × 0. Its outer paint would be blank. Use the
        // live buffer without its transform, clipped to client frame bounds.
        const texture = actor.get_texture();
        if (!texture || frame.width < 8 || frame.height < 8)
            return null;
        const b = actor.meta_window.get_buffer_rect();
        const pane = new St.Widget({x: frame.x, y: frame.y, width: frame.width,
            height: frame.height, reactive: false, can_focus: false, clip_to_allocation: true});
        pane.add_child(new Clutter.Actor({content: texture, x: b.x-frame.x, y: b.y-frame.y,
            width: b.width, height: b.height, reactive: false}));
        return pane;
    }

    _departure(actor, name, reverse) {
        const win = actor.meta_window;
        // Never make an independent copy of a dialog, a background client,
        // an off-workspace window or a surface that is partly covered.
        if (!this._can(name) || win?.get_window_type() !== Meta.WindowType.NORMAL ||
            win.is_fullscreen() || !actor.get_parent() || !actor.mapped || !fits(actor) ||
            (!reverse && win !== global.display.focus_window) ||
            !win.located_on_workspace(global.workspace_manager.get_active_workspace()))
            return;
        const frame = win.get_frame_rect();
        const monitor = Main.layoutManager.monitors[win.get_monitor()];
        if (!monitor || frame.width < 8 || frame.height < 8 ||
            !fits(actor, frame.width, frame.height) ||
            frame.x < monitor.x || frame.y < monitor.y ||
            frame.x+frame.width > monitor.x+monitor.width ||
            frame.y+frame.height > monitor.y+monitor.height)
            return;
        const stack = global.get_window_actors();
        const index = stack.indexOf(actor);
        if (index < 0 || stack.slice(index + 1).some(a => {
            const other = a.meta_window;
            return a.mapped && other && !other.minimized &&
                (!reverse || other.is_above() || other.get_window_type() !== Meta.WindowType.NORMAL) &&
                intersect(frame, other.get_frame_rect());
        }))
            return;
        for (const owner of this._shots.keys())
            this._dismiss(owner);
        const pane = reverse ? this._restoring(actor, frame) : this._snapshot(actor, frame);
        if (!pane)
            return;
        const {width: w, height: h} = frame;
        const initial = {uSize: [w, h], uLight: this._gain()};
        if (name === 'blackout') {
            this._present(actor, pane, name, this._duration(400, 'close'), initial,
                (fx, t) => uniforms(fx, {uPhase: t}));
            return;
        }
        const [ok, icon] = win.get_icon_geometry();
        const centerX = frame.x + w / 2;
        const centerY = frame.y + h / 2;
        // Geometry may lie just outside a monitor when the dock is hidden.
        const dx = clamp(ok ? icon.x + icon.width/2 : monitor.x + 26,
            monitor.x + 12, monitor.x + monitor.width - 12) - centerX;
        const dy = clamp(ok ? icon.y + icon.height/2 : monitor.y + monitor.height/2,
            monitor.y + 12, monitor.y + monitor.height - 12) - centerY;
        const length = Math.max(1, Math.hypot(dx, dy));
        Object.assign(initial, {uAxisX: dx/length, uAxisY: dy/length,
            uLeft: 0, uTop: 0, uWidth: 1, uHeight: 1});
        pane.set_pivot_point(.5, .5);
        const endScale = clamp((ok ? Math.max(icon.width, icon.height) : 44) /
            Math.max(w, h), .045, .26);
        const duration = nativeTransition(actor)?.get_duration() ?? 0;
        const travel = this._duration(470, reverse ? 'restore' : 'dock');
        const ms = Math.max(travel, duration);
        this._present(actor, pane, name, ms, initial, (fx, elapsed) => {
            // Unminimize can precede activation. The first pose is completely
            // transparent. Never reveal a live buffer restored behind a peer.
            if (reverse && elapsed > 0 && global.display.focus_window !== win) {
                this._dismiss(actor);
                return;
            }
            const p = Math.min(1, elapsed * ms/travel);
            const t = reverse ? 1-p : p;
            const route = smooth(.27, 1, t);
            const scale = 1 - (1-endScale) * smooth(.16, 1, t);
            pane.set_scale(scale, scale);
            pane.set_position(frame.x + dx*route, frame.y + dy*route);
            uniforms(fx, {uFold: t});
        });
    }

    _rail(event) {
        // Do no hit-testing of other applications. Treat the native panel
        // allocation as the only input for a short optical response.
        const panel = Main.panel;
        if (!panel.mapped || !this._settings.get_boolean('panel-rails'))
            return;
        const [x, y] = event.get_coords();
        const [left, top] = panel.get_transformed_position();
        if (y < top || y >= top+panel.height || x < left || x >= left+panel.width) {
            this._railX = null;
            return;
        }
        const now = clock();
        if (event.type() !== Clutter.EventType.BUTTON_PRESS && this._railX != null &&
            (Math.abs(this._railX-x) < 108 || now-this._railTime < 380))
            return;
        if (!this._can('panel-rails') || global.display.focus_window?.is_fullscreen())
            return;
        this._railTime = now;
        this._railX = x;
        this._play(panel, 'panel', this._duration(570, 'panel'),
            {uSize: [panel.width, panel.height], uOrigin: x-left, uLight: this._panelGain()},
            (effect, t) => uniforms(effect, {uPhase: t}));
    }

    _menu(actor, open) {
        if (!actor)
            return;
        this._forget(actor);
        if (!open || !this._active())
            return;
        if (this._settings.get_boolean('panel-sound') && this._sounds.get_boolean('event-sounds') &&
            clock() - this._lastSound > 300) {
            this._lastSound = clock();
            global.display.get_sound_player().play_from_theme('menu-popup', 'Panel menu', null);
        }
        if (this._can('aperture')) {
            this._later(actor, () => {
                if (actor.visible && this._can('aperture'))
                    this._play(actor, 'aperture', this._duration(340, 'panel'), {uSize: geometry(actor).size, uLight: this._panelGain()},
                        (effect, t) => uniforms(effect, {uPhase: t}));
            });
        }
    }

    _order() {
        return global.get_window_actors().map(a => a.meta_window)
            .filter(w => w && w.get_window_type() === Meta.WindowType.NORMAL)
            .map(w => w.get_stable_sequence());
    }

    _restacked() {
        const before = this._stack;
        this._stack = this._order();
        this._rise = {before, time: clock()};
        this._raise(global.display.focus_window, before);
    }

    _raise(win, before) {
        if (!visible(win) || !this._can('slipstream') || this._grab ||
            clock() - this._lastSwitch < 340 || win.is_above())
            return;
        // Focus often changes before the stack. Only an observed rise across
        // another live window can start a reveal. This also handles a click
        // on an already focused, partially covered window.
        const id = win.get_stable_sequence();
        const was = before.indexOf(id), now = this._stack.indexOf(id);
        if (was < 0 || now < 1)
            return;
        const below = new Set(this._stack.slice(0, now));
        const crossed = before.slice(was+1).filter(seq => below.has(seq));
        if (crossed.length)
            this._cross(win, crossed.reverse());
    }

    _focusChanged() {
        const win = global.display.focus_window;
        const old = this._focus;
        // Mutter can briefly report no focus in the middle of the raise.
        if (!win || win === old)
            return;
        this._focus = win;
        if (win.is_fullscreen())
            this._pointer.clear();
        const actor = win.get_compositor_private();
        for (const [a, state] of this._effects) {
            if (a !== actor && (state.name === 'crossing' || state.name === 'contour'))
                this._stop(a);
        }
        if (this._grab || !visible(win) || !visible(old) || clock() - this._lastSwitch < 340)
            return;
        // Some clients focus after they restack. Use the same observed delta
        // for that order within a short window, never a focus-only guess.
        if (this._rise && clock() - this._rise.time < 80)
            this._raise(win, this._rise.before);
        this._contour(win, old);
    }

    _contour(win, old) {
        const actor = win.get_compositor_private();
        if (!this._can('contour') || !actor || !fits(actor) || this._effects.has(actor) ||
            this._shots.has(actor) || nativeTransition(actor))
            return;
        const {size, frame} = geometry(actor);
        const reverse = win.get_frame_rect().x < old.get_frame_rect().x;
        this._play(actor, 'contour', this._duration(465, 'sweep'), {uSize: size, uFrame: frame,
            uPower: this._gain(), uWidth: 27, uReverse: reverse ? 1 : 0},
        (effect, t) => uniforms(effect, {uTime: t}));
    }

    _cross(win, crossed) {
        const actor = win.get_compositor_private();
        const running = this._effects.get(actor)?.name;
        if (!fits(actor) || this._pending.has(actor) || this._shots.has(actor) ||
            nativeTransition(actor) || (running && running !== 'contour'))
            return;
        const order = new Map(global.get_window_actors().map(a => a.meta_window)
            .filter(w => w).map(w => [w.get_stable_sequence(), w]));
        const rect = win.get_frame_rect();
        const covers = [];
        let left = Infinity, top = Infinity, right = -Infinity, bottom = -Infinity;
        for (const seq of crossed) {
            const other = order.get(seq);
            if (!visible(other) || other.is_above() || other.get_monitor() !== win.get_monitor())
                continue;
            const cover = other.get_compositor_private();
            if (this._shots.has(cover) || nativeTransition(cover))
                continue;
            const b = other.get_frame_rect();
            const area = intersect(rect, b);
            if (!area || area.width < 6 || area.height < 6 || area.width*area.height < 480)
                continue;
            left = Math.min(left, area.x);
            top = Math.min(top, area.y);
            right = Math.max(right, area.x+area.width);
            bottom = Math.max(bottom, area.y+area.height);
            covers.push([b.x-actor.x, b.y-actor.y, b.width, b.height]);
            if (covers.length === 4)
                break;
        }
        if (!covers.length)
            return;
        // Uncover the live stack through the real incoming window. No old
        // content is copied or raised above another client. One paint pass
        // handles up to four distinct overlaps without filling gaps.
        const w = right-left, h = bottom-top;
        const [mx, my] = global.get_pointer();
        const dx = (left+w/2 - mx)/w, dy = (top+h/2 - my)/h;
        const auto = Math.abs(dx) >= Math.abs(dy) ? [Math.sign(dx) || 1, 0] : [0, Math.sign(dy) || 1];
        const direction = [auto, [1, 0], [-1, 0], [0, 1], [0, -1]][this._settings.get_int('sweep-direction')];
        const {size, frame} = geometry(actor);
        const empty = [0, 0, 0, 0];
        this._play(actor, 'crossing', this._duration(410, 'sweep'), {
            uSize: size, uFrame: frame, uLight: this._gain(), uDirection: direction,
            uOverlap: [left-actor.x, top-actor.y, w, h], uContour: this._can('contour') ? 1 : 0,
            uCover0: covers[0], uCover1: covers[1] ?? empty,
            uCover2: covers[2] ?? empty, uCover3: covers[3] ?? empty,
        }, (effect, t) => uniforms(effect, {uPhase: t}));
    }

    _beginDrag(win, op) {
        this._endDrag();
        if (!visible(win) || !this._can('inertia') || !fits(win.get_compositor_private()))
            return;
        const actor = win.get_compositor_private();
        this._forget(actor);
        for (const owner of this._shots.keys())
            this._dismiss(owner);
        const begin = win.get_frame_rect();
        const unconstrained = Meta.GrabOp.MOVING_UNCONSTRAINED ^ Meta.GrabOp.WINDOW_BASE;
        const moving = [Meta.GrabOp.WINDOW_BASE, Meta.GrabOp.KEYBOARD_MOVING].includes(op & ~unconstrained);
        const run = {win, actor, last: begin, velocity: [0, 0], edges: [0, 0, 0, 0],
            time: clock(), cards: []};
        this._grab = run;
        const update = () => {
            if (!this._can('inertia') || !visible(win) || !fits(actor)) {
                this._endDrag();
                this._stop(actor);
                return;
            }
            const rect = win.get_frame_rect();
            const {last} = run;
            const now = clock(), dt = clamp(now-run.time, 5, 68);
            let dx = rect.x - last.x + (rect.width - last.width) / 2;
            let dy = rect.y - last.y + (rect.height - last.height) / 2;
            if (!dx && !dy && rect.width === last.width && rect.height === last.height)
                return;
            run.time = now;
            run.last = rect;
            const speed = Math.hypot(dx,dy)/dt;
            dx /= Math.max(dt*.56,Math.abs(dx));
            dy /= Math.max(dt*.56,Math.abs(dy));
            const mix = 1 - Math.exp(-dt/26);
            const motion = [dx,dy].map((v,i) => run.velocity[i]*(1-mix)+v*mix);
            run.velocity = motion;
            // Follow each edge independently. A resize leaves the stationary
            // side anchored, including when resizing from the top or left.
            const left = rect.x - last.x, top = rect.y - last.y;
            const edges = [left, top, left + rect.width - last.width, top + rect.height - last.height];
            run.edges = edges.map((v, i) => run.edges[i]*(1-mix)+clamp(v/(dt*.56), -1, 1)*mix);
            // A bank of etched brackets follows the real frame. Never copy
            // moving client pixels or change the pointer's hit rectangle.
            if (this._settings.get_boolean('wake')) {
                if (!run.cards.length)
                    run.cards = this._brackets();
                const travel = moving ? Math.min(82, 20+speed*52) : Math.min(50, 17+speed*40);
                run.distance = travel * this._settings.get_int('drag-distance') / 100;
                this._placeCards(run, 0);
            }
            const {size, frame} = geometry(actor);
            const state = this._effects.get(actor);
            const pose = {uMotion: motion, uEdges: run.edges, uSize: size, uFrame: frame};
            if (state?.name === 'inertia') {
                uniforms(state.effect, pose);
                state.timeline.rewind();
            } else {
                this._play(actor, 'inertia', this._duration(415, 'drag'),
                    {...pose, uResize: moving ? 0 : 1, uWidth: 44, uEcho: .85, uPower: this._gain()},
                    (effect, t) => {
                        const phase = (clock() % 50000) / 1000;
                        uniforms(effect, {uTime: phase, uDeadline: phase + 1 - t});
                        if (t > .08)
                            this._placeCards(run, t);
                    }, null, () => this._removeCards(run));
            }
        };
        run.ids = [win.connect('position-changed', update), win.connect('size-changed', update),
            win.connect('unmanaged', () => this._endDrag())];
    }

    _placeCards(run, t) {
        const rect = run.last, {edges} = run;
        const coast = 1-smooth(.08, .93, t);
        const intensity = this._gain();
        const count = run.cards.length;
        run.cards.forEach((group, index) => {
            const n = count === 1 ? 1 : count === 2 && index === 1 ? 2 : index;
            const lag = run.distance * [1,.53,.07][n] * coast;
            const margin = [11,8,5][n];
            group.set_position(rect.x - margin, rect.y - margin);
            group.get_children().forEach((corner,i) => {
                const vx = edges[i%2 ? 2 : 0], vy = edges[i>1 ? 3 : 1];
                corner.set_position(Math.round((i%2 ? rect.width + margin*2-64 : 0) - vx*lag),
                    Math.round((i>1 ? rect.height + margin*2-64 : 0) - vy*lag));
            });
            group.opacity = Math.round(Math.min(255, (count === 1 ? 242 : [110,165,246][n])*intensity)*coast);
        });
    }

    _removeCards(run) {
        for (const group of run.cards)
            group.destroy();
        run.cards.length = 0;
    }

    _brackets() {
        const file = this.dir.get_child('bracket.svg').get_uri();
        return [0,1,2].slice(0, this._settings.get_int('drag-traces')).map(n => {
            const actor = new Clutter.Actor({name: 'scarlet-wake-' + n, reactive: false});
            const group = global.window_group;
            group.get_parent().insert_child_above(actor, group);
            for (let i = 0; i < 4; i++) {
                const c = new St.Widget({width: 64, height: 64, reactive: false,
                    style: 'background-image: url("' + file + '"); background-size: contain;'});
                c.set_pivot_point(.5, .5);
                c.set_scale(i%2 ? -1 : 1, i>1 ? -1 : 1);
                actor.add_child(c);
            }
            return actor;
        });
    }

    _endDrag() {
        if (!this._grab)
            return;
        const run = this._grab;
        this._grab = null;
        for (const id of run.ids)
            run.win.disconnect(id);
        if (this._effects.get(run.actor)?.name !== 'inertia')
            this._removeCards(run);
    }

    _transit() {
        const from = this._workspace;
        this._workspace = global.workspace_manager.get_active_workspace_index();
        const direction = Math.sign(this._workspace - from);
        this._lastSwitch = clock();
        this._clear();
        if (!direction || !this._can('transit'))
            return;
        // Let Shell's native workspace glide bring the new group into view.
        this._switchId = GLib.timeout_add(GLib.PRIORITY_DEFAULT, 180, () => {
            this._switchId = 0;
            const win = global.display.focus_window;
            if (this._can('transit') && visible(win) && !win.is_on_all_workspaces()) {
                const actor = win.get_compositor_private();
                if (!this._effects.has(actor))
                    this._play(actor, 'transit', 300,
                        {uSize: geometry(actor).size, uDirection: [direction, 0], uPower: .73},
                        (effect, t) => uniforms(effect, {uTime: t}));
            }
            return GLib.SOURCE_REMOVE;
        });
    }

    _clear() {
        this._railX = null;
        this._endDrag();
        if (this._switchId)
            GLib.Source.remove(this._switchId);
        this._switchId = 0;
        for (const owner of this._shots.keys())
            this._dismiss(owner);
        for (const actor of this._pending.keys())
            this._cancel(actor);
        for (const actor of this._effects.keys())
            this._stop(actor);
        this._pointer.clear();
        this._sizes = new WeakMap();
        this._focus = global.display.focus_window;
        this._stack = this._order();
        this._rise = null;
    }

    disable() {
        for (const [object, id] of this._connections)
            object.disconnect(id);
        this._connections = [];
        this._clear();
        this._sliders.destroy();
        this._sliders = null;
        this._pointer.destroy();
        this._snippets.clear();
        this._focus = this._pointer = this._settings = this._animations = this._sounds = null;
    }
}
