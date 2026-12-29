// SPDX-License-Identifier: GPL-3.0-or-later
// Scarlet Protocol Pointer Light. Adapted from cursor/illumination.py.
// One non-reactive, bounded surface. No seat grab, global hotkeys or idle polling.
import Clutter from 'gi://Clutter';
import GLib from 'gi://GLib';
import St from 'gi://St';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

const ruby = [1, 0, .318], scarlet = [.894, .098, .318];
const hot = [1, .94, .86], silver = [1, .69, .74], ink = [.043, .028, .055];
function rgb(settings, key) {
    let hex = settings.get_string(key);
    if (!/^#[0-9a-f]{6}$/i.test(hex))
        hex = settings.get_default_value(key).deep_unpack();
    return [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16) / 255);
}
const dragMask = Clutter.ModifierType.BUTTON1_MASK | Clutter.ModifierType.BUTTON2_MASK |
    Clutter.ModifierType.BUTTON3_MASK;
const rad = Math.PI / 180;
const now = () => GLib.get_monotonic_time() / 1000;

function arc(cr, r, start, span, rgb, alpha, width) {
    cr.setSourceRGBA(...rgb, Math.min(1, alpha));
    cr.setLineWidth(width);
    cr.arc(0, 0, r, -(start + span) * rad, -start * rad);
    cr.stroke();
}

function dot(cr, x, y, radius, rgb, alpha) {
    cr.setSourceRGBA(...rgb, Math.min(1, alpha));
    cr.arc(x, y, radius, 0, 2 * Math.PI);
    cr.fill();
}

function press(cr, button, size, t, gain, still, color) {
    const p = Math.max(0, Math.min(1, t));
    const fade = Math.pow(1 - p, 1.35) * Math.max(0, Math.min(1.5, gain));
    if (fade <= 0.004)
        return;
    const al = v => Math.min(1, v * fade);
    const w = Math.max(0.6, Math.min(1.4, size / 34));
    if (still) {
        arc(cr, size * 0.8, 0, 360, ink, al(0.6), 4.2 * w);
        arc(cr, size * 0.8, 0, 360, color, al(0.95), 2 * w);
        return;
    }
    const ease = 1 - Math.pow(1 - p, 3);
    // Batches n polar segments into a single stroke.
    const spokes = (n, r0, r1, start, skew, rgb, alpha, width) => {
        cr.newPath();
        for (let i = 0; i < n; i++) {
            const a = (start + i * 360 / n) * rad;
            const b = a + skew * rad;
            cr.moveTo(Math.cos(a) * r0, Math.sin(a) * r0);
            cr.lineTo(Math.cos(b) * r1, Math.sin(b) * r1);
        }
        cr.setSourceRGBA(...rgb, alpha);
        cr.setLineWidth(width);
        cr.stroke();
    };
    if (button === 1) {
        // Split brackets close inward, then lock with a white-hot flash.
        const r = size * (1 - 0.2 * ease);
        const span = 72 + 40 * ease;
        const flash = Math.max(0, 1 - Math.abs(p - 0.3) / 0.3);
        arc(cr, r * 0.8, 0, 360, ink, al(0.3), 1.2 * w);
        for (const mid of [0, 180]) {
            const s = mid - span / 2;
            arc(cr, r, s, span, ruby, al(0.13), 12 * w);
            arc(cr, r, s, span, scarlet, al(0.2), 7.5 * w);
            arc(cr, r, s - 1.5, span + 3, ink, al(0.85), 5.2 * w);
            arc(cr, r, s, span, color, al(0.95), 2.8 * w);
            arc(cr, r + 0.9 * w, s + 5, span * 0.42, hot, al(0.85), 0.8 * w);
            arc(cr, r - 1.6 * w, s + 4, span - 8, silver, al(0.3), 0.6 * w);
        }
        for (const s of [-span / 2, span / 2]) {
            spokes(2, r + 1.4 * w, r * 0.76, s, 0, ink, al(0.8), 4 * w);
            spokes(2, r + 1.4 * w, r * 0.78, s, 0, color, al(0.95), 1.9 * w);
        }
        spokes(2, r * 0.86, r * 1.02, 90, 0, ink, al(0.75), 4.4 * w);
        spokes(2, r * 0.88, r, 90, 0, hot, al(0.35 + 0.65 * flash), 1.7 * w);
        return;
    }
    const r = size * (0.58 + 0.38 * ease);
    arc(cr, r, 0, 360, ruby, al(0.13), 13 * w);
    arc(cr, r, 0, 360, scarlet, al(0.17), 8 * w);
    if (button === 2) {
        // Knurled collar turns one way while the aperture blades counter-rotate.
        const turn = 85 * ease;
        arc(cr, r, 0, 360, ink, al(0.82), 6 * w);
        spokes(28, r - 2.1 * w, r + 2.3 * w, turn, 0, color, al(0.95), 1.5 * w);
        spokes(7, r - 1.2 * w, r + 2.3 * w, turn, 0, hot, al(0.85), 0.9 * w);
        arc(cr, r + 2.8 * w, 190, 100, silver, al(0.65), 0.7 * w);
        arc(cr, r - 3 * w, 10, 100, silver, al(0.35), 0.7 * w);
        arc(cr, r - 3 * w, 190, 100, ink, al(0.7), 0.9 * w);
        spokes(6, r * 0.8, r * 0.62, -turn * 0.7, 48, ink, al(0.75), 3.6 * w);
        spokes(6, r * 0.8, r * 0.62, -turn * 0.7, 48, color, al(0.9), 1.7 * w);
        spokes(6, r * 0.79, r * 0.7, -turn * 0.7, 20, hot, al(0.7), 0.7 * w);
        return;
    }
    // Concentric iris: beveled rim, inner blades, three lit slits and a spark.
    const spin = -90 + 32 * ease;
    const inner = r * (0.66 + 0.1 * ease);
    arc(cr, r, 0, 360, ink, al(0.85), 5.4 * w);
    arc(cr, r, 0, 360, color, al(0.9), 2.6 * w);
    arc(cr, r + 1.1 * w, 180, 95, hot, al(0.8), 0.8 * w);
    arc(cr, r - 1.1 * w, 0, 95, ink, al(0.7), 0.9 * w);
    arc(cr, inner, 0, 360, ink, al(0.65), 2.8 * w);
    arc(cr, inner, 0, 360, silver, al(0.42), 0.8 * w);
    spokes(9, inner, r - 2.4 * w, spin, 16, ink, al(0.7), 2.4 * w);
    spokes(9, inner, r - 2.4 * w, spin, 16, scarlet, al(0.6), 0.9 * w);
    for (let i = 0; i < 3; i++) {
        const s = spin + i * 120;
        arc(cr, r, s - 17, 34, ink, al(0.95), 4.6 * w);
        arc(cr, r, s - 14, 28, scarlet, al(1), 2.6 * w);
        arc(cr, r, s - 10, 20, hot, al(1), 1.1 * w);
    }
    const a = spin * rad;
    const x = Math.cos(a) * r;
    const y = -Math.sin(a) * r;
    spokes(1, r - 4 * w, r + 5 * w, -spin, 0, hot, al(0.8), 0.8 * w);
    dot(cr, x, y, 3.4 * w, scarlet, al(0.4));
    dot(cr, x, y, 1.5 * w, hot, al(1));
}

