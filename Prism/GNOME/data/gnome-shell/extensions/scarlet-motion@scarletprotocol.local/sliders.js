// SPDX-License-Identifier: GPL-3.0-or-later
// Decorative paint on GNOME 51's existing Quick Settings sliders. Native
// accessibility, gestures, focus, marks and value changes remain in Slider.
import Cairo from 'cairo';
import Clutter from 'gi://Clutter';
import {Slider} from 'resource:///org/gnome/shell/ui/slider.js';

function vertical(cr, top, bottom, stops) {
    const gradient = new Cairo.LinearGradient(0, top, 0, bottom);
    for (const stop of stops)
        gradient.addColorStopRGBA(...stop);
    cr.setSource(gradient);
}

function line(cr, x1, y1, x2, y2, width, color) {
    cr.setSourceRGBA(...color);
    cr.setLineWidth(width);
    cr.moveTo(x1, y1);
    cr.lineTo(x2, y2);
    cr.stroke();
}

// A chamfered billet around a recessed center, in a 20-unit design space.
function bevel(cr, r) {
    const a = r * .52;
    cr.moveTo(-a, -r);
    cr.lineTo(a, -r);
    cr.lineTo(r, -a);
    cr.lineTo(r, a);
    cr.lineTo(a, r);
    cr.lineTo(-a, r);
    cr.lineTo(-r, a);
    cr.lineTo(-r, -a);
    cr.closePath();
}

function drawHandle(cr, x, y, radius, bright) {
    cr.save();
    cr.translate(x, y);
    cr.scale(radius / 10, radius / 10);
    cr.setLineCap(Cairo.LineCap.ROUND);
    // Fully cover the circular CSS handle without increasing its footprint.
    cr.arc(0, 0, 10, 0, Math.PI * 2);
    cr.setSourceRGB(.09, .023, .04);
    cr.fill();
    bevel(cr, 8.85);
    vertical(cr, -9, 9, [
        [0, .92, .91, .94, 1], [.15, .52, .52, .57, 1],
        [.39, .20, .21, .24, 1], [.53, .07, .08, .10, 1],
        [.83, .40, .41, .45, 1], [1, .14, .12, .16, 1],
    ]);
    cr.fill();
    bevel(cr, 7.5);
    vertical(cr, -7.5, 7.5, [
        [0, .15, .15, .18, 1], [.22, .075, .077, .094, 1],
        [.55, .18, .18, .21, 1], [1, .055, .055, .067, 1],
    ]);
    cr.fill();
    line(cr, -3.9, -7.1, 3.9, -7.1, .65, [.92, .89, .95, .53]);
    line(cr, -3.7, 7.05, 3.7, 7.05, .9, [1, .02, .16, bright ? .98 : .77]);
    for (const i of [-1, 0, 1]) {
        const dx = i * 3.75;
        const h = i === 0 ? 4.1 : 3.3;
        const slit = (w, color) => line(cr, dx - .8, h, dx + .8, -h, w, color);
        slit(3.65, [.025, .022, .032, .98]);
        slit(3.1, [1, .005, .08, bright ? .48 : .32]);
        slit(2.05, [1, .013, .12, 1]);
        slit(.85, [1, .53, .55, bright ? 1 : .8]);
    }
    cr.restore();
}

function drawRail(cr, width, height, thickness, progress, limit, bright) {
    if (progress <= 0 || thickness <= 0 || limit <= 0)
        return;
    const r = thickness / 2;
    const end = r + (width - thickness) * progress;
    const y = height / 2;
    cr.save();
    // Keep the amplified portion and separator entirely native.
    cr.rectangle(0, 0, limit, height);
    cr.clip();
    cr.setLineCap(Cairo.LineCap.ROUND);
    line(cr, r, y, end, y, thickness * 2.25, [1, .0, .10, bright ? .085 : .055]);
    line(cr, r, y, end, y, thickness * 1.59, [1, .0, .10, bright ? .20 : .12]);
    vertical(cr, y - r, y + r, [
        [0, .48, .0, .075, 1], [.16, 1, .22, .30, 1],
        [.32, 1, .025, .12, 1], [.60, .94, .0, .095, 1],
        [.89, .59, .0, .053, 1], [1, .30, .0, .04, 1],
    ]);
    cr.setLineWidth(thickness);
    cr.moveTo(r, y);
    cr.lineTo(end, y);
    cr.stroke();
    line(cr, r, y - r * .55, end, y - r * .55, thickness * .135,
        [1, .66, .68, bright ? .92 : .67]);
    cr.restore();
}

