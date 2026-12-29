// SPDX-License-Identifier: GPL-2.0-or-later
"use strict";
// A single incoming light. Slipstream has sole control of the departing windows.
const lens = effect.addFragmentShader(Effect.MapTexture, "contour.frag");
const quiet = new Map();
let focus = effects.activeWindow, active = null, handle = null, locked = false, hold = 0;
let duration = 450, intensity = 0.88;
function clear() {
    const ids = handle;
    handle = null;
    active = null;
    if (ids) cancel(ids);
}
function configure() {
    clear();
    duration = effect.readConfig("Duration", 450);
    intensity = effect.readConfig("Strength", 88) / 100;
    effect.setUniform(lens, "uPower", intensity);
    effect.setUniform(lens, "uWidth", effect.readConfig("Width", 24));
}
function app(w) {
    return w && !w.deleted && w.managed && (w.normalWindow || w.dialog) &&
        !w.lockScreen && !w.fullScreen && !w.popupWindow && !w.outline &&
        !w.minimized && w.visible && w.onCurrentDesktop && w.onCurrentActivity &&
        !w.move && !w.resize && w.width > 96 && w.height > 64;
}
function manage(w, existing) {
    if (!w || !w.managed || quiet.has(w)) return;
    quiet.set(w, existing ? 0 : Date.now() + animationTime(540));
    function rest() {
        if (w === active) clear();
        if (quiet.has(w)) quiet.set(w, Date.now() + animationTime(520));
    }
    w.windowStartUserMovedResized.connect(rest);
    w.windowMaximizedStateAboutToChange.connect(rest);
    w.minimizedChanged.connect(rest);
    if (w.windowFullScreenChanged) w.windowFullScreenChanged.connect(rest);
}
function closeWindow(w) {
    if (w === active) clear();
    if (w === focus) focus = null;
    quiet.delete(w);
}
function reset() {
    clear();
    focus = effects.activeWindow;
    hold = Date.now() + animationTime(480);
}
function activated(w) {
    const before = focus;
    if (w === before) return;
    clear();
    if (!app(w)) return;
    focus = w;
    if (!quiet.has(w)) { manage(w, false); return; }
    const time = animationTime(duration);
    if (!app(before) || time <= 1 || !intensity || locked || effects.hasActiveFullScreenEffect ||
        Date.now() < Math.max(hold, quiet.get(w))) return;
    // The overlap and its incoming reflection belong to Slipstream.
    const overlapWidth = Math.min(w.x+w.width, before.x+before.width) - Math.max(w.x, before.x);
    const overlapHeight = Math.min(w.y+w.height, before.y+before.height) - Math.max(w.y, before.y);
    if (overlapWidth > 4 && overlapHeight > 4) return;
    const outer = w.expandedGeometry;
    // Inset from KWin's shadow texture to the actual frame, including asymmetric borders.
    effect.setUniform(lens, "uFrame", [
        w.x - outer.x, w.y - outer.y, w.width, w.height
    ]);
    effect.setUniform(lens, "uSize", [outer.width, outer.height]);
    effect.setUniform(lens, "uReverse", before.x + before.width * .5 > w.x + w.width * .5 ? 1 : 0);
    active = w;
    handle = animate({
        window: w, duration: time, keepAlive: false,
        animations: [{type: Effect.ShaderUniform, fragmentShader: lens, uniform: "uTime",
                      from: 0, to: 1, curve: QEasingCurve.Linear}]
    });
}
effect.configChanged.connect(configure);
effect.animationEnded.connect(w => { if (w === active) { active = null; handle = null; } });
effects.windowAdded.connect(w => manage(w, false));
effects.windowActivated.connect(activated);
effects.windowClosed.connect(closeWindow);
effects.windowDeleted.connect(closeWindow);
effects.desktopChanged.connect(reset);
effects.screenLockingChanged.connect(state => { locked = state; reset(); });
effects.hasActiveFullScreenEffectChanged.connect(reset);
configure();
for (const w of effects.stackingOrder) manage(w, true);