// Project a tapered ribbon along the real path. Smooth the normals and clip by
// arc length so both fast sweeps and slow turns keep the same finite footprint.
function shape(points, limit) {
    const mesh = [];
    let distance = 0;
    for (let i = 0; i + 1 < points.length && distance < limit; i++) {
        const a = points[i], b = points[i + 1];
        const dx = b.x - a.x, dy = b.y - a.y;
        const len = Math.hypot(dx, dy);
        if (len < .1)
            continue;
        const count = Math.max(1, Math.ceil(Math.min(len, limit - distance) / 6));
        const span = Math.min(len, limit - distance);
        for (let j = 0; j < count; j++) {
            const at = j * span / count;
            const f = (distance + at) / limit;
            mesh.push({x: a.x + dx * at / len, y: a.y + dy * at / len,
                nx: -dy / len, ny: dx / len, k: (1 - f) ** .8});
        }
        distance += span;
        if (distance >= limit || i === points.length - 2)
            mesh.push({x: a.x + dx * span / len, y: a.y + dy * span / len, nx: 0, ny: 0, k: 0});
    }
    return mesh;
}

function ribbon(cr, mesh, width, rgb, alpha, bend = 0) {
    cr.setSourceRGBA(...rgb, Math.min(1, alpha));
    for (const sign of [1, -1]) {
        for (let i = 0; i < mesh.length; i++) {
            const p = mesh[sign === 1 ? i : mesh.length - 1 - i];
            const w = p.k * (width * sign + bend * 4 * (1 - p.k));
            cr.lineTo(p.x + p.nx * w, p.y + p.ny * w);
        }
    }
    cr.closePath();
    cr.fill();
}

export class PointerLight {
    constructor(settings, isActive, motion) {
        this.settings = settings;
        this.isActive = isActive;
        this.motion = motion;
        this.points = [];
        this.rings = [];
        this.timer = 0;
        this.area = new St.DrawingArea({name: 'scarlet-pointer-light',
            reactive: false, can_focus: false, visible: false});
        this.area.connect('repaint', area => {
            const cr = area.get_context();
            try {
                cr.translate(-area.x, -area.y);
                cr.setLineCap(1);
                this.paint(cr);
            } finally {
                cr.$dispose();
            }
        });
        Main.uiGroup.add_child(this.area);
        this.reload();
    }

