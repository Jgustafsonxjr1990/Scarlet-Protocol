// SPDX-License-Identifier: GPL-2.0-or-later
"use strict";
// Each user motion retargets one finite KWin animation. Stationary window
// holds stop requesting paint, even if the mouse button stays down.
const glass = effect.addFragmentShader(Effect.MapTexture, "inertia.frag");
const watched = new Set();
let moving = null, lit = null, handle = null, locked = false, previous, origin = 0;
let vx = 0, vy = 0, strength = .88, release = 290;
function stop() {
    const ids = handle;
    handle = null;
    moving = lit = previous = null;
    vx = vy = 0;
    if (ids) cancel(ids);
}
function configure() {
    stop();
    release = effect.readConfig("Release", 290);
    strength = effect.readConfig("Strength", 88) / 100;
    effect.setUniform(glass, "uPower", strength);
    effect.setUniform(glass, "uWidth", effect.readConfig("Width", 40));
    effect.setUniform(glass, "uEcho", effect.readConfig("Echo", 64) / 100);
}
function permitted(w) {
    return w && !w.deleted && w.managed && (w.normalWindow || w.dialog) && w.visible &&
        !w.fullScreen && !w.minimized && !w.lockScreen && !w.outline && !w.popupWindow &&
        w.onCurrentDesktop && w.onCurrentActivity && strength && !locked && !effects.hasActiveFullScreenEffect;
}
function geometry(w) {
    const r = w.geometry;
    return {x:r.x, y:r.y, w:r.width, h:r.height, time:Date.now()};
}
function begin(w) {
    stop();
    if (!permitted(w) || animationTime(release) <= 1) return;
    moving = w;
    previous = geometry(w);
}
function step(w) {
    if (w !== moving) begin(w);
    if (w !== moving || !previous) return;
    if (!permitted(w) || !(w.move || w.resize)) { stop(); return; }
    const t = animationTime(release);
    if (t <= 1) { stop(); return; }
    const now = geometry(w), old = previous;
    previous = now;
    const dt = Math.max(6, now.time - old.time);
    const dx = now.x - old.x, dy = now.y - old.y;
    const dw = now.w - old.w, dh = now.h - old.h;
    if (Math.abs(dx)+Math.abs(dy)+Math.abs(dw)+Math.abs(dh) < .01) return;
    // For resize, light the side actually being pulled, even on inward strokes.
    const rx = dx ? -Math.abs(dx) : Math.abs(dw);
    const ry = dy ? -Math.abs(dy) : Math.abs(dh);
    const alpha = Math.min(1, dt / 34);
    const rate = 1 / Math.min(45, dt * .94);
    vx += (Math.min(1, Math.max(-1, (w.resize ? rx : dx) * rate)) - vx) * alpha;
    vy += (Math.min(1, Math.max(-1, (w.resize ? ry : dy) * rate)) - vy) * alpha;
    const outer = w.expandedGeometry;
    effect.setUniform(glass, "uMotion", [vx, vy]);
    effect.setUniform(glass, "uFrame", [now.x - outer.x, now.y - outer.y, now.w, now.h]);
    effect.setUniform(glass, "uSize", [outer.width, outer.height]);
    if (!handle) origin = now.time;
    // The deadline is in tail lengths. Imperfect delivery of a drag signal
    // can shorten a reflection, but can never leave a permanent shader.
    const timestamp = (now.time - origin) / t;
    const deadline = timestamp + 1;
    effect.setUniform(glass, "uDeadline", deadline);
    if (!handle || !retarget(handle, deadline, t)) {
        lit = w;
        handle = animate({window:w, duration:t, keepAlive:false, animations:[{
            type:Effect.ShaderUniform, fragmentShader:glass, uniform:"uTime",
            curve:QEasingCurve.Linear, from:timestamp, to:deadline
        }]});
    }
}
function interrupt(w) {
    if (moving === w || lit === w) stop();
}
function watch(w) {
    if (!w || !w.managed || !(w.normalWindow || w.dialog) || watched.has(w)) return;
    watched.add(w);
    w.windowStartUserMovedResized.connect(() => begin(w));
    w.windowStepUserMovedResized.connect(() => step(w));
    w.windowFinishUserMovedResized.connect(() => { if (w === moving) moving = null; });
    w.minimizedChanged.connect(() => interrupt(w));
    w.windowMaximizedStateAboutToChange.connect(() => interrupt(w));
    if (w.windowFullScreenChanged) w.windowFullScreenChanged.connect(() => interrupt(w));
    if (w.move || w.resize) begin(w);
}
function forget(w) { interrupt(w); watched.delete(w); }
effect.animationEnded.connect(w => { if (w === lit) { lit = handle = null; vx = vy = 0; } });
effect.configChanged.connect(configure);
effects.windowClosed.connect(forget);
effects.windowDeleted.connect(forget);
effects.windowAdded.connect(watch);
effects.windowActivated.connect(w => { if (lit && w !== lit) stop(); });
effects.screenLockingChanged.connect(state => { locked = state; stop(); });
effects.hasActiveFullScreenEffectChanged.connect(stop);
effects.desktopChanged.connect(stop);
configure();
for (const w of effects.stackingOrder) watch(w);