function repaint(slider) {
    const [width, height] = slider.get_surface_size();
    const node = slider.get_theme_node();
    // Same rounding and coordinates as Slider.vfunc_repaint and BarLevel.
    const radius = Math.round(2 * node.get_length('-slider-handle-radius')) / 2;
    const bar = Math.min(width, node.get_length('-barlevel-height'));
    const max = slider.maximumValue;
    if (radius <= 0 || width < 2 * radius || height < 2 * radius || !(max > 0))
        return;
    const value = slider.value / max;
    const rtl = slider.get_text_direction() === Clutter.TextDirection.RTL;
    const center = radius + (width - 2 * radius) * value;
    const limit = slider.overdriveStart < max
        ? bar / 2 + (width - bar) * slider.overdriveStart / max -
            node.get_length('-barlevel-overdrive-separator-width') / 2
        : width;
    const bright = slider.hover || slider.has_key_focus();
    const cr = slider.get_context();
    cr.save();
    try {
        cr.save();
        if (rtl) {
            cr.translate(width, 0);
            cr.scale(-1, 1);
        }
        drawRail(cr, width, height, bar, value, limit, bright);
        cr.restore();
        drawHandle(cr, rtl ? width - center : center, height / 2, radius, bright);
    } finally {
        cr.restore();
        cr.$dispose();
    }
}

export class PrismSliders {
    constructor() {
        this._bindings = new Map();
        this._hooks = [];
        this._menu = null;
    }

    sync(menu) {
        if (this._menu !== menu) {
            this.destroy();
            if (!menu?.actor)
                return;
            this._menu = menu;
            // Shell adds indicators after startup. Watch the native containers
            // as well as refreshing on menu open for per-monitor submenus.
            const watch = (obj, signal, fn) => this._hooks.push([obj, obj.connect(signal, fn)]);
            watch(menu.actor, 'destroy', () => this.destroy());
            for (const group of [menu._grid, menu._overlay]) {
                if (!group)
                    continue;
                for (const signal of ['child-added', 'child-removed'])
                    watch(group, signal, () => this._discover());
            }
        }
        if (this._menu)
            this._discover();
    }

    _discover() {
        const found = new Set();
        const visit = actor => {
            if (actor instanceof Slider)
                found.add(actor);
            else
                actor.get_children().forEach(visit);
        };
        visit(this._menu.actor);
        for (const slider of this._bindings.keys()) {
            if (!found.has(slider))
                this._detach(slider);
        }
        for (const slider of found) {
            if (this._bindings.has(slider))
                continue;
            const paint = slider.connect_after('repaint', repaint);
            const death = slider.connect('destroy', () => this._detach(slider, true));
            this._bindings.set(slider, {paint, death});
            slider.queue_repaint();
        }
    }

    _detach(slider, dying = false) {
        const state = this._bindings.get(slider);
        if (!state)
            return;
        this._bindings.delete(slider);
        slider.disconnect(state.paint);
        if (!dying) {
            slider.disconnect(state.death);
            slider.queue_repaint();
        }
    }

    destroy() {
        for (const [actor, id] of this._hooks)
            actor.disconnect(id);
        this._hooks.length = 0;
        this._menu = null;
        for (const slider of this._bindings.keys())
            this._detach(slider);
    }
}
