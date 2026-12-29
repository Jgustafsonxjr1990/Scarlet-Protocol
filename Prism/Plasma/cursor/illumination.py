# SPDX-License-Identifier: GPL-3.0-or-later
"""Bounded, short-lived geometry for Scarlet's X11 pointer lighting."""
from collections import deque
from math import cos, sin, hypot, radians, pi, atan2, degrees

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPen, QPolygonF, QRadialGradient

RUBY = '#ff0051'
SCARLET = '#e41951'
HOT = '#fff2e3'
INK = '#0b070e'


def ink(rgb, alpha):
    c = QColor(rgb)
    c.setAlphaF(min(1.0, max(0.0, alpha)))
    return c


def pen(color, alpha, width):
    p = QPen(ink(color, alpha))
    p.setWidthF(width)
    p.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    return p


def disc(p, x, y, radius, color, alpha):
    if alpha < .004:
        return
    brush = QRadialGradient(x, y, radius)
    for at, amount in ((0, 1), (.17, .75), (.46, .30), (.72, .09), (1, 0)):
        brush.setColorAt(at, ink(color, alpha * amount))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(brush)
    p.drawEllipse(QPointF(x, y), radius, radius)


def glint(p, x, y, angle, width, alpha):
    p.save()
    p.translate(x, y)
    p.rotate(angle)
    p.scale(width, 1.0)
    disc(p, 0, 0, 4.2, RUBY, alpha * .84)
    disc(p, 0, 0, 2.4, '#ffb59f', alpha * .91)
    disc(p, 0, 0, 1.3, HOT, alpha)
    p.restore()


def chamfer(points):
    """Round sampled corners while leaving both ends exactly at the samples."""
    if len(points) < 3:
        return points
    out = [points[0]]
    for (x, y), (a, b) in zip(points, points[1:]):
        out.extend(((.75*x+.25*a, .75*y+.25*b), (.25*x+.75*a, .25*y+.75*b)))
    out.append(points[-1])
    return out


def profile(points, limit, spacing):
    """Resample by length so a fast pointer and a slow one taper equally."""
    chain = [(*points[0], 0.)]
    travelled = 0.
    end = 0.
    # Emit points at fixed distances, avoiding high-velocity gaps and cusps.
    for (x, y), (u, v) in zip(points, points[1:]):
        dx, dy = u-x, v-y
        length = hypot(dx, dy)
        if length < .01:
            continue
        end = min(limit, travelled + length)
        sample = chain[-1][2] + spacing
        while sample < end:
            f = (sample-travelled)/length
            chain.append((x+dx*f, y+dy*f, sample))
            sample += spacing
        last = (x+dx*(end-travelled)/length, y+dy*(end-travelled)/length, end)
        travelled += length
        if travelled >= limit:
            break
    if end < 2.0:
        return []
    if len(chain) > 1 and end - chain[-1][2] < .5:
        chain.pop()
    chain.append(last)
    out = []
    for i, (x, y, s) in enumerate(chain):
        previous = chain[max(i-1, 0)]
        nxt = chain[min(i+1, len(chain)-1)]
        dx, dy = previous[0]-nxt[0], previous[1]-nxt[1]
        m = max(1e-4, hypot(dx, dy))
        t = s/end
        # Edge fade and the highlight on the side facing the pointer.
        width = (1-t)**.79 * min(1., .36+s/9)
        out.append((x, y, -dy/m, dx/m, width, sin(t*pi), t))
    return out


def ribbon(p, mesh, width, color, alpha, bow=0., inset=0.):
    if alpha < .005:
        return
    left, right = [], []
    for x, y, nx, ny, scale, curve, t in mesh:
        d = bow*curve + inset*scale
        r = width*scale
        left.append(QPointF(x+nx*(d+r), y+ny*(d+r)))
        right.append(QPointF(x+nx*(d-r), y+ny*(d-r)))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(ink(color, alpha))
    p.drawPolygon(QPolygonF(left + right[::-1]))


def arc(p, radius, start, length, color, alpha, width):
    if alpha <= .005:
        return
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(pen(color, alpha, width))
    p.drawArc(QRectF(-radius, -radius, 2*radius, 2*radius),
              round(start*16), round(length*16))


