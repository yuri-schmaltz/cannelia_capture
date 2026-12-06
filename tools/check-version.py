#!/usr/bin/python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright 2026 yuri-schmaltz
"""Fail when the product version is not consistent across the tracked files."""
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parent.parent
VERSION = runpy.run_path(str(ROOT / 'src/cannelia_capture/branding.py'))['VERSION']

EXPECTATIONS = [
    ('CHANGELOG.md', [f'## {VERSION}']),
    ('README.md', [f'# Cannelia Capture {VERSION}', f'cannelia-capture_{VERSION}_all.deb']),
    ('NOTICE.md', [f'Cannelia Capture {VERSION}']),
    ('src/cannelia_capture/po/pt_BR.po', [f'Project-Id-Version: Cannelia Capture {VERSION}']),
]


def main():
    problems = []
    for name, needles in EXPECTATIONS:
        path = ROOT / name
        if not path.is_file():
            problems.append(f'{name}: file is missing')
            continue
        text = path.read_text(encoding='utf-8')
        for needle in needles:
            if needle not in text:
                problems.append(f'{name}: expected to find "{needle}"')
    if problems:
        print('\n'.join(problems))
        print(f'FAIL: version {VERSION} is not consistent')
        return 1
    print(f'OK: version {VERSION} is consistent across {len(EXPECTATIONS)} files')
    return 0


if __name__ == '__main__':
    sys.exit(main())
