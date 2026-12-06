#!/usr/bin/python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright 2026 yuri-schmaltz
"""Fail when a translatable string is missing from a catalog; optionally write a POT template."""
import argparse
import ast
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'src/cannelia_capture'
CATALOGS = sorted((SOURCE / 'po').glob('*.po'))


def code_strings():
    found = {}
    for path in sorted(SOURCE.rglob('*.py')):
        tree = ast.parse(path.read_text(encoding='utf-8'), filename=str(path))
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id == '_' and node.args
                    and isinstance(node.args[0], ast.Constant)
                    and isinstance(node.args[0].value, str)):
                found.setdefault(node.args[0].value, []).append(f'{path.relative_to(ROOT)}:{node.lineno}')
    return found


def ui_strings():
    found = {}
    for path in sorted(SOURCE.rglob('*.ui')):
        for element in ET.parse(path).iter():
            if element.get('translatable') == 'yes' and (element.text or '').strip():
                found.setdefault(element.text, []).append(str(path.relative_to(ROOT)))
    return found


def _unquote(text):
    text = text.strip()
    if len(text) >= 2 and text.startswith('"') and text.endswith('"'):
        return (text[1:-1].replace('\\n', '\n').replace('\\t', '\t')
                .replace('\\"', '"').replace('\\\\', '\\'))
    return ''


def catalog_entries(path):
    """Map msgid -> msgstr for a catalog; plural forms are not used by this app."""
    entries = {}
    state, msgid, msgstr = None, None, []
    for raw in path.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        if line.startswith('msgid_plural') or line.startswith('msgstr['):
            state = None
        elif line.startswith('msgid '):
            if state == 'msgstr' and msgid is not None:
                entries[''.join(msgid)] = ''.join(msgstr)
            state, msgid, msgstr = 'msgid', [_unquote(line[6:])], []
        elif line.startswith('msgstr '):
            state, msgstr = 'msgstr', [_unquote(line[7:])]
        elif line.startswith('"'):
            if state == 'msgid':
                msgid.append(_unquote(line))
            elif state == 'msgstr':
                msgstr.append(_unquote(line))
    if state == 'msgstr' and msgid is not None:
        entries[''.join(msgid)] = ''.join(msgstr)
    return entries


def _escape(text):
    return text.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\t', '\\t')


def write_pot(path, strings):
    lines = ['# Translation template for Cannelia Capture.',
             '# SPDX-License-Identifier: GPL-2.0-or-later',
             'msgid ""', 'msgstr ""',
             '"Project-Id-Version: Cannelia Capture\\n"',
             '"MIME-Version: 1.0\\n"',
             '"Content-Type: text/plain; charset=UTF-8\\n"',
             '"Content-Transfer-Encoding: 8bit\\n"',
             '']
    for text in sorted(strings):
        for reference in strings[text]:
            lines.append(f'#: {reference}')
        lines.append(f'msgid "{_escape(text)}"')
        lines.append('msgstr ""')
        lines.append('')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('\n'.join(lines), encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pot', type=Path, help='Write a POT template with the extracted strings')
    args = parser.parse_args()

    strings = {}
    for found in (code_strings(), ui_strings()):
        for text, places in found.items():
            strings.setdefault(text, []).extend(places)

    if args.pot:
        write_pot(args.pot, strings)
        print(f'Wrote {args.pot} with {len(strings)} strings')

    if not CATALOGS:
        print('No catalogs found in', SOURCE / 'po')
        return 1

    failures = 0
    for catalog in CATALOGS:
        entries = catalog_entries(catalog)
        missing = sorted(text for text in strings if text not in entries)
        empty = sorted(text for text in strings if text in entries and not entries[text])
        unused = sorted(text for text in entries if text and text not in strings)
        for text in missing:
            print(f'{catalog.name}: missing entry for "{text}" ({", ".join(strings[text])})')
        for text in empty:
            print(f'{catalog.name}: empty translation for "{text}"')
        failures += len(missing) + len(empty)
        if unused:
            print(f'{catalog.name}: {len(unused)} entries are not used by the code (warning)')
    if failures:
        print(f'FAIL: {failures} translation problem(s)')
        return 1
    print(f'OK: {len(strings)} translatable strings covered by {len(CATALOGS)} catalog(s)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
