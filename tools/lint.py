#!/usr/bin/python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright 2026 yuri-schmaltz
"""Run pyflakes over the tracked Python sources.

The application installs gettext's `_` into builtins at startup, so pyflakes
cannot see it; that single undefined-name message is ignored instead of being
silenced in every module.
"""
from pathlib import Path
import sys

from pyflakes import api, reporter
from pyflakes.messages import UndefinedName

ROOT = Path(__file__).resolve().parent.parent
TARGETS = ['src', 'tests', 'tools', 'run-screenshot.py', 'install-screenshot.py']


class Reporter(reporter.Reporter):
    def __init__(self, *args):
        super().__init__(*args)
        self.warnings = 0

    def flake(self, message):
        if isinstance(message, UndefinedName) and message.message_args == ('_',):
            return
        self.warnings += 1
        super().flake(message)

    def syntaxError(self, filename, msg, lineno, offset, text):
        self.warnings += 1
        super().syntaxError(filename, msg, lineno, offset, text)

    def unexpectedError(self, filename, msg):
        self.warnings += 1
        super().unexpectedError(filename, msg)


def main():
    paths = [str(ROOT / target) for target in TARGETS if (ROOT / target).exists()]
    if not paths:
        print('No Python sources found')
        return 1
    report = Reporter(sys.stdout, sys.stderr)
    api.checkRecursive(paths, report)
    if report.warnings:
        print(f'FAIL: {report.warnings} pyflakes warning(s)')
        return 1
    print(f'OK: pyflakes found no problems in {len(paths)} target(s)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
