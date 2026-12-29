// SPDX-License-Identifier: GPL-2.0-or-later
"use strict";
const edge = effect.addFragmentShader(Effect.MapTexture, "aperture.frag");
const handles = new Map();
let locked = false, strength, up, down, travel;
function cancelFor(w) {
    const ids = handles.get(w);
    handles.delete(w);
    if (ids) cancel(ids);
}
function reset() { for (const w of Array.from(handles.keys())) cancelFor(w); }
function configure() {
    reset();
    up = effect.readConfig("Open", 210);
    down = effect.readConfig("Close", 135);
    travel = effect.readConfig("Travel", 8);
    strength = effect.readConfig("Strength", 83) / 100;
    effect.setUniform(edge, "uLight", strength);
}
// Standard Plasma animations own the physical slide for panel popups.
// Keep those and let our reflection ride on their moving surface.
function isMenu(w) {
    if (!w || w.lockScreen || w.dock || w.desktopWindow || w.tooltip ||
        w.notification || w.criticalNotification || w.onScreenDisplay || w.outline ||
        w.splash || w.fullScreen || w.width < 114 || w.height < 50 ||
        /spectacle|kscreenlocker|ksmserver|scarlet-cursor/i.test(String(w.windowClass))) return false;
    return w.appletPopup || w.popupMenu || w.dropdownMenu || w.menu ||
        (String(w.windowClass).indexOf("plasmashell") !== -1 && !w.normalWindow &&
         !w.dialog && (w.popupWindow || w.skipsCloseAnimation === false));
}
function illuminate(w, opening) {
    cancelFor(w);
    const ms = animationTime(opening ? up : down);
    if (ms <= 1 || locked || !strength || effects.hasActiveFullScreenEffect ||
        !isMenu(w) || (!opening && w.skipsCloseAnimation)) return;
    const screen = w.screen && w.screen.geometry;
    const wy = w.y + w.height / 2;
    let side = 0;
    if (screen && (w.appletPopup || String(w.windowClass).indexOf("plasmashell") !== -1)) {
        const dist = [w.y - screen.y, screen.y + screen.height - w.y - w.height,
                      w.x - screen.x, screen.x + screen.width - w.x - w.width];
        side = dist.indexOf(Math.min.apply(null, dist));
    } else if (screen && wy > screen.y + screen.height * .7) side = 1;
    const phase = side * 2;
    const parts = [{ type:Effect.ShaderUniform, fragmentShader:edge, uniform:"uPhase",
        curve:QEasingCurve.Linear, from:phase + (opening ? 0 : 1), to:phase + (opening ? 1 : 0) }];
    const role = opening ? Effect.WindowAddedGrabRole : Effect.WindowClosedGrabRole;
    if (travel > 0 && !w.appletPopup && !effect.isGrabbed(w, role)) {
        const distance = Math.min(travel, w.height * .055);
        const offset = {value1:0, value2:distance * (side === 1 ? 1 : -1)};
        const nil = {value1:0, value2:0};
        parts.push({type:Effect.Translation, from:opening ? offset : nil, to:opening ? nil : offset,
                    curve:opening ? QEasingCurve.OutCubic : QEasingCurve.InCubic});
    }
    handles.set(w, animate({window:w, duration:ms, keepAlive:!opening, animations:parts}));
}
effect.configChanged.connect(configure);
effect.animationEnded.connect(w => handles.delete(w));
effects.windowAdded.connect(w => illuminate(w, true));
effects.windowClosed.connect(w => illuminate(w, false));
effects.windowDeleted.connect(w => handles.delete(w));
effects.screenLockingChanged.connect(state => { locked = state; reset(); });
effects.hasActiveFullScreenEffectChanged.connect(reset);
effects.desktopChanged.connect(reset);
configure();
