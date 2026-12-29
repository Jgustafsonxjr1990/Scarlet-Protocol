// SPDX-License-Identifier: GPL-2.0-or-later
"use strict";

// All coordinates are logical pixels. KWin has already raised the target when
// stackingOrderChanged arrives. A short-lived cutout in its texture shows the
// retreating covers underneath. No geometry, focus or elevation to restore.
function visibleApp(w) {
    return w && w.managed && (w.normalWindow || w.dialog) && !w.deleted &&
        w.visible && !w.minimized && !w.hiddenByShowDesktop && !w.lockScreen &&
        !w.popupWindow && !w.outline && !w.keepAbove && !w.keepBelow &&
        w.onCurrentActivity && w.onCurrentDesktop;
}

function stack() {
    return Array.from(effects.stackingOrder).filter(visibleApp);
}

function overlap(a, b, screen) {
    const width = Math.min(a.x+a.width, b.x+b.width, screen.x+screen.width) -
        Math.max(a.x, b.x, screen.x);
    const height = Math.min(a.y+a.height, b.y+b.height, screen.y+screen.height) -
        Math.max(a.y, b.y, screen.y);
    return width >= 12 && height >= 12 && width*height >= 1400;
}

// Prefer the shortest way out, favoring open space. When there isn't room
// (identical maximized frames, for instance), slide only partway and let the
// reveal advance past the retreating edge. Never throw a window off screen.
function path(w, target, screen, limit, depth) {
    const routes = [];
    const add = (x, y, need, room, span) => {
        const travel = Math.min(need + 18, span * limit, Math.max(0, room));
        if (travel < 12) return;
        const penalty = Math.max(0, need - travel);
        routes.push({x, y, travel, cost: need + 1.4*penalty, extra: penalty + 4});
    };
    const right = screen.x + screen.width, bottom = screen.y + screen.height;
    add(1, 0, target.x+target.width-w.x, right-w.x-w.width*.42, screen.width);
    add(-1, 0, w.x+w.width-target.x, w.x+w.width*.58-screen.x, screen.width);
    add(0, -1, w.y+w.height-target.y, w.y+w.height*.58-screen.y, screen.height);
    add(0, 1, target.y+target.height-w.y, bottom-w.y-w.height*.42, screen.height);
    if (!routes.length) return null;
    routes.sort((a, b) => a.cost-b.cost);
    const r = routes[0];
    const distance = Math.round(r.travel*(1-.085*depth));
    const lift = r.x ? Math.min(Math.max(w.y-screen.y, 0), 9+3*depth) : 0;
    const dx = r.x*distance, dy = r.y*distance-lift;
    const extra = r.extra + r.travel-distance;
    return {
        window: w, dx, dy, shrink: .036 + .012*depth,
        rect: [w.x-target.x, w.y-target.y, w.width, w.height],
        sweep: [dx, dy, r.x*extra, r.y*extra]
    };
}

function uniform(shader, name, value) {
    effect.setUniform(shader, name, value);
}

function frame(shader, w, strength) {
    const box = w.expandedGeometry;
    uniform(shader, "uExtent", [box.width, box.height]);
    uniform(shader, "uFrame", [w.x-box.x, w.y-box.y, w.width, w.height]);
    uniform(shader, "uStrength", strength);
}

function phase(shader) {
    return {type: Effect.ShaderUniform, fragmentShader: shader, uniform: "uProgress",
            from: 0, to: 1, curve: QEasingCurve.Linear};
}

class Slipstream {
    constructor() {
        this.locked = false;
        this.showDesktop = false;
        this.running = new Map();
        this.settling = new Map();
        this.previous = stack();
        this.lastRaise = 0;
        this.covers = [];
        this.reveal = null;
        try {
            this.reveal = effect.addFragmentShader(Effect.MapTexture, "reveal.frag");
            // One program per simultaneous cover keeps directional uniforms local.
            for (let i = 0; i < 3; ++i)
                this.covers.push(effect.addFragmentShader(Effect.MapTexture, "edge.frag"));
        } catch (_) {
            // Some compositors expose animation without user shaders. Keep the
            // short native translation, with normal stacking and no cutout.
            this.reveal = null;
        }
        this.configure();
        effect.configChanged.connect(() => this.configure());
        effects.stackingOrderChanged.connect(() => this.restack());
        effects.windowAdded.connect(w => this.watch(w, true));
        effects.windowClosed.connect(w => this.forget(w));
        effects.windowDeleted.connect(w => this.forget(w));
        effects.screenAboutToLock.connect(() => { this.locked = true; this.reset(); });
        effects.screenLockingChanged.connect(locked => { this.locked = locked; this.reset(); });
        effects.showingDesktopChanged.connect(shown => { this.showDesktop = shown; this.reset(); });
        for (const signal of [effects.desktopChanging, effects.desktopChanged,
                effects.currentActivityChanged, effects.hasActiveFullScreenEffectChanged,
                effects.virtualScreenGeometryChanged, effects.sessionStateChanged]) {
            signal.connect(() => this.reset());
        }
        // ScriptedEffect emits id=0 for each completed attribute. Every
        // attribute for a given window shares one timeline and deadline.
        effect.animationEnded.connect(w => this.running.delete(w));
        for (const w of effects.stackingOrder) this.watch(w);
    }

