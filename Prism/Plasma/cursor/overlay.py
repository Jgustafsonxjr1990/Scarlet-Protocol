# SPDX-License-Identifier: GPL-3.0-or-later
"""Compositor availability, lock safety and the transparent rendering surface."""
import sys
from time import monotonic
from PyQt6.QtCore import QObject, Qt, QTimer, QSocketNotifier, QRect, pyqtSlot
from PyQt6.QtDBus import (QDBusMessage, QDBusServiceWatcher, QDBusPendingCallWatcher,
                          QDBusPendingReply)
from PyQt6.QtGui import QPainter
from PyQt6.QtWidgets import QWidget, QApplication
import xcffib

from display import Display
from illumination import Light
import preferences

LOCK = 'org.freedesktop.ScreenSaver'
LOCK_PATH = '/ScreenSaver'
X_FAILURES = (xcffib.XcffibException, OSError, RuntimeError, ValueError)


class Surface(QWidget):
    def __init__(self, display):
        flags = Qt.WindowType
        super().__init__(None, flags.Tool | flags.FramelessWindowHint |
            flags.WindowTransparentForInput | flags.WindowDoesNotAcceptFocus |
            flags.X11BypassWindowManagerHint | flags.NoDropShadowWindowHint |
            flags.WindowStaysOnTopHint)
        self.display = display
        self.setWindowTitle('Scarlet Protocol Pointer Light')
        for a in ('WA_TranslucentBackground','WA_TransparentForMouseEvents',
                  'WA_ShowWithoutActivating'):
            self.setAttribute(getattr(Qt.WidgetAttribute, a))
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.light = None
        self.presented = 0.
        self.resize(500, 500)
        self.native = int(self.winId())
        QApplication.sync()
        if self.windowHandle().format().alphaBufferSize() < 8:
            raise RuntimeError('Transparent X11 visuals unavailable')
        self.display.transparent(self.native)

    def configure(self, light):
        self.hide()
        self.light = light
        self.last_damage = QRect()
        self.center = (0., 0.)
        self.resize(2 * light.radius, 2 * light.radius)

    def present(self, now):
        # Follow the tip in a bounded square; independently anchored click
        # rings stay at the original screen coordinate throughout a drag.
        frame = self.light.trace or self.light.rings
        if not frame:
            return
        _, x, y, *_ = frame[-1]
        if int(self.winId()) != self.native:
            raise RuntimeError('Overlay X11 surface changed')
        self.presented = now
        self.center = (x, y)
        self.move(round(x-self.width()/2), round(y-self.height()/2))
        # Only upload the area touched by this frame and the preceding one.
        # Coordinates are relative to the moving window's backing store.
        radius = self.light.radius
        outer = 38 + self.light.options.ClickSize
        margin = max(48, round(self.light.options.TrailWidth * 1.1) + 6)
        points = [(a-x+radius, b-y+radius) for _, a, b in self.light.trace]
        damage = QRect()
        if points:
            xs, ys = zip(*points)
            damage = QRect(min(xs)-margin, min(ys)-margin,
                           max(xs)-min(xs)+2*margin+1, max(ys)-min(ys)+2*margin+1)
        for _, a, b, _ in self.light.rings:
            damage = damage.united(QRect(a-x+radius-outer, b-y+radius-outer, outer*2, outer*2))
        damage = damage.intersected(self.rect())
        if not self.isVisible():
            self.show()
            self.raise_()
        self.update(damage.united(self.last_damage))
        self.last_damage = damage

    def paintEvent(self, event):
        p = QPainter(self)
        try:
            p.setCompositionMode(QPainter.CompositionMode.CompositionMode_Source)
            p.fillRect(event.rect(), Qt.GlobalColor.transparent)
            p.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
            p.translate(-self.x(), -self.y())
            if self.light:
                self.light.draw(p, self.presented, self.center)
        finally:
            p.end()