def click(p, opts, button, progress, alpha, reduced):
    color = (opts.Color0, opts.Color1, opts.Color2)[button]
    gain = opts.ClickGlow*.01
    w = opts.Stroke / 25
    if reduced:
        arc(p, opts.ClickSize*.62, 0, 360, INK, alpha*.83, w+1.3)
        arc(p, opts.ClickSize*.62, 0, 360, color, alpha, w)
        return
    t = progress
    distance = 1 - (1-t)**3.4
    radius = 7 + opts.ClickSize*distance
    alpha *= (1-t)**1.18 * min(1, .46+t*19)
    if button == 0:       # Left: a clean expanding ring with a chasing glint.
        segments, span, spin, offset = 1, 334, 126, 41
    elif button == 1:     # Right: the reflection runs against two split arcs.
        segments, span, spin, offset = 2, 138, -95, 18
        radius *= 1.08
    else:                 # Middle: four short retaining clips and an inner iris.
        segments, span, spin, offset = 4, 61, 65, -30
        radius *= .92
    disc(p, 0, 0, radius+18, color, .22*alpha*gain*(1-t))
    disc(p, 0, 0, 9+15*distance, RUBY, .52*alpha*gain*(1-distance))
    for i in range(segments):
        start = offset + spin*distance + i*360/segments
        arc(p, radius, start, span, SCARLET, alpha*.12*gain, w+17)
        arc(p, radius, start, span, RUBY, alpha*.23*gain, w+9)
        arc(p, radius, start, span, color, alpha*.38*gain, w+4)
        arc(p, radius, start, span, INK, alpha*.86, w+2)
        arc(p, radius, start, span, color, alpha*1.4, w+.46)
        arc(p, radius-.22, start+2, min(span*.6, 45), '#ffadbf', alpha*.85, .95)
        if i == 0 or button == 1:
            x, y = radius*cos(radians(start)), -radius*sin(radians(start))
            glint(p, x, y, 90-start, 2.35, alpha*gain)
    if button == 1:
        for deg in (0, 180):
            arc(p, radius*.78, 75+deg+92*distance, 108, '#ff7899', alpha, w*.68)
    elif button == 2:
        arc(p, radius*.63, 0, 360, color, alpha*.88, w*.79)
    else:
        arc(p, radius*.84, 105-120*distance, 96, '#ff95a9', alpha*.56, .9)


