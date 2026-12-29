# SPDX-License-Identifier: GPL-3.0-or-later
"""Private XCB client for the X11 compositor, window state and pointer only."""
import struct

import xcffib
from xcffib import shape, xfixes, xinput, xproto


class Display(xcffib.Connection):
    def __init__(self):
        super().__init__()
        self.root = self.get_setup().roots[self.pref_screen].root
        self.cm = self.atom('_NET_WM_CM_S%d' % self.pref_screen)
        self.focus = self.atom('_NET_ACTIVE_WINDOW')
        self.state = self.atom('_NET_WM_STATE')
        self.fullscreen = self.atom('_NET_WM_STATE_FULLSCREEN')
        self.target = 0
        self.listening = False
        self.shapes = self(shape.key)
        version = self.shapes.QueryVersion().reply()
        if (version.major_version, version.minor_version) < (1, 1):
            raise RuntimeError('X Shape input regions are unavailable')
        self.xi = self(xinput.key)
        version = self.xi.XIQueryVersion(2, 1).reply()
        if (version.major_version, version.minor_version) < (2, 1):
            raise RuntimeError('XInput 2.1 is required')
        self.input_code = self.core.QueryExtension(15, b'XInputExtension').reply().major_opcode
        self.fix = self(xfixes.key)
        self.fix.QueryVersion(5, 0).reply()
        self.selection_code = self.core.QueryExtension(6, b'XFIXES').reply().first_event
        s = xfixes.SelectionEventMask
        self.fix.SelectSelectionInput(self.root, self.cm, s.SetSelectionOwner |
            s.SelectionClientClose | s.SelectionWindowDestroy, is_checked=True).check()
        self.watch(self.root, True)
        self.flush()

    def atom(self, name):
        return self.core.InternAtom(False, len(name), name.encode('ascii')).reply().atom

    def transparent(self, window):
        # Qt also sets WindowTransparentForInput. Require an empty native input
        # region before mapping, including after a native surface recreation.
        self.shapes.Rectangles(shape.SO.Set, shape.SK.Input, 0, window, 0, 0,
                               0, [], is_checked=True).check()
        rectangles = self.shapes.GetRectangles(window, shape.SK.Input).reply()
        if len(rectangles.rectangles):
            raise RuntimeError('X11 rejected the input-transparent region')

    def read_values(self, window, atom):
        reply = self.core.GetProperty(False, window, atom, 0, 0, 128).reply()
        if reply.format != 32 or not reply.value_len:
            return ()
        return struct.unpack('=%dI' % reply.value_len, reply.value.buf())

    def watch(self, window, enabled):
        if window:
            self.core.ChangeWindowAttributes(window, xproto.CW.EventMask,
                [xproto.EventMask.PropertyChange if enabled else 0], is_checked=True).check()

    def condition(self):
        if not self.core.GetSelectionOwner(self.cm).reply().owner:
            return 'no-compositor'
        active = self.read_values(self.root, self.focus)
        if not active:
            return 'unknown-focus'
        window = active[0]
        if self.target != window:
            try:
                self.watch(self.target, False)
            except xproto.WindowError:
                pass  # A normal close can race the root property notification.
            self.target = 0
            try:
                self.watch(window, True)
            except xproto.WindowError:
                return 'unknown-focus'
            self.target = window
        try:
            if window and self.fullscreen in self.read_values(window, self.state):
                return 'fullscreen'
        except xproto.WindowError:
            return 'unknown-focus'
        return 'ready'

    def listen(self, enabled):
        if enabled == self.listening:
            return
        m = xinput.XIEventMask
        flags = (m.RawMotion | m.RawButtonPress | m.RawButtonRelease) if enabled else 0
        # Passive root notifications. Never select keyboard events, intercept
        # events on client windows, change a pointer mapping or grab a device.
        mask = xinput.EventMask.synthetic(xinput.Device.AllMaster, 1, [flags])
        self.xi.XISelectEvents(self.root, 1, [mask], is_checked=True).check()
        self.listening = enabled

    def position(self):
        point = self.core.QueryPointer(self.root).reply()
        if point.same_screen:
            return (point.root_x, point.root_y, (point.mask >> 8) & 7)
        return None

    def drain(self):
        """Coalesce motion. Keep just an ephemeral three-button edge bitset.

        The fixed 32-byte X11 event prefix suffices. Avoid unpacking or retaining
        variable-length tablet axes. The local xcffib poll wrapper does not free
        its native event buffers, so take explicit ownership with libxcb here.
        """
        moved = state_changed = False
        presses = 0
        for _ in range(512):
            event = xcffib.lib.xcb_poll_for_event(self._conn)
            if event == xcffib.ffi.NULL:
                if self.has_error():
                    raise RuntimeError('X11 connection closed')
                return moved, presses, state_changed, False
            try:
                kind = event.response_type
                buf = xcffib.ffi.buffer(event, 32)
                if kind == 35 and self.listening:  # XI2 generic event header
                    opcode, action, detail = struct.unpack_from('=xB6xH6xI', buf)
                    if opcode == self.input_code:
                        if action == 17:  # XI_RawMotion
                            moved = True
                        elif action in (15, 16) and 1 <= detail <= 3:
                            moved = True
                            if action == 15:
                                presses |= 1 << (detail - 1)
                elif kind == 28:  # PropertyNotify
                    window, atom = struct.unpack_from('=II', buf, 4)
                    if (window, atom) in ((self.root, self.focus), (self.target, self.state)):
                        state_changed = True
                elif kind == self.selection_code or kind == 0:
                    state_changed = True
            finally:
                xcffib.lib.free(event)
        return moved, presses, state_changed, True