class Engine(QObject):
    def __init__(self, bus):
        super().__init__()
        self.bus = bus
        self.display = Display()
        self.surface = Surface(self.display)
        self.stopped = False
        self.state = 'unknown-lock'
        self.locker_state = 'unknown-lock'
        self.last_lock_reply = 0.
        self.generation = 0
        self.pending = None
        self.motion = False
        self.presses = 0
        self.last_screen_check = 0.
        self.frame = QTimer(self)
        self.frame.setTimerType(Qt.TimerType.PreciseTimer)
        self.frame.setSingleShot(True)
        self.frame.timeout.connect(self.draw)
        self.listener = QSocketNotifier(self.display.get_file_descriptor(),
                                        QSocketNotifier.Type.Read, self)
        self.listener.activated.connect(self.drain)
        self.owner = QDBusServiceWatcher(LOCK, bus,
            QDBusServiceWatcher.WatchModeFlag.WatchForOwnerChange, self)
        self.owner.serviceOwnerChanged.connect(self.owner_changed)
        if not bus.connect(LOCK, LOCK_PATH, LOCK, 'ActiveChanged', self.lock_changed):
            raise RuntimeError('Screen lock notifications unavailable')
        self.watchdog = QTimer(self)
        self.watchdog.timeout.connect(self.check)
        self.watchdog.start(1250)
        self.reload()
        self.check()

    def reload(self):
        self.reset()
        self.options = preferences.read()
        self.light = Light(self.options, preferences.system_still())
        self.surface.configure(self.light)
        self.refresh()

    def reset(self):
        self.frame.stop()
        self.surface.hide()
        self.motion = False
        self.presses = 0
        if hasattr(self, 'light'):
            self.light.clear()

    def stop(self):
        if self.stopped:
            return
        self.stopped = True
        self.state = 'stopped'
        self.reset()
        self.watchdog.stop()
        self.listener.setEnabled(False)
        self.display.disconnect()

    def fail(self):
        if self.stopped:
            return
        print('Pointer light stopped because X11 or the session bus is unavailable.',
              file=sys.stderr)
        self.stop()
        QApplication.exit(1)

    def owner_changed(self, name, old, new):
        if name == LOCK:
            self.suspend('unknown-lock')
            if new:
                QTimer.singleShot(0, self.check)

    @pyqtSlot(bool)
    def lock_changed(self, locked):
        # A signal can close the gate immediately. Only a fresh successful
        # GetActive reply from the current owner can open it again.
        self.suspend('locked' if locked else 'unknown-lock')
        if not locked:
            QTimer.singleShot(0, self.check)

    def suspend(self, reason):
        self.generation += 1
        self.locker_state = reason
        self.last_lock_reply = 0.
        self.refresh()

    def check(self):
        if self.stopped:
            return
        if not self.bus.isConnected():
            self.fail()
            return
        if self.last_lock_reply and monotonic()-self.last_lock_reply > 2.1:
            self.suspend('unknown-lock')
        self.refresh()
        if self.pending is not None:
            return
        msg = QDBusMessage.createMethodCall(LOCK, LOCK_PATH, LOCK, 'GetActive')
        msg.setAutoStartService(False)
        watcher = QDBusPendingCallWatcher(self.bus.asyncCall(msg, 350), self)
        self.pending = watcher
        generation = self.generation

        def finish():
            if self.pending is not watcher:
                return
            self.pending = None
            watcher.deleteLater()
            if self.stopped:
                return
            if generation != self.generation:
                QTimer.singleShot(0, self.check)
                return
            reply = QDBusPendingReply(watcher).reply()
            arguments = reply.arguments()
            self.locker_state = 'unknown-lock'
            if (reply.type() == QDBusMessage.MessageType.ReplyMessage and
                    len(arguments) == 1 and type(arguments[0]) is bool):
                self.locker_state = 'locked' if arguments[0] else ''
                self.last_lock_reply = monotonic()
            else:
                self.last_lock_reply = 0.
            self.refresh()
        watcher.finished.connect(finish)
        if watcher.isFinished():
            QTimer.singleShot(0, finish)

    def refresh(self):
        if self.stopped:
            return
        try:
            reason = self.locker_state
            if not reason and monotonic()-self.last_lock_reply > 2.1:
                reason = 'unknown-lock'
            o = self.options
            if not reason and (not o.Enabled or not o.Intensity or
                    not ((o.TrailEnabled and o.TrailOpacity and not self.light.reduced) or
                         (o.ClickEnabled and o.ClickOpacity))):
                reason = 'disabled'
            if not reason:
                reason = self.display.condition()
            self.last_screen_check = monotonic()
            self.set_state(reason)
        except X_FAILURES:
            self.fail()

    def set_state(self, reason):
        if reason == self.state:
            return
        self.state = reason
        self.reset()
        self.display.listen(reason == 'ready')
        # A checked X request can also collect events into XCB's internal queue.
        QTimer.singleShot(0, self.drain)

    def drain(self):
        if self.stopped:
            return
        try:
            motion, pressed, changed, more = self.display.drain()
            if changed:
                self.refresh()
            trail = (self.options.TrailEnabled and self.options.TrailOpacity and
                     not self.light.reduced)
            if self.state == 'ready' and motion and (trail or pressed):
                self.motion = True
                self.presses |= pressed
                if not self.frame.isActive():
                    self.frame.start(0)
            if more:
                QTimer.singleShot(0, self.drain)
        except X_FAILURES:
            self.fail()

    def draw(self):
        if self.stopped:
            return
        if not self.bus.isConnected():
            self.fail()
            return
        now = monotonic()
        if (now-self.last_screen_check > .090 or
                now-self.last_lock_reply > 2.1 or not self.surface.isVisible()):
            self.refresh()
        if self.state != 'ready':
            return
        try:
            if self.motion:
                self.motion = False
                sample = self.display.position()
                if sample is None:
                    self.reset()
                    return
                self.light.add(now, *sample, self.presses)
                self.presses = 0
            self.drain()
            if self.state != 'ready':
                return
            if self.light.prune(now):
                self.surface.present(now)
                self.frame.start(16 if self.motion or now-self.light.last_motion < .05 else 18)
            else:
                self.surface.hide()
        except X_FAILURES:
            self.fail()