class Light:
    """Every position here is discarded on expiry or suspension."""
    def __init__(self, options, reduced):
        self.options = options
        self.reduced = reduced or options.ReduceMotion
        self.clear()

    def clear(self):
        self.trace = deque(maxlen=72)
        self.rings = deque(maxlen=6)
        self.radius = max(162, self.options.TrailLength+31)
        self.heading = (1., 0.)
        self.drag = False
        self.last_motion = 0.
        self.pace = 0.

    def add(self, now, x, y, buttons, pressed):
        o = self.options
        if o.ClickEnabled and o.ClickOpacity:
            # X11 button order is left, middle, right. The preference palette
            # and the visual variants use left, right, middle instead.
            for i, mask in enumerate((1, 4, 2)):
                if pressed & mask:
                    self.rings.append((now, x, y, i))
        if self.rings:
            # Retire a distant click for good before it exits the small overlay.
            # Otherwise it could flash back when the newer stroke fades out.
            self.rings = deque((ring for ring in self.rings if
                max(abs(x-ring[1]), abs(y-ring[2])) < self.radius), maxlen=6)
        self.drag = bool(buttons)
        if self.reduced or not o.TrailEnabled or not o.TrailOpacity:
            return
        if o.DragOnly and not self.drag:
            return
        if self.trace:
            t, last_x, last_y = self.trace[-1]
            dx, dy = x-last_x, y-last_y
            d = hypot(dx, dy)
            if d < 1.0:
                return
            if d > max(440, 2.2*o.TrailLength) or now-t > o.TrailLife*.001:
                self.trace.clear()  # A warp is a new stroke, never a screen-wide line.
            else:
                px, py = self.heading
                blend = min(.95, .42 + d*.032)
                if dx*px+dy*py < 0:
                    blend = 1
                a = (1-blend)*px + blend*dx/d
                b = (1-blend)*py + blend*dy/d
                norm = max(.001, hypot(a, b))
                self.heading = (a/norm, b/norm)
                self.pace = .56*self.pace+.44*min(1, d/max(.004, now-t)/850)
        self.last_motion = now
        self.trace.append((now, x, y))

    def prune(self, now):
        o = self.options
        while self.rings and now-self.rings[0][0] >= self.click_life:
            self.rings.popleft()
        while self.trace and now-self.trace[0][0] >= o.TrailLife*.001:
            self.trace.popleft()
        if not self.trace:
            self.pace = 0.
        return bool(self.trace or self.rings)

    @property
    def click_life(self):
        return .135 if self.reduced else .001*self.options.ClickLife

    def draw(self, p, now, center=None):
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        o = self.options
        strength = o.Intensity/100
        for when, x, y, button in self.rings:
            factor = 1.
            if center:
                room = self.radius - max(abs(x-center[0]), abs(y-center[1]))
                factor = min(1., max(0., (room-12)/(o.ClickSize+25)))
            p.save()
            p.translate(x, y)
            click(p, o, button, max(0., min(1., (now-when)/self.click_life)),
                  strength*o.ClickOpacity*.01*factor, self.reduced)
            p.restore()
        if not self.trace:
            return
        rest = min(1., max(0., (now-self.last_motion)/(o.TrailLife*.001)))
        alpha = strength * o.TrailOpacity*.01 * (1-rest)**1.5
        bloom = o.TrailGlow*.01
        dx, dy = self.heading
        tail = [(x, y) for _, x, y in reversed(self.trace)]
        x, y = tail[0]
        drag = self.drag and o.DragFeedback
        mesh = profile(chamfer(tail), o.TrailLength*(1-rest**1.1), o.Spacing)
        w = o.TrailWidth/20 * (.82+.36*self.pace) * (1.24 if drag else 1.)
        if mesh:
            # The broader, diffuse layers need fewer points than the core.
            halo = mesh
            if len(mesh) > 20 and o.Spacing <= 6:
                halo = mesh[:2] + mesh[2:-1:2] + mesh[-1:]
            for width, gain in ((14,.05),(10,.075),(7,.12),(4.6,.18),(3,.25)):
                ribbon(p, halo, w*width, RUBY, alpha*bloom*gain)
            ribbon(p, mesh, w+1.25, INK, .78*alpha)
            ribbon(p, mesh, w+.39, RUBY, 1.18*alpha)
            ribbon(p, mesh, w*.70, o.TrailColor, 1.2*alpha)
            ribbon(p, mesh, w*.34, '#fff0dc', .92*alpha, inset=-.13)
            if self.pace > .15:
                space = w*(3.2+1.4*self.pace)
                ribbon(p, mesh, .84, SCARLET, alpha*self.pace*.89, space)
                ribbon(p, mesh, .42, '#ff8f9e', alpha*self.pace*.79, space)
                if drag:
                    ribbon(p, mesh, 1.28, RUBY, .88*alpha, -space)
                    ribbon(p, mesh, .60, '#ffbcc3', .87*alpha, -space)
        glow_x = x-dx*(5+3*self.pace)*(1-rest)
        glow_y = y-dy*(5+3*self.pace)*(1-rest)
        angle = degrees(atan2(dy, dx))
        disc(p, glow_x, glow_y, (19+8*self.pace)*max(.84,w**.4),
             RUBY, alpha*bloom*.78)
        if mesh:
            glint(p, glow_x, glow_y, angle, 2.6+.5*self.pace, alpha*bloom)
        if drag:
            p.save()
            p.translate(x, y)
            for a in (130, 190):
                arc(p, 16., a-angle, 40, INK, alpha, 3.6)
                arc(p, 16., a-angle, 40, RUBY, alpha, 2.1)
                arc(p, 16., a-angle, 15, '#ffd4dc', alpha, 1.1)
            p.restore()
