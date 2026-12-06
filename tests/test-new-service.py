#!/usr/bin/python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Cannelia Capture modifications (C) 2026 yuri-schmaltz; modified 2026-12-06.
# Derived components: Linux Mint / Cinnamon contributors. See NOTICE.md.
"""End-to-end checks against a real D-Bus service implementing the exact
org.cinnamon.Screenshot contract from upstream/org.cinnamon.Screenshot.xml.

This exercises the client's marshalling, async round trips and file handling
against a service built from the upstream interface definition, so a signature
or argument-order drift in this app fails here. It does not replace validation
against a real recent Cinnamon session: the compositor's own behaviour
(window picking, shadows, clipboard ownership) is not covered.
"""
from pathlib import Path
import os
import runpy
import tempfile
import unittest

root = Path(__file__).resolve().parents[1]
runtime_temp = tempfile.TemporaryDirectory()
os.environ['CINNAMON_SCREENSHOT_RUNTIME_BASE'] = runtime_temp.name
runpy.run_path(str(root / 'run-screenshot.py'))['prepare']()

import gi
gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
gi.require_version('GdkPixbuf', '2.0')
from gi.repository import GdkPixbuf, Gio, GLib

from cannelia_capture import application
from cannelia_capture.capture_result import SavedCapture

BUS_NAME = 'org.cinnamon.Screenshot'
OBJECT_PATH = '/org/cinnamon/Screenshot'


def pump(condition, timeout=5.0):
    """Iterate the main context until condition() is true or the timeout expires."""
    context = GLib.MainContext.default()
    deadline = GLib.get_monotonic_time() + int(timeout * 1e6)
    while GLib.get_monotonic_time() < deadline:
        if condition():
            return True
        while context.pending():
            context.iteration(False)
        if condition():
            return True
        GLib.usleep(5000)
    return condition()


class ContractService:
    """Owns org.cinnamon.Screenshot and answers using the upstream interface XML."""

    def __init__(self):
        xml = (root / 'upstream/org.cinnamon.Screenshot.xml').read_text(encoding='utf-8')
        self.node = Gio.DBusNodeInfo.new_for_xml(xml)
        self.connection = Gio.bus_get_sync(Gio.BusType.SESSION, None)
        self.calls = []
        self.fail = False
        self.area = (10, 20, 30, 40)
        self.window_id = 123456789
        self.image = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, False, 8, 8, 8)
        self.image.fill(0x336699ff)
        self._registration = self.connection.register_object(
            OBJECT_PATH, self.node.interfaces[0], self._on_call, None, None)
        self._owner_id = Gio.bus_own_name_on_connection(
            self.connection, BUS_NAME, Gio.BusNameOwnerFlags.REPLACE, None, None)
        self.acquired = pump(self._has_owner)

    def _has_owner(self):
        proxy = Gio.DBusProxy.new_for_bus_sync(
            Gio.BusType.SESSION, Gio.DBusProxyFlags.DO_NOT_LOAD_PROPERTIES, None,
            BUS_NAME, OBJECT_PATH, BUS_NAME, None)
        return proxy.get_name_owner() is not None

    def _on_call(self, _connection, _sender, _path, _interface, method, parameters, invocation):
        values = parameters.unpack()
        self.calls.append((method, values))
        if method == 'SelectArea':
            invocation.return_value(GLib.Variant('(iiii)', self.area))
            return
        if method == 'SelectWindow':
            invocation.return_value(GLib.Variant('(t)', (self.window_id,)))
            return
        if method == 'PickColor':
            invocation.return_value(GLib.Variant('(a{sv})', ({},)))
            return
        filename = values[-2]
        if self.fail:
            invocation.return_value(GLib.Variant('(bs)', (False, filename)))
            return
        self.image.savev(filename, 'png', [], [])
        invocation.return_value(GLib.Variant('(bs)', (True, filename)))

    def reset(self):
        self.calls.clear()
        self.fail = False

    def methods(self):
        return [name for name, _ in self.calls]

    def last(self, method):
        return [values for name, values in self.calls if name == method][-1]


service = None


def setUpModule():
    global service
    service = ContractService()
    if not service.acquired:
        raise RuntimeError('could not own ' + BUS_NAME)