    reload() {
        this.clear();
        const s = this.settings;
        this.trailColor = rgb(s, 'trail-color');
        this.clickColors = ['primary-color', 'secondary-color', 'middle-color'].map(key => rgb(s, key));
        this.drawTrail = s.get_boolean('trail');
        this.drawClick = s.get_boolean('clicks');
        this.dragAccent = s.get_boolean('drag');
        this.dragOnly = s.get_boolean('drag-only');
        this.length = s.get_int('trail-length');
        this.life = s.get_int('trail-life');
        this.width = s.get_int('trail-width') / 20;
        this.clickLife = s.get_int('click-life');
        this.size = s.get_int('click-size');
        this.gain = s.get_int('intensity') / 100;
        this.radius = Math.max(160, this.length + 35);
        this.area.set_size(2 * this.radius, 2 * this.radius);
    }

    event(event) {
        const kind = event.type();
        if (kind !== Clutter.EventType.MOTION && kind !== Clutter.EventType.BUTTON_PRESS)
            return;
        if (!this.gain || !this.isActive())
            return;
        const [x, y] = event.get_coords();
        const time = now();
        if (kind === Clutter.EventType.BUTTON_PRESS) {
            if (!this.drawClick)
                return;
            const button = [1, 3, 2].indexOf(event.get_button());
            if (button < 0)
                return;
            const still = !this.motion();
            this.rings.unshift({x, y, time, button, still, life: still ? 135 : this.clickLife});
            if (this.rings.length > 6)
                this.rings.pop();
        } else {
            const drag = !!(event.get_state() & dragMask);
            if (!this.drawTrail || !this.motion() || (this.dragOnly && !drag))
                return;
            const last = this.points[0];
            if (last) {
                const d = Math.hypot(x - last.x, y - last.y);
                if (d < 1)
                    return;
                if (d > Math.max(440, 2.2 * this.length) || time - last.time > this.life)
                    this.points.length = 0;
            }
            this.points.unshift({x, y, time, drag});
            if (this.points.length > 72)
                this.points.pop();
        }
        this.x = Math.round(x);
        this.y = Math.round(y);
        if (!this.timer) {
            this.tick();
            this.timer = GLib.timeout_add(GLib.PRIORITY_DEFAULT, 16, () => this.tick());
        }
    }

    tick() {
        const time = now();
        this.points = this.points.filter(p => time - p.time < this.life);
        this.rings = this.rings.filter(r => time - r.time < r.life &&
            Math.max(Math.abs(r.x - this.x), Math.abs(r.y - this.y)) < this.radius);
        if ((!this.points.length && !this.rings.length) || !this.isActive()) {
            this.timer = 0;
            this.clear();
            return GLib.SOURCE_REMOVE;
        }
        this.area.set_position(this.x - this.radius, this.y - this.radius);
        this.area.show();
        this.area.queue_repaint();
        return GLib.SOURCE_CONTINUE;
    }

    paint(cr) {
        const time = now();
        for (const r of this.rings) {
            cr.save();
            cr.translate(r.x, r.y);
            // Fade an older press before it can clip against the moving surface.
            const room = this.radius - Math.max(Math.abs(r.x - this.x), Math.abs(r.y - this.y));
            const fade = Math.max(0, Math.min(1, (room - 1.08 * this.size - 18) / 30));
            press(cr, r.button, this.size, Math.min(1, (time - r.time) / r.life),
                this.gain * fade, r.still, this.clickColors[r.button]);
            cr.restore();
        }
        const front = this.points[0];
        if (!front || this.points.length < 2)
            return;
        const rest = Math.min(1, (time - front.time) / this.life);
        const m = shape(this.points, this.length * (1 - rest ** 1.1));
        if (m.length < 2)
            return;
        const a = this.gain * (1 - rest) ** 1.5;
        const drag = front.drag && this.dragAccent;
        const w = this.width * (drag ? 1.24 : 1);
        for (const [scale, gain] of [[14,.05], [10,.075], [7,.12], [4.6,.18], [3,.25]])
            ribbon(cr, m, w * scale, ruby, a * gain);
        ribbon(cr, m, w + 1.25, ink, .78 * a);
        ribbon(cr, m, w + .39, ruby, 1.18 * a);
        ribbon(cr, m, w * .70, this.trailColor, 1.2 * a);
        ribbon(cr, m, w * .34, hot, .92 * a);
        ribbon(cr, m, .84, scarlet, a * .89, 4 * w);
        ribbon(cr, m, .42, silver, a * .79, 4 * w);
        if (drag) {
            ribbon(cr, m, 1.28, ruby, .88 * a, -4 * w);
            ribbon(cr, m, .60, silver, .87 * a, -4 * w);
        }
        const x = front.x + 6 * m[0].ny, y = front.y - 6 * m[0].nx;
        for (const [r, f] of [[16,.10], [10,.19], [6,.38], [3,.72]])
            dot(cr, x, y, r, ruby, a * f);
        dot(cr, x, y, 1.7, hot, a);
    }

    clear() {
        if (this.timer)
            GLib.Source.remove(this.timer);
        this.timer = 0;
        this.area.hide();
        this.points.length = this.rings.length = 0;
        this.x = this.y = 0;
    }

    destroy() {
        this.clear();
        this.area.destroy();
    }
}
