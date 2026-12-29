// SPDX-License-Identifier: MIT
// Scarlet Protocol 10.3 · Overdrive · KWin 6
"use strict";

function clamp(x, low, high) {
    return Math.min(high, Math.max(low, x));
}

function point(x, y) {
    return { value1: x, value2: y };
}

function track(type, from, to, curve) {
    return { type, from, to, curve: curve || QEasingCurve.Linear };
}

// Every component is a temporary KWin paint animation. Never change the
// client's opacity, frame, focus, maximize state or minimized state.
class Overdrive {
    constructor() {
        this.live = new Map();
        this.locked = false;
        this.shader = effect.addFragmentShader(Effect.MapTexture, "overdrive.frag");
        this.configure();
        effect.configChanged.connect(() => this.configure());
        effects.screenLockingChanged.connect(locked => {
            this.locked = locked;
            this.clear();
        });
        effects.hasActiveFullScreenEffectChanged.connect(() => this.clear());
        effects.desktopChanged.connect(() => this.clear());
        effects.showingDesktopChanged.connect(() => this.clear());
        effects.windowDeleted.connect(w => this.live.delete(w));
        // KWin 6.7 signals once per track and reports zero instead of its ID.
        // Never change native animation lists from inside that callback.
        effect.animationEnded.connect(w => {
            const motion = this.live.get(w);
            if (motion && --motion.remaining <= 0) {
                this.release(w, motion);
                this.live.delete(w);
            }
        });
        effects.windowAdded.connect(w => this.watch(w));
        effects.windowClosed.connect(w => this.stop(w));
        for (const w of effects.stackingOrder) if (!w.deleted) this.watch(w);
    }

    configure() {
        this.clear();
        const read = (key, fallback, max) => {
            const n = Number(effect.readConfig(key, fallback));
            return Number.isFinite(n) ? clamp(n, 0, max) : fallback;
        };
        this.duration = read("Duration", 365, 1200);
        this.strength = read("Strength", 94, 100);
        effect.setUniform(this.shader, "uLight", this.strength / 100);
    }

    milliseconds(w) {
        if (this.locked || effects.animationTimeFactor <= 0 ||
            this.duration <= 0 || effects.hasActiveFullScreenEffect ||
            !w.managed || w.lockScreen || w.fullScreen || w.popupWindow ||
            w.outline || w.appletPopup || w.hiddenByShowDesktop ||
            !w.onCurrentDesktop || !w.onCurrentActivity ||
            !w.normalWindow || w.width < 2 || w.height < 2) return 0;
        return animationTime(this.duration);
    }

    stop(w) {
        const previous = this.live.get(w);
        if (previous) {
            this.live.delete(w);
            this.release(w, previous);
            if (previous.ids.length) cancel(previous.ids);
        }
        return previous;
    }

    clear() {
        for (const w of Array.from(this.live.keys())) this.stop(w);
    }

    uniform(name, from, to = from, curve = QEasingCurve.Linear) {
        return { type: Effect.ShaderUniform, fragmentShader: this.shader,
                 uniform: name, from, to, curve };
    }

    // The redirected texture includes shadow padding. Pass the actual frame
    // coordinates on per-window tracks so simultaneous windows never share them.
    bounds(w) {
        const r = w.geometry, e = w.expandedGeometry;
        const width = Math.max(1, e.width), height = Math.max(1, e.height);
        return [
            this.uniform("uLeft", (r.x - e.x) / width),
            this.uniform("uTop", (r.y - e.y) / height),
            this.uniform("uWidth", r.width / width),
            this.uniform("uHeight", r.height / height)
        ];
    }

    play(w, state, animations, keepAlive = false) {
        const ids = animate({ window: w, duration: state.duration, keepAlive, animations });
        state.ids = (state.ids || []).concat(ids);
        state.remaining = state.ids.length;
        state.started = Date.now();
        this.live.set(w, state);
    }

    elapsed(motion) {
        return clamp((Date.now() - motion.started) / motion.duration, 0, 1);
    }

    watch(w) {
        w.windowMaximizedStateAboutToChange.connect(() => this.capture(w));
        w.windowMaximizedStateChanged.connect(() => this.resize(w));
        w.windowStartUserMovedResized.connect(() => this.stop(w));
        w.minimizedChanged.connect(() => this.stop(w));
        w.windowFrameGeometryChanged.connect(() => {
            const a = this.live.get(w);
            if (a && a.to && !this.same(a.to, w.geometry)) this.stop(w);
        });
    }

    rect(w) {
        const g = w.geometry;
        return { x: g.x, y: g.y, width: g.width, height: g.height };
    }

    same(a, b) {
        return a.x === b.x && a.y === b.y && a.width === b.width && a.height === b.height;
    }

    capture(w) {
        const previous = this.stop(w);
        let duration = this.milliseconds(w);
        if (!duration || !w.visible || w.minimized) return;
        const from = this.rect(w);
        let initial;
        if (previous && previous.to) {
            // Evaluate the interrupted OutCubic path before reversing it.
            const t = 1 - Math.pow(1 - this.elapsed(previous), 3);
            for (const key of ["x", "y", "width", "height"]) {
                from[key] = previous.from[key] + t * (previous.to[key] - previous.from[key]);
            }
            duration = Math.max(1, Math.round(duration * Math.max(.2, t)));
            initial = previous.start + (previous.end - previous.start) * this.elapsed(previous);
        }
        // Blending the old frame over the resized one duplicates the controls
        // on X11. Wait for the new frame, then transform that one surface.
        this.live.set(w, { from, duration, initial, ids: [] });
    }

    resize(w) {
        const a = this.live.get(w);
        if (!a || a.to) return;
        const to = this.rect(w), from = a.from;
        if (!this.milliseconds(w) || !w.visible || w.minimized || this.same(from, to)) {
            this.stop(w);
            return;
        }
        const growing = to.width * to.height > from.width * from.height;
        const dx = from.x + from.width / 2 - to.x - to.width / 2;
        const dy = from.y + from.height / 2 - to.y - to.height / 2;
        const curve = QEasingCurve.OutCubic;
        a.to = to;
        a.end = growing ? 1 : 0;
        a.start = a.initial === undefined ? (growing ? 0 : 1) : a.initial;
        this.play(w, a, [
            track(Effect.Size, point(from.width, from.height), point(to.width, to.height), curve),
            track(Effect.Translation, point(dx, dy), point(0, 0), curve),
            track(Effect.Opacity, 1, 1)
        ]);
        // An X11 client can be between buffer sizes when the geometry signal
        // arrives. Redirect only on its first repaint, never on the old pixmap.
        // Unresponsive clients still get the finite native geometry animation.
        if (this.strength > 0) {
            a.repaint = () => this.draw(w, a);
            w.windowDamaged.connect(a.repaint);
        }
    }

    release(w, a) {
        if (a.repaint) {
            w.windowDamaged.disconnect(a.repaint);
            delete a.repaint;
        }
    }

    draw(w, a) {
        this.release(w, a);
        if (this.live.get(w) !== a) return;
        const fraction = this.elapsed(a);
        const time = Math.round(a.duration * (1.0 - fraction));
        if (time <= 1) return;
        const start = a.start + (a.end - a.start) * fraction;
        const ids = animate({ window: w, duration: time, keepAlive: false,
            animations: this.bounds(w).concat([this.uniform("uTravel", start, a.end)]) });
        a.ids = a.ids.concat(ids);
        a.remaining += ids.length;
    }
}

new Overdrive();
