// SPDX-License-Identifier: GPL-2.0-or-later
"use strict";
// Transit only paints newly visible app windows. A pinned window, a desktop
// carried with the mouse, the real panel and each wallpaper stay anchored.
const rail = effect.addFragmentShader(Effect.MapTexture, "transit.frag");
let duration = 300, power = .73, travel = 64, locked = false;
const active = new Map();
const known = new Set();
function end(w) {
    const ids = active.get(w);
    active.delete(w);
    if (ids) cancel(ids);
}
function clear() { for (const w of Array.from(active.keys())) end(w); }
function configure() {
    clear();
    duration = effect.readConfig("Duration", 300);
    power = effect.readConfig("Strength", 73) / 100;
    travel = effect.readConfig("Travel", 64);
    effect.setUniform(rail, "uPower", power);
}
function eligible(w, oldDesktop, carried) {
    if (!w || w === carried || w.deleted || w.move || w.resize || w.fullScreen || w.lockScreen ||
        w.popupWindow || w.minimized || !w.visible || !w.onCurrentDesktop || !w.onCurrentActivity ||
        !w.managed || !w.normalWindow || w.onAllDesktops) return false;
    for (const d of w.desktops) if (d === oldDesktop) return false;
    return true;
}
function change(oldDesktop, newDesktop, carried) {
    clear();
    const ms = animationTime(duration);
    if (locked || ms <= 1 || effects.hasActiveFullScreenEffect || !newDesktop ||
        !oldDesktop || oldDesktop === newDesktop || (effects.activeWindow && effects.activeWindow.fullScreen)) return;
    const desktops = Array.from(effects.desktops);
    const a = desktops.indexOf(oldDesktop), b = desktops.indexOf(newDesktop);
    if (a < 0 || b < 0) return;
    const stride = Math.max(1, effects.desktopGridWidth);
    const dx = Math.sign(b % stride - a % stride);
    const dy = Math.sign(Math.floor(b / stride) - Math.floor(a / stride));
    effect.setUniform(rail, "uDirection", [dx, dy]);
    // Only the front window receives the shader. Avoid a GPU pass per background app.
    let front = true;
    const windows = effects.stackingOrder;
    for (let i = windows.length - 1; i >= 0; --i) {
        const w = windows[i];
        if (!eligible(w, oldDesktop, carried)) continue;
        const distance = Math.min(travel, Math.min(w.width, w.height) * .25);
        const parts = [
            {type:Effect.Translation, from:{value1:distance*dx, value2:distance*dy},
             to:{value1:0,value2:0}, curve:QEasingCurve.OutCubic},
            {type:Effect.Opacity, from:.16, to:1, curve:QEasingCurve.OutCubic}
        ];
        if (power && front) parts.push({
            type:Effect.ShaderUniform, fragmentShader:rail, uniform:"uTime",
            from:0, to:1, curve:QEasingCurve.Linear
        });
        active.set(w, animate({window:w, duration:ms, keepAlive:false, animations:parts}));
        front = false;
    }
}
function watch(w) {
    if (!w || !w.managed || !w.normalWindow || known.has(w)) return;
    known.add(w);
    w.minimizedChanged.connect(() => end(w));
    w.windowStartUserMovedResized.connect(() => end(w));
    w.windowMaximizedStateAboutToChange.connect(() => end(w));
}
function forget(w) { end(w); known.delete(w); }
effect.configChanged.connect(configure);
effect.animationEnded.connect(w => active.delete(w));
effects.windowAdded.connect(watch);
effects.windowClosed.connect(forget);
effects.windowDeleted.connect(forget);
effects.desktopChanged.connect(change);
effects.screenLockingChanged.connect(state => { locked = state; clear(); });
effects.hasActiveFullScreenEffectChanged.connect(clear);
configure();
for (const w of effects.stackingOrder) watch(w);