    configure() {
        this.reset();
        const setting = (key, fallback, low, high) => {
            const n = Number(effect.readConfig(key, fallback));
            return Number.isFinite(n) ? Math.max(low, Math.min(n, high)) : fallback;
        };
        this.duration = setting("Duration", 540, 150, 1100);
        this.strength = setting("Strength", 84, 0, 100)/100;
        this.travel = setting("Travel", 21, 6, 35)/100;
    }

    watch(w, opening) {
        if (!w || !w.managed || !(w.normalWindow || w.dialog)) return;
        const changed = () => {
            if (this.running.has(w)) this.stop();
        };
        // A map, maximize or restore can itself reorder the stack while the
        // compositor is still waiting for the first buffer at the new size.
        const settle = () => {
            changed();
            this.settling.set(w, Date.now() + animationTime(440));
        };
        if (opening) settle();
        for (const signal of [w.windowMaximizedStateAboutToChange,
                w.windowMaximizedStateChanged, w.windowFullScreenChanged, w.minimizedChanged]) {
            signal.connect(settle);
        }
        for (const signal of [w.windowStartUserMovedResized, w.windowFrameGeometryChanged,
                w.windowKeepAboveChanged, w.windowKeepBelowChanged,
                w.windowDesktopsChanged, w.windowHiddenChanged]) {
            signal.connect(changed);
        }
    }

    forget(w) {
        if (this.running.has(w)) this.stop();
        this.settling.delete(w);
        this.previous = this.previous.filter(old => old !== w);
    }

    stop() {
        if (!this.running.size) return;
        for (const ids of this.running.values()) cancel(ids);
        // cancel() removes the damaged area along with the animation. Repaint
        // the part of the departing layer that was outside the real frame.
        effects.addRepaintFull();
        this.running.clear();
    }

    reset() {
        this.stop();
        this.previous = stack();
        this.lastRaise = 0;
    }

    restack() {
        const old = this.previous, order = stack();
        this.previous = order;
        const target = order[order.length-1];
        if (target === old[old.length-1]) return;
        this.stop();
        const index = old.indexOf(target);
        if (index < 0 || !target.normalWindow || target.fullScreen || target.move ||
            target.resize || this.locked || this.showDesktop || effects.hasActiveFullScreenEffect ||
            effects.animationTimeFactor <= 0 || !target.screen) return;
        const now = Date.now();
        if (now < (this.settling.get(target) || 0)) return;
        const screen = target.screen.geometry;
        const plans = [];
        for (let i = old.length-1; i > index && plans.length < 3; --i) {
            const w = old[i];
            if (!order.includes(w) || !overlap(w, target, screen)) continue;
            if (w.fullScreen || w.dialog || w.move || w.resize || w.screen !== target.screen) return;
            if (now < (this.settling.get(w) || 0)) return;
            const plan = path(w, target, screen, this.travel, plans.length);
            if (plan) plans.push(plan);
        }
        if (!plans.length) return;
        const elapsed = now-this.lastRaise;
        this.lastRaise = now;
        // Never queue motion or start a second reveal on fast key auto-repeat.
        if (elapsed >= 0 && elapsed < 105) return;
        const duration = animationTime(this.duration);
        if (duration < 2) return;
        this.play(target, plans, duration);
    }

    play(target, plans, duration) {
        if (this.reveal) {
            const shader = this.reveal;
            frame(shader, target, this.strength);
            for (let i = 0; i < 3; ++i) {
                const p = plans[i];
                uniform(shader, "uRect"+i, p ? p.rect : [0,0,0,0]);
                uniform(shader, "uSweep"+i, p ? p.sweep : [0,0,0,0]);
            }
            // Constant opacity tells KWin to paint the layers behind the mask.
            this.running.set(target, animate({window: target, duration, keepAlive: false,
                animations: [{type: Effect.Opacity, from: 1, to: 1}, phase(shader)]}));
        }
        for (let i = 0; i < plans.length; ++i) {
            const p = plans[i], w = p.window;
            const animations = [
                {type: Effect.Translation, curve: QEasingCurve.SineCurve,
                 from: {value1: 0, value2: 0}, to: {value1: p.dx, value2: p.dy}},
                {type: Effect.Scale, from: 1, to: 1-p.shrink, curve: QEasingCurve.SineCurve}
            ];
            if (this.reveal && this.strength > 0) {
                const shader = this.covers[i];
                frame(shader, w, this.strength);
                uniform(shader, "uDirection", [p.dx, p.dy]);
                animations.push(phase(shader));
            }
            this.running.set(w, animate({window: w, duration, keepAlive: false, animations}));
        }
    }
}

new Slipstream();
