# SPDX-License-Identifier: GPL-2.0-or-later
# Cannelia Capture modifications (C) 2026 yuri-schmaltz; modified 2026-10-28.
# Derived components: Linux Mint / Cinnamon contributors. See NOTICE.md.
class Backend:
    """Backends deliver results via on_done(result) rather than returning
    them, so DBus-backed implementations can run without blocking the UI."""

    def screenshot(self, include_pointer, on_done, copy_to_clipboard=False):
        on_done(None)

    def screenshot_window(self, include_pointer, include_shadow, on_done, copy_to_clipboard=False):
        on_done(None)

    def screenshot_window_by_id(self, window_id, include_pointer, include_shadow, on_done, copy_to_clipboard=False):
        on_done(None)

    def screenshot_area(self, x, y, w, h, include_pointer, on_done, copy_to_clipboard=False):
        on_done(None)

    def select_area(self, on_done):
        on_done(None)

    def select_window(self, on_done):
        on_done(None)

    def capture_file(self, mode, path, include_pointer, include_shadow, on_done,
                     copy_to_clipboard=False, area_rect=None, window_id=None):
        on_done(None)

    def handles_clipboard(self):
        return False

    def supports_screen(self):
        return False
