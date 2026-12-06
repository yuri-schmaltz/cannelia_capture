# SPDX-License-Identifier: GPL-2.0-or-later
# Cannelia Capture modifications (C) 2026 yuri-schmaltz; modified 2026-10-28.
# Derived components: Linux Mint / Cinnamon contributors. See NOTICE.md.
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gdk, GLib

from .base import Backend


def _grab_root(x=0, y=0, w=None, h=None):
    display = Gdk.Display.get_default()
    if display is None or display.__gtype__.name != 'GdkX11Display':
        return None
    root = display.get_default_screen().get_root_window()
    if root is None:
        return None
    if w is None:
        w = root.get_width()
    if h is None:
        h = root.get_height()
    return Gdk.pixbuf_get_from_window(root, x, y, w, h)


def _deliver(on_done, result):
    def cb():
        on_done(result)
        return GLib.SOURCE_REMOVE
    GLib.idle_add(cb)


class X11Backend(Backend):
    """Fallback backend used when the cinnamon screenshot DBus service is
    unowned. Supports full-screen and arbitrary-rect capture (used for
    per-monitor grabs); window capture and the interactive area selector
    require the cinnamon service. include_pointer is ignored — the X11
    grab path does not overlay the cursor. Results are delivered on the
    main loop's next idle iteration so the call shape matches the async
    DBus-backed implementation. Every unsupported or failed call records
    last_error so the caller reports the real reason instead of a generic
    capture failure."""

    def __init__(self):
        self.last_error = None
        self.last_cancelled = False

    def handles_clipboard(self):
        return False

    def supports_screen(self):
        """The X11 grab path needs a real X11 display; Wayland has no root window."""
        display = Gdk.Display.get_default()
        return display is not None and display.__gtype__.name == 'GdkX11Display'

    def _unsupported(self, on_done, message):
        self.last_error = message
        self.last_cancelled = False
        _deliver(on_done, None)

    def _grab(self, on_done, *args):
        self.last_error = None
        self.last_cancelled = False
        pixbuf = _grab_root(*args)
        if pixbuf is None:
            self.last_error = _('The X11 fallback could not read the screen. Check that the session is X11.')
        _deliver(on_done, pixbuf)

    def screenshot(self, include_pointer, on_done, copy_to_clipboard=False):
        self._grab(on_done)

    def screenshot_area(self, x, y, w, h, include_pointer, on_done, copy_to_clipboard=False):
        self._grab(on_done, x, y, w, h)

    def screenshot_window(self, include_pointer, include_shadow, on_done, copy_to_clipboard=False):
        self._unsupported(on_done, _('Capturing a window requires the Cinnamon screenshot service.'))

    def screenshot_window_by_id(self, window_id, include_pointer, include_shadow, on_done, copy_to_clipboard=False):
        self._unsupported(on_done, _('Picking a window requires the Cinnamon screenshot service.'))

    def capture_file(self, mode, path, include_pointer, include_shadow, on_done,
                     copy_to_clipboard=False, area_rect=None, window_id=None):
        self._unsupported(on_done, _('Saving through the compositor requires the Cinnamon screenshot service.'))

    def select_area(self, on_done):
        self._unsupported(on_done, _('Selecting a region requires the Cinnamon screenshot service.'))

    def select_window(self, on_done):
        self._unsupported(on_done, _('Picking a window requires the Cinnamon screenshot service.'))
