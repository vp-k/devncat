#!/usr/bin/env python3
"""Keep the root CLAUDE.md from growing back into release notes.

Usage:
  python scripts/check-claude-md.py            check the working copy
  python scripts/check-claude-md.py --staged   check the copy staged for commit (the pre-commit hook)
  python scripts/check-claude-md.py PATH       check another file

Limits, the same ones the "Plugins" section states:
  - the whole file is at most MAX_BYTES bytes of UTF-8;
  - each plugin entry (a "###" heading under "## Plugins") has at most MAX_LINES description
    lines: non-blank lines, not counting the "Key command(s)" line and the CHANGELOG pointer;
  - each line in the Plugins section is at most MAX_CHARS characters.

Line endings are normalised to LF first, so a CRLF working copy measures the same as the commit.
Exit codes: 0 pass, 1 a limit is exceeded, 2 the file or the section cannot be read.
Standard library only.
"""
import argparse
import subprocess
import sys
from pathlib import Path

MAX_BYTES = 20_000
MAX_LINES = 5
MAX_CHARS = 300
NOT_DESCRIPTION = ('Key command', '릴리스 기록:')
ROOT = Path(__file__).resolve().parent.parent
FIX = '변경 내역은 plugins/<플러그인>/CHANGELOG.md에 쓰고, CLAUDE.md에는 요약만 둔다.'


def read(args):
    if args.staged:
        shown = subprocess.run(['git', '-C', str(ROOT), 'show', ':CLAUDE.md'], capture_output=True, check=False)
        if shown.returncode != 0:
            raise OSError(shown.stderr.decode('utf-8', 'replace').strip() or 'git show failed')
        data = shown.stdout
    else:
        data = Path(args.path).read_bytes()
    return data.decode('utf-8').replace('\r\n', '\n')


def check(text):
    problems = []
    size = len(text.encode('utf-8'))
    if size > MAX_BYTES:
        problems.append(f'파일 크기 {size:,}바이트가 상한 {MAX_BYTES:,}바이트를 넘습니다.')
    lines = text.split('\n')
    try:
        start = lines.index('## Plugins')
    except ValueError:
        return None, size
    end = next((n for n in range(start + 1, len(lines)) if lines[n].startswith('## ')), len(lines))
    entry, counts = None, {}
    for number in range(start + 1, end):
        line = lines[number]
        if len(line) > MAX_CHARS:
            problems.append(f'{number + 1}번째 줄이 {len(line)}자입니다. 상한은 {MAX_CHARS}자입니다.')
        if line.startswith('### '):
            entry = line[4:].strip()
            counts[entry] = 0
        elif entry and line.strip() and not line.startswith(NOT_DESCRIPTION):
            counts[entry] += 1
    for name, count in counts.items():
        if count > MAX_LINES:
            problems.append(f'{name} 설명이 {count}줄입니다. 상한은 {MAX_LINES}줄입니다.')
    return problems, size


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors='backslashreplace')
    parser = argparse.ArgumentParser(description='Check the root CLAUDE.md size limits.')
    parser.add_argument('path', nargs='?', default=str(ROOT / 'CLAUDE.md'))
    parser.add_argument('--staged', action='store_true', help='check the copy staged for commit')
    args = parser.parse_args(argv)
    try:
        text = read(args)
    except (OSError, UnicodeDecodeError) as error:
        print(f'CLAUDE.md 검사 실패: 파일을 읽지 못했습니다. {error}', file=sys.stderr)
        return 2
    problems, size = check(text)
    if problems is None:
        print('CLAUDE.md 검사 실패: "## Plugins" 섹션을 찾지 못했습니다.', file=sys.stderr)
        return 2
    if problems:
        print('CLAUDE.md 검사 실패:', file=sys.stderr)
        for problem in problems:
            print(f'  - {problem}', file=sys.stderr)
        print(FIX, file=sys.stderr)
        return 1
    print(f'CLAUDE.md 검사 통과: {size:,} / {MAX_BYTES:,}바이트')
    return 0


if __name__ == '__main__':
    sys.exit(main())
