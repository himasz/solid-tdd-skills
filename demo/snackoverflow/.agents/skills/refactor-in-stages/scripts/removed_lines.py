#!/usr/bin/env python3
"""removed_lines.py: which removed lines now exist nowhere?

Part of the refactor-in-stages skill (solid-tdd-skills).

A refactor moves code; it must not drop what the code computes. This lists every line a
change removed that no longer appears anywhere in the project (whitespace ignored), so
each one can be accounted for in the stage review:

  moved and rewritten  -> say where it went and why the result is the same
  dead                 -> say which test or search proves nothing used it
  neither              -> the stage changed behaviour: undo it

Usage (run inside the git repository):
  python3 removed_lines.py              # uncommitted changes (working tree vs HEAD)
  python3 removed_lines.py HEAD~1       # working tree vs one commit back (a committed stage + any edits)
  python3 removed_lines.py HEAD~1 HEAD  # exactly the last commit
  python3 removed_lines.py main         # everything since main

Standard library only, Python 3.8+. Always exits 0: it is a review aid, not a gate.
"""

import os
import re
import subprocess
import sys

SOURCE_EXT = {'.java', '.kt', '.kts', '.scala', '.groovy', '.py', '.js', '.jsx', '.mjs', '.cjs', '.ts', '.tsx',
              '.mts', '.cts', '.cs', '.go', '.rb', '.php', '.swift', '.rs', '.c', '.cc', '.cpp', '.h', '.hpp',
              '.m', '.dart', '.ex', '.exs', '.sql', '.vue', '.svelte'}
TEST_DIR = re.compile(r'(?i)(?:^|[._-])(?:tests?|specs?|__tests__|testing|fixtures?|__mocks__|testdata)(?:$|[._-])')
TEST_FILE = re.compile(r'(?i)(?:^test_.+\.py$|.+_test\.(?:py|go)$|.+\.(?:test|spec)\.[cm]?[jt]sx?$)')
TEST_FILE_CASED = re.compile(r'(?:Test|Tests|Spec|IT)\.(?:java|kt|kts|cs|scala|groovy)$')
TRIVIAL = re.compile(r'''^(?:
      [{}()\[\];,]+                                   # braces and brackets
    | (?:\}\s*)?else(?:\s*\{)?                        # else
    | (?:\}\s*)?(?:try|finally)\s*\{?                 # try / finally
    | (?:import|package|using|from|require|include|\#include|export\s+\*)\b.*
    | @\w+(?:\.\w+)*                                  # annotation without arguments
    | (?://|\#|/\*|\*|\*/|<!--).*                     # comment lines
    | (?:return|break|continue|pass|end);?
    | """|\'\'\'
)$''', re.X)


def git(*args):
    return subprocess.run(['git'] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          universal_newlines=True, encoding='utf-8', errors='replace')


def is_test(path):
    parts = path.split('/')
    name = parts[-1]
    return bool(TEST_FILE.search(name) or TEST_FILE_CASED.search(name) or any(TEST_DIR.search(p) for p in parts[:-1]))


def strip_trailing_comment(line):
    for marker in (' //', '\t//', ' #'):
        pos = line.find(marker)
        if pos > 0:
            before = line[:pos]
            if before.count('"') % 2 == 0 and before.count("'") % 2 == 0:
                return before.rstrip()
    return line


def normalise(line):
    line = strip_trailing_comment(line.strip())
    return re.sub(r'\s+', ' ', line).strip()


def current_lines(target):
    """Every normalised line in the project at TARGET (a commit) or in the working tree (None)."""
    seen = set()
    if target:
        files = git('ls-tree', '-r', '--name-only', target).stdout.splitlines()
    else:
        files = git('ls-files', '--cached', '--others', '--exclude-standard').stdout.splitlines()
    for path in files:
        if os.path.splitext(path)[1].lower() not in SOURCE_EXT:
            continue
        if target:
            text = git('show', '%s:%s' % (target, path)).stdout
        else:
            try:
                with open(path, encoding='utf-8', errors='replace') as fh:
                    text = fh.read()
            except OSError:
                continue
        for raw in text.splitlines():
            n = normalise(raw)
            if n:
                seen.add(n)
    return seen


def removed(base, target):
    args = ['diff', '--no-color', '--unified=0', '--no-renames', base] + ([target] if target else [])
    out = git(*args)
    if out.returncode != 0:
        sys.exit('removed_lines: git diff failed: ' + out.stderr.strip())
    path, old_line = None, 0
    for line in out.stdout.splitlines():
        if line.startswith('--- '):
            name = line[4:]
            path = None if name == '/dev/null' else name[2:] if name.startswith('a/') else name
            continue
        if line.startswith('+++ '):
            continue
        m = re.match(r'@@ -(\d+)(?:,\d+)? \+\d+(?:,\d+)? @@', line)
        if m:
            old_line = int(m.group(1))
            continue
        if line.startswith('-') and path:
            yield path, old_line, line[1:]
            old_line += 1


def main(argv):
    if git('rev-parse', '--is-inside-work-tree').returncode != 0:
        sys.exit('removed_lines: run this inside a git repository')
    base = argv[0] if argv else 'HEAD'
    target = argv[1] if len(argv) > 1 else None
    for rev in [base] + ([target] if target else []):
        if rev.startswith('-') or git('rev-parse', '--verify', '--quiet', rev + '^{commit}').returncode != 0:
            sys.exit('removed_lines: %r is not a commit in this repository' % rev)
    now = current_lines(target)
    openers = sorted(now)
    gone_code, gone_tests, total = {}, {}, 0
    for path, number, text in removed(base, target):
        if os.path.splitext(path)[1].lower() not in SOURCE_EXT:
            continue
        n = normalise(text)
        if not n or TRIVIAL.match(n):
            continue
        total += 1
        if n in now:
            continue
        if n.endswith('{'):               # a header whose body moved onto the same line
            head = n[:-1].rstrip()
            if any(line.startswith(head) for line in openers):
                continue
        bucket = gone_tests if is_test(path) else gone_code
        bucket.setdefault(path, []).append((number, text.strip()))

    what = '%s..%s' % (base, target) if target else '%s..working tree' % base
    print('removed_lines: %s  (%d meaningful lines removed)' % (what, total))
    if not gone_code and not gone_tests:
        print('  Every removed line still exists somewhere: it moved. Nothing to account for.')
        return 0
    if gone_code:
        count = sum(len(v) for v in gone_code.values())
        print('\nCode lines that now exist nowhere (%d). Account for each one:' % count)
        for path in sorted(gone_code):
            print('  %s' % path)
            for number, text in gone_code[path]:
                print('    %5d  %s' % (number, text))
    if gone_tests:
        count = sum(len(v) for v in gone_tests.values())
        print('\nTest lines that now exist nowhere (%d). Locked test values are checked by values_guard;' % count)
        print('the rest should be wiring (fixtures, construction), never assertions:')
        for path in sorted(gone_tests):
            print('  %s' % path)
            for number, text in gone_tests[path]:
                print('    %5d  %s' % (number, text))
    print('\nFor each line say: "moved to X (same result because ...)", or "dead (proved by ...)".')
    print('A line that went nowhere changed behaviour: undo the stage and redo it smaller.')
    return 0


if __name__ == '__main__':
    try:
        code = main(sys.argv[1:])
    except BrokenPipeError:      # output piped into head or less, closed early
        sys.stdout = None
        code = 1
    sys.exit(code)
