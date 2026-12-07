#!/usr/bin/python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright 2026 yuri-schmaltz
"""Check the documentation: internal links, documented CLI options and the
paths listed in the structure table of CONTRIBUTING.md."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'src'))

from cannelia_capture.cli import build_arg_parser  # noqa: E402


def markdown_files():
    return sorted(p for p in ROOT.rglob('*.md') if '.git' not in p.parts)


def check_links():
    problems = []
    for md in markdown_files():
        for target in re.findall(r'\]\(([^)#][^)]*)\)', md.read_text(encoding='utf-8')):
            if target.startswith(('http://', 'https://', 'mailto:')):
                continue
            if not (md.parent / target).exists():
                problems.append(f'{md.relative_to(ROOT)}: link quebrado -> {target}')
    return problems


def check_cli_options():
    parser = build_arg_parser()
    known = {option for action in parser._actions for option in action.option_strings}
    documented = (ROOT / 'docs/CLI.md').read_text(encoding='utf-8')
    mentioned = set(re.findall(r'--[a-z][a-z-]+', documented))
    return [f'docs/CLI.md: opção que não existe no parser -> {option}'
            for option in sorted(mentioned - known)]


def check_structure_table():
    problems = []
    text = (ROOT / 'CONTRIBUTING.md').read_text(encoding='utf-8')
    for path in re.findall(r'^\| `([^`]+)` \|', text, re.M):
        if not (ROOT / path).exists():
            problems.append(f'CONTRIBUTING.md: caminho inexistente -> {path}')
    return problems


def main():
    problems = check_links() + check_cli_options() + check_structure_table()
    if problems:
        print('\n'.join(problems))
        print(f'FAIL: {len(problems)} problema(s) na documentação')
        return 1
    print(f'OK: {len(markdown_files())} arquivos .md sem links quebrados, '
          'opções documentadas conferidas, estrutura conferida')
    return 0


if __name__ == '__main__':
    sys.exit(main())