class NewServiceTests(unittest.TestCase):
    def setUp(self):
        service.reset()
        self.app = application.ScreenshotApplication(
            application._build_arg_parser().parse_args([]))
        self.app.quit = lambda: None

    def tearDown(self):
        self.app._capture_lock.release()
        if self.app._capture_timer:
            GLib.source_remove(self.app._capture_timer)
            self.app._capture_timer = 0

    def capture(self, mode, **kwargs):
        results = []
        self.app.capture(mode, kwargs.pop('include_pointer', False),
                         kwargs.pop('include_shadow', False), 0, results.append, **kwargs)
        pump(lambda: bool(results))
        return results[0] if results else None

    def test_service_is_detected_and_reported_as_the_active_backend(self):
        self.assertTrue(self.app.backend.is_available())
        self.assertTrue(self.app.backend.supports_window_selection())
        self.assertTrue(self.app.backend.supports_screen())
        self.assertTrue(self.app.backend.handles_clipboard())
        from cannelia_capture.backends.cinnamon import CinnamonBackend
        self.assertIsInstance(self.app.backend._active(), CinnamonBackend)

    def test_full_screen_capture_round_trip(self):
        pixbuf = self.capture('screen', include_pointer=True)
        self.assertIsNotNone(pixbuf)
        self.assertEqual((pixbuf.get_width(), pixbuf.get_height()), (8, 8))
        self.assertEqual(service.methods(), ['Screenshot'])
        self.assertEqual(service.last('Screenshot'), (True, service.last('Screenshot')[1], False))

    def test_clipboard_flag_is_delegated_to_the_compositor(self):
        pixbuf = self.capture('screen', copy_to_clipboard=True)
        self.assertIsNotNone(pixbuf)
        self.assertTrue(service.last('Screenshot')[2])
        # The modern service owns the clipboard; the client must not copy again.
        self.assertTrue(self.app.backend.handles_clipboard())

    def test_area_selection_then_capture_uses_the_selected_rect(self):
        pixbuf = self.capture('area')
        self.assertIsNotNone(pixbuf)
        self.assertEqual(service.methods(), ['SelectArea', 'ScreenshotArea'])
        self.assertEqual(service.last('ScreenshotArea')[:4], service.area)

    def test_window_picking_then_capture_by_id(self):
        pixbuf = self.capture('select_window')
        self.assertIsNotNone(pixbuf)
        self.assertEqual(service.methods(), ['SelectWindow', 'ScreenshotWindowById'])
        self.assertEqual(service.last('ScreenshotWindowById')[0], service.window_id)

    def test_active_window_capture_passes_shadow_and_pointer(self):
        pixbuf = self.capture('window', include_pointer=True, include_shadow=True)
        self.assertIsNotNone(pixbuf)
        self.assertEqual(service.methods(), ['ScreenshotWindow'])
        self.assertEqual(service.last('ScreenshotWindow')[:2], (True, True))

    def test_direct_file_capture_writes_png_without_client_decode(self):
        with tempfile.TemporaryDirectory() as temp:
            destination = str(Path(temp) / 'direct.png')
            result = self.capture('screen', destination=destination)
            self.assertIsInstance(result, SavedCapture)
            self.assertEqual(result.path, destination)
            self.assertIsNone(result.pixbuf)
            self.assertTrue(Path(destination).is_file())
            self.assertGreater(Path(destination).stat().st_size, 0)

    def test_direct_file_capture_with_clipboard_keeps_compositor_ownership(self):
        with tempfile.TemporaryDirectory() as temp:
            destination = str(Path(temp) / 'clipboard.png')
            result = self.capture('screen', destination=destination, copy_to_clipboard=True)
            self.assertIsInstance(result, SavedCapture)
            self.assertIsNone(result.pixbuf)
            self.assertTrue(service.last('Screenshot')[2])

    def test_service_failure_reports_error_and_removes_reserved_file(self):
        service.fail = True
        with tempfile.TemporaryDirectory() as temp:
            destination = str(Path(temp) / 'failed.png')
            result = self.capture('screen', destination=destination)
            self.assertIsNone(result)
            self.assertFalse(Path(destination).exists())
            self.assertTrue(self.app.backend.error())
            self.assertFalse(self.app.backend.cancelled())

    def test_monitor_mode_captures_the_monitor_rect(self):
        with tempfile.TemporaryDirectory() as temp:
            result = self.capture('monitor', area_rect=(1, 2, 3, 4),
                                  destination=str(Path(temp) / 'monitor.png'))
            self.assertIsInstance(result, SavedCapture)
            self.assertEqual(service.last('ScreenshotArea')[:4], (1, 2, 3, 4))

    def test_every_capture_method_matches_the_upstream_signature(self):
        # GLib rejects a call whose parameters do not match the interface XML, so
        # reaching each method with the expected unpacked tuple proves the client
        # marshals the documented signatures.
        expected = {
            'Screenshot': ('bsb', 3),
            'ScreenshotWindow': ('bbsb', 4),
            'ScreenshotWindowById': ('tbbsb', 5),
            'ScreenshotArea': ('iiiibsb', 7),
        }
        with tempfile.TemporaryDirectory() as temp:
            for mode, kwargs in [('screen', {}), ('window', {}), ('area', {'area_rect': (0, 0, 2, 2)})]:
                service.reset()
                destination = str(Path(temp) / f'{mode}.png')
                self.capture(mode, destination=destination, **kwargs)
                method = service.methods()[0]
                self.assertIn(method, expected)
                self.assertEqual(len(service.last(method)), expected[method][1])
        service.reset()
        self.capture('select_window')
        self.assertEqual(service.methods(), ['SelectWindow', 'ScreenshotWindowById'])


if __name__ == '__main__':
    unittest.main()
