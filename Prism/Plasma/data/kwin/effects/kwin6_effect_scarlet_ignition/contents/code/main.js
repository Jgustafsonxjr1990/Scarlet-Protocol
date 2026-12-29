// SPDX-License-Identifier: MIT
// Scarlet Protocol 10.3 · Ignition · KWin 6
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
class Ignition {
    constructor() {
        this.live = new Map();
        this.locked = false;
        this.shader = effect.addFragmentShader(Effect.MapTexture, "ignition.frag");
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
        effects.windowAdded.connect(w => {
            this.watch(w);
            this.trigger(w, false);
        });
        effects.windowClosed.connect(w => this.trigger(w, true));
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
        this.duration = read("Duration", 345, 1200);
        this.strength = read("Strength", 91, 100);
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
        w.minimizedChanged.connect(() => this.stop(w));
        w.windowMaximizedStateAboutToChange.connect(() => this.stop(w));
        w.windowStartUserMovedResized.connect(() => this.stop(w));
    }

    trigger(w, closing) {
        const last = this.stop(w);
        const duration = this.milliseconds(w);
        const role = closing ? Effect.WindowClosedGrabRole : Effect.WindowAddedGrabRole;
        if (!duration || !w.visible || w.minimized || effect.isGrabbed(w, role) ||
            (closing && w.skipsCloseAnimation) ||
            (/^(ksmserver|ksplashqml|ksmserver-logout-greeter|spectacle) /.test(w.windowClass)) ||
            (w.windowClass.startsWith("plasmashell ") && !w.hasDecoration)) return;

        // A short-lived dialog closes from the same opening, without flashing
        // an unmasked frame. Targets are symmetric in both directions.
        const start = closing ? (last ? this.elapsed(last) : 1) : 0;
        if (closing && start < .06) return;
        const end = closing ? 0 : 1;
        const time = Math.round(duration * (closing ? .86 * start : 1));
        if (time < 2) return;
        const scale = f => 1 - .055 * Math.pow(1 - f, 3);
        const offset = f => point(0, 12 * Math.pow(1 - f, 3));
        const easing = closing ? QEasingCurve.InCubic : QEasingCurve.OutCubic;
        const tracks = this.bounds(w).concat([
            this.uniform("uReveal", start, end),
            track(Effect.Scale, scale(start), scale(end), easing),
            track(Effect.Translation, offset(start), offset(end), easing),
            // Mark this frame translucent for the moving aperture. KWin must
            // also paint the windows behind an otherwise opaque application.
            track(Effect.Opacity, 1, 1)
        ]);
        this.play(w, { duration: time, role }, tracks, closing);
    }
}

new Ignition();
