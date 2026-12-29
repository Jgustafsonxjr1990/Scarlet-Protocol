// SPDX-License-Identifier: MIT
// Scarlet Protocol 10.3 · Recall · KWin 6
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
class Recall {
    constructor() {
        this.live = new Map();
        this.locked = false;
        this.shader = effect.addFragmentShader(Effect.MapTexture, "recall.frag");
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
            if (motion && --motion.remaining <= 0) this.live.delete(w);
        });
        effects.windowAdded.connect(w => this.watch(w));
        effects.windowClosed.connect(w => this.stop(w));
        effects.windowDataChanged.connect((w, role) => {
            const current = this.live.get(w);
            if (current && current.role === role && effect.isGrabbed(w, role)) this.stop(w);
        });
        for (const w of effects.stackingOrder) if (!w.deleted) this.watch(w);
    }

    configure() {
        this.clear();
        const read = (key, fallback, max) => {
            const n = Number(effect.readConfig(key, fallback));
            return Number.isFinite(n) ? clamp(n, 0, max) : fallback;
        };
        this.duration = read("Duration", 370, 1200);
        this.strength = read("Strength", 92, 100);
        effect.setUniform(this.shader, "uLight", this.strength / 100);
    }

    milliseconds(w) {
        if (this.locked || effects.animationTimeFactor <= 0 ||
            this.duration <= 0 || effects.hasActiveFullScreenEffect ||
            !w.managed || w.lockScreen || w.fullScreen || w.popupWindow ||
            w.outline || w.appletPopup || w.hiddenByShowDesktop ||
            !w.onCurrentDesktop || !w.onCurrentActivity ||
            !(w.normalWindow || w.dialog) || w.width < 2 || w.height < 2) return 0;
        return animationTime(this.duration);
    }

    stop(w) {
        const previous = this.live.get(w);
        if (previous) {
            this.live.delete(w);
            cancel(previous.ids);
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
        w.minimizedChanged.connect(() => this.transition(w));
        w.windowStartUserMovedResized.connect(() => this.stop(w));
        w.windowMaximizedStateAboutToChange.connect(() => this.stop(w));
    }

    target(w) {
        const icon = w.iconGeometry;
        const display = (w.screen && w.screen.geometry) || effects.virtualScreenGeometry;
        const r = w.geometry;
        const cx = r.x + r.width * .5, cy = r.y + r.height * .5;
        // Prefer the actual task (including vertical panels and other outputs).
        // A missing task falls back to this output's top panel, in logical px.
        const hasTask = icon && icon.width > 1 && icon.height > 1;
        const x = hasTask ? icon.x + icon.width / 2 : display.x + display.width * .5;
        const y = hasTask ? icon.y + icon.height / 2 : display.y + 24;
        return {
            dx: x - cx, dy: y - cy,
            width: Math.min(r.width, hasTask ? icon.width : 38),
            height: Math.min(r.height, hasTask ? icon.height : 18)
        };
    }

    transition(w) {
        const hiding = w.minimized;
        const role = hiding ? Effect.WindowMinimizedGrabRole : Effect.WindowUnminimizedGrabRole;
        const previous = this.stop(w);
        const duration = this.milliseconds(w);
        if (!duration || effect.isGrabbed(w, role)) return;

        // KWin 6.7 redirect() strips TerminateAtTarget on a second reversal.
        // Start a finite continuation at the current painted size instead.
        let start = hiding ? 0 : 1;
        if (previous) {
            const t = .5 - .5 * Math.cos(Math.PI * this.elapsed(previous));
            start = previous.start + t * (previous.end - previous.start);
        }
        const end = hiding ? 1 : 0;
        const time = Math.round(duration * Math.abs(start - end) * (hiding ? 1 : 1.08));
        if (time < 2) return;
        const dest = previous ? previous.dest : this.target(w);
        const r = w.geometry;
        const distance = Math.max(1, Math.hypot(dest.dx, dest.dy));
        const size = f => point(r.width + f * (dest.width - r.width),
                                r.height + f * (dest.height - r.height));
        const offset = f => point(f * dest.dx, f * dest.dy);
        const curve = QEasingCurve.InOutSine;
        this.play(w, { duration: time, role, start, end, dest }, this.bounds(w).concat([
            track(Effect.Size, size(start), size(end), curve),
            track(Effect.Translation, offset(start), offset(end), curve),
            this.uniform("uFold", start, end, curve),
            this.uniform("uAxisX", dest.dx / distance),
            this.uniform("uAxisY", dest.dy / distance),
            track(Effect.Opacity, 1, 1)
        ]));
    }
}

new Recall();
