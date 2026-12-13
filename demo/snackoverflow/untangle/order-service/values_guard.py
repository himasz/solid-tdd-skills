#!/usr/bin/env python3
"""values_guard.py: the values in locked tests must never change.

Part of the write-tests and refactor-in-stages skills (solid-tdd-skills).

A refactor may move a test to another file or class, rename it, or change how it
reaches the code (new class names, new wiring). It may not change what the test
checks. This script remembers each locked test as the bag of values it contains
(numbers, texts, true/false, null) and fails when:

  - a locked test's bag changes (a value was edited, added or removed),
  - a locked test disappears,
  - a value in a helper, fixture or test field disappears,
  - more tests are skipped or disabled than at lock time.

Usage:
  python3 values_guard.py lock  --tests src/test/java --lock untangle/orders/values.lock
  python3 values_guard.py check --lock untangle/orders/values.lock
  python3 values_guard.py show  --tests src/test/java

Languages: Java, Kotlin, Python, JavaScript/TypeScript, C#, Go.
Standard library only, Python 3.8 or newer. Exit codes: 0 ok, 1 values changed, 2 usage error.

It is a tripwire, not a proof: it compares values, not meaning. Swapping two values
inside one test keeps the bag the same, so people still read the diff of test files.
"""

import argparse
import ast
import json
import os
import re
import sys
import textwrap
from collections import Counter
from decimal import Decimal, InvalidOperation

VERSION = 1

EXT_LANG = {
    '.java': 'java', '.kt': 'kotlin', '.kts': 'kotlin', '.py': 'python',
    '.js': 'js', '.jsx': 'js', '.mjs': 'js', '.cjs': 'js',
    '.ts': 'js', '.tsx': 'js', '.mts': 'js', '.cts': 'js',
    '.cs': 'csharp', '.go': 'go',
}
SKIP_DIRS = {'.git', '.hg', '.svn', 'node_modules', 'target', 'build', 'dist', 'out', 'bin', 'obj',
             '__pycache__', '.gradle', '.idea', '.vscode', '.venv', 'venv', '.tox', '.mypy_cache',
             '.pytest_cache', 'coverage', '.next', '.nuxt', 'vendor'}

TEST_DIR = re.compile(r'(?i)(?:^|[._-])(?:tests?|specs?|__tests__|testing|fixtures?|__fixtures__|'
                      r'__mocks__|testdata|test-?utils?)(?:$|[._-])')
TEST_FILE_ANYCASE = re.compile(r'(?i)(?:^test_.+\.py$|.+_test\.py$|^conftest\.py$|.+\.(?:test|spec)\.[cm]?[jt]sx?$)')
TEST_FILE_JVM_CS = re.compile(r'(?:Test|Tests|Spec|IT|TestCase)\.(?:java|kt|kts|cs)$|^Test[A-Z_0-9].*\.(?:java|kt|kts|cs)$')


def is_test_path(relpath):
    """True for files that belong to the test suite (dedicated test folders or test file names)."""
    parts = relpath.replace('\\', '/').split('/')
    name = parts[-1]
    if name.endswith('.go'):
        return name.endswith('_test.go')
    if TEST_FILE_ANYCASE.search(name) or TEST_FILE_JVM_CS.search(name):
        return True
    return any(TEST_DIR.search(p) for p in parts[:-1])


# ---------------------------------------------------------------- value normalisation

def norm_num(text):
    t = text.replace('_', '')
    try:
        if re.match(r'(?i)0[xbo]', t) and not re.match(r'(?i)0x[0-9a-f]*\.', t):
            return str(int(re.sub(r'[lLuUnN]+$', '', t), 0))
        t2 = re.sub(r'[fFdDmMlLuUnN]+$', '', t)
        if re.fullmatch(r'\d+', t2):
            return str(int(t2))
        d = Decimal(t2)
        s = format(d.normalize(), 'f')
        if '.' in s:
            s = s.rstrip('0').rstrip('.')
        return s or '0'
    except (InvalidOperation, ValueError):
        return t


def negate(num):
    if num in ('0', '-0'):
        return '0'
    return num[1:] if num.startswith('-') else '-' + num


def norm_str(s, multi):
    s = s.replace('\r\n', '\n')
    if multi or '\n' in s:
        if s.startswith('\n'):
            s = s[1:]
        s = textwrap.dedent(s)
    return s.replace("\\'", "'").replace('\\"', '"').replace('\\`', '`')


def show_value(v, limit=70):
    kind, _, body = v.partition(':')
    if v == 'null':
        return 'null'
    if kind in ('s', 'c', 'r'):
        text = json.dumps(body, ensure_ascii=False)
        return text if len(text) <= limit else text[:limit - 4] + '..."'
    return body


# ---------------------------------------------------------------- C-like tokenizer

class Tok(object):
    __slots__ = ('kind', 'val', 'line', 'multi')

    def __init__(self, kind, val, line, multi=False):
        self.kind, self.val, self.line, self.multi = kind, val, line, multi


NUM_RE = re.compile(r'''
      0[xX][0-9a-fA-F_]+(?:\.[0-9a-fA-F_]*)?(?:[pP][+-]?\d+)?[lLuUnN]*
    | 0[bB][01_]+[lLuUnN]*
    | 0[oO][0-7_]+[lLuUnN]*
    | (?:\d[\d_]*(?:\.\d[\d_]*)?|\.\d[\d_]*)(?:[eE][+-]?\d[\d_]*)?[fFdDmMlLuUnN]*
''', re.X)

REGEX_PREV_KEYWORDS = {'return', 'typeof', 'instanceof', 'in', 'of', 'new', 'delete', 'void',
                       'throw', 'case', 'do', 'else', 'yield', 'await'}


def _scan_simple(src, i, quote, escapes=True, doubled=False):
    """src[i] is the opening quote. Returns (end, content)."""
    n = len(src)
    j = i + 1
    while j < n:
        c = src[j]
        if escapes and c == '\\':
            j += 2
            continue
        if c == quote:
            if doubled and j + 1 < n and src[j + 1] == quote:
                j += 2
                continue
            return j + 1, src[i + 1:j]
        if c == '\n' and not doubled:
            return j, src[i + 1:j]
        j += 1
    return n, src[i + 1:]


def _skip_braced(src, k, lang):
    """src[k] == '{'. Returns the index after the matching '}', skipping nested strings."""
    n = len(src)
    depth = 0
    j = k
    while j < n:
        c = src[j]
        if c in '"\'`':
            res = _scan_string(src, j, lang)
            if res:
                j = res[0]
                continue
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return j + 1
        j += 1
    return n


def _scan_template(src, i, quote, lang, escapes=True, doubled=False, brace_only=False):
    """String with ${...} (JS, Kotlin) or {...} (C# interpolation) expressions."""
    n = len(src)
    j = i + 1
    while j < n:
        c = src[j]
        if escapes and c == '\\':
            j += 2
            continue
        if c == quote:
            if doubled and j + 1 < n and src[j + 1] == quote:
                j += 2
                continue
            return j + 1, src[i + 1:j]
        if brace_only:
            if c == '{':
                if j + 1 < n and src[j + 1] == '{':
                    j += 2
                    continue
                j = _skip_braced(src, j, lang)
                continue
        elif c == '$' and j + 1 < n and src[j + 1] == '{':
            j = _skip_braced(src, j + 1, lang)
            continue
        j += 1
    return n, src[i + 1:]


def _scan_until(src, i, opener_len, closer):
    end = src.find(closer, i + opener_len)
    if end < 0:
        return len(src), src[i + opener_len:]
    j = end + len(closer)
    while j < len(src) and src[j] == '"' and closer == '"""':
        j += 1
    return j, src[i + opener_len:j - len(closer)]


def _scan_string(src, i, lang):
    """Returns (end, kind, content, multi) if a string or char literal starts at i."""
    c = src[i]
    n = len(src)
    if lang == 'csharp':
        m = re.match(r'(\$*)(@?)(\$*)("+)', src[i:i + 16])
        if m and (m.group(1) or m.group(2) or m.group(3) or c == '"'):
            dollars = len(m.group(1)) + len(m.group(3))
            verbatim = bool(m.group(2))
            quotes = len(m.group(4))
            start = i + m.end() - quotes
            if quotes >= 3:
                closer = '"' * quotes
                end = src.find(closer, start + quotes)
                end = n if end < 0 else end
                return end + quotes, 'str', src[start + quotes:end], True
            if dollars:
                end, body = _scan_template(src, start, '"', lang, escapes=not verbatim,
                                           doubled=verbatim, brace_only=True)
            else:
                end, body = _scan_simple(src, start, '"', escapes=not verbatim, doubled=verbatim)
            return end, 'str', body, verbatim
        if c == "'":
            end, body = _scan_simple(src, i, "'")
            return end, 'chr', body, False
        return None
    if c == '"':
        if src.startswith('"""', i) and lang in ('java', 'kotlin', 'python'):
            end, body = _scan_until(src, i, 3, '"""')
            return end, 'str', body, True
        if lang == 'kotlin':
            end, body = _scan_template(src, i, '"', lang)
        else:
            end, body = _scan_simple(src, i, '"')
        return end, 'str', body, False
    if c == "'":
        end, body = _scan_simple(src, i, "'")
        return end, ('str' if lang == 'js' else 'chr'), body, False
    if c == '`':
        if lang == 'js':
            end, body = _scan_template(src, i, '`', lang)
            return end, 'str', body, '\n' in body
        if lang == 'go':
            end = src.find('`', i + 1)
            end = n if end < 0 else end
            return end + 1, 'str', src[i + 1:end], True
    return None


def _regex_allowed(prev):
    if prev is None:
        return True
    if prev.kind in ('num', 'str', 'chr', 'rx'):
        return False
    if prev.kind == 'id':
        return prev.val in REGEX_PREV_KEYWORDS
    return prev.val not in (')', ']', '}')


def _scan_regex(src, i):
    n = len(src)
    j = i + 1
    in_class = False
    while j < n:
        c = src[j]
        if c == '\n':
            return None
        if c == '\\':
            j += 2
            continue
        if c == '[':
            in_class = True
        elif c == ']':
            in_class = False
        elif c == '/' and not in_class:
            k = j + 1
            while k < n and src[k].isalpha():
                k += 1
            return k, src[i + 1:j] + '/' + src[j + 1:k]
        j += 1
    return None


def tokenize(src, lang):
    toks = []
    i, n, line = 0, len(src), 1
    while i < n:
        c = src[i]
        if c == '\n':
            line += 1
            i += 1
            continue
        if c in ' \t\r\f\v' or c == '\ufeff':     # whitespace, byte order mark
            i += 1
            continue
        if src.startswith('//', i):
            j = src.find('\n', i)
            i = n if j < 0 else j
            continue
        if src.startswith('/*', i):
            if lang == 'kotlin':
                depth, j = 1, i + 2
                while j < n and depth:
                    if src.startswith('/*', j):
                        depth += 1
                        j += 2
                    elif src.startswith('*/', j):
                        depth -= 1
                        j += 2
                    else:
                        j += 1
            else:
                j = src.find('*/', i + 2)
                j = n if j < 0 else j + 2
            line += src.count('\n', i, j)
            i = j
            continue
        if i == 0 and src.startswith('#!'):
            j = src.find('\n')
            i = n if j < 0 else j
            continue
        start_line = line
        if c in '"\'`' or (lang == 'csharp' and c in '$@'):
            res = _scan_string(src, i, lang)
            if res:
                j, kind, body, multi = res
                toks.append(Tok(kind, body, start_line, multi))
                line += src.count('\n', i, j)
                i = j
                continue
        if lang == 'js' and c == '/' and _regex_allowed(toks[-1] if toks else None):
            res = _scan_regex(src, i)
            if res:
                j, body = res
                toks.append(Tok('rx', body, start_line))
                i = j
                continue
        if c.isdigit() or (c == '.' and i + 1 < n and src[i + 1].isdigit() and not (i and src[i - 1] == '.')):
            m = NUM_RE.match(src, i)
            if m and m.end() > i:
                toks.append(Tok('num', m.group(0), start_line))
                i = m.end()
                continue
        if c.isalpha() or c in '_$' or ord(c) >= 0xC0:
            j = i + 1
            while j < n and (src[j].isalnum() or src[j] in '_$' or ord(src[j]) >= 0xC0):
                j += 1
            toks.append(Tok('id', src[i:j], start_line))
            i = j
            continue
        if lang == 'kotlin' and c == '`':
            j = src.find('`', i + 1)
            j = n if j < 0 else j + 1
            toks.append(Tok('id', src[i + 1:j - 1], start_line))
            i = j
            continue
        toks.append(Tok('op', c, start_line))
        i += 1
    return toks


def _match(toks, k, open_ch, close_ch):
    depth = 0
    for j in range(k, len(toks)):
        t = toks[j]
        if t.kind == 'op':
            if t.val == open_ch:
                depth += 1
            elif t.val == close_ch:
                depth -= 1
                if depth == 0:
                    return j
    return len(toks) - 1


def _is_unary_minus(toks, k):
    """toks[k] is '-'. Unary if nothing value-like comes before it."""
    if k == 0:
        return True
    p = toks[k - 1]
    if p.kind in ('num', 'str', 'chr', 'rx'):
        return False
    if p.kind == 'id':
        return p.val in ('return', 'case', 'yield', 'in', 'of', 'throw', 'else', 'await')
    return p.val not in (')', ']', '}')


def _tok_value(toks, k):
    t = toks[k]
    if t.kind == 'num':
        v = norm_num(t.val)
        if k and toks[k - 1].kind == 'op' and toks[k - 1].val == '-' and _is_unary_minus(toks, k - 1):
            v = negate(v)
        return 'n:' + v
    if t.kind == 'str':
        return 's:' + norm_str(t.val, t.multi)
    if t.kind == 'chr':
        return 'c:' + t.val
    if t.kind == 'rx':
        return 'r:' + t.val
    if t.kind == 'id':
        if t.val in ('true', 'false'):
            return 'b:' + t.val
        if t.val in ('null', 'nil', 'undefined'):
            return 'null'
    return None


# ---------------------------------------------------------------- per-language structure

JVM_TEST_ANNOTATIONS = {'Test', 'ParameterizedTest', 'RepeatedTest', 'TestFactory', 'TestTemplate',
                        'Property', 'Example', 'Theory', 'FuzzTest'}
CS_TEST_ATTRIBUTES = {'Fact', 'Theory', 'Test', 'TestCase', 'TestCaseSource', 'TestMethod',
                      'DataTestMethod', 'SkippableFact', 'SkippableTheory', 'Property'}
JS_TEST_FUNCS = {'it', 'test', 'specify', 'fit', 'xit', 'xtest', 'xspecify'}
JS_BLOCK_FUNCS = {'describe', 'context', 'suite', 'fdescribe', 'xdescribe', 'xcontext'}
TYPE_KEYWORDS = {'class', 'interface', 'object', 'record', 'struct', 'enum'}


def _annotation_end(toks, k):
    """toks[k] is '@'. Returns (last name, index after the annotation)."""
    j = k + 1
    name = toks[j].val
    j += 1
    while j + 1 < len(toks) and toks[j].val == '.' and toks[j + 1].kind == 'id':
        name = toks[j + 1].val
        j += 2
    if j < len(toks) and toks[j].kind == 'op' and toks[j].val == '(':
        j = _match(toks, j, '(', ')') + 1
    return name, j


def _find_body_end(toks, j, lang):
    """From the token after a test annotation/attribute, find the end of the method."""
    n = len(toks)
    paren = bracket = 0
    k = j
    while k < n:
        t = toks[k]
        if t.kind == 'op':
            if t.val == '(':
                paren += 1
            elif t.val == ')':
                paren -= 1
            elif t.val == '[':
                bracket += 1
            elif t.val == ']':
                bracket -= 1
            elif paren == 0 and bracket == 0:
                if t.val == '{':
                    return _match(toks, k, '{', '}')
                if t.val == ';':
                    return k
                if t.val == '=' and k + 1 < n and toks[k + 1].val == '>' and lang == 'csharp':
                    m = k + 2
                    while m < n and not (toks[m].kind == 'op' and toks[m].val == ';'):
                        m += 1
                    return min(m, n - 1)
                if t.val == '=' and lang == 'kotlin' and k + 1 < n and toks[k + 1].val not in ('=', '>'):
                    eq_line = t.line
                    m, p, last = k + 1, 0, k
                    while m < n:
                        tm = toks[m]
                        if p == 0 and tm.line > eq_line and m > k + 1:
                            break
                        if tm.kind == 'op' and tm.val in '([':
                            p += 1
                        elif tm.kind == 'op' and tm.val in ')]':
                            p -= 1
                        elif tm.kind == 'op' and tm.val == '{' and p == 0:
                            return _match(toks, m, '{', '}')
                        last = m
                        m += 1
                    return last
        k += 1
    return n - 1


def _decl_name(toks, a, b, lang):
    k = a
    while k <= b:
        t = toks[k]
        if lang in ('java', 'kotlin') and t.kind == 'op' and t.val == '@' and k + 1 <= b and toks[k + 1].kind == 'id':
            k = _annotation_end(toks, k)[1]
            continue
        if lang == 'csharp' and t.kind == 'op' and t.val == '[':
            k = _match(toks, k, '[', ']') + 1
            continue
        if t.kind == 'op' and t.val == '(' and k > a and toks[k - 1].kind == 'id':
            return toks[k - 1].val
        if t.kind == 'op' and t.val == '{':
            break
        k += 1
    return '?'


def _type_spans(toks):
    spans = []
    for k, t in enumerate(toks):
        if t.kind == 'id' and t.val in TYPE_KEYWORDS and k + 1 < len(toks) and toks[k + 1].kind == 'id':
            if k and toks[k - 1].kind == 'op' and toks[k - 1].val in ('.', ':'):
                continue
            paren = 0
            for m in range(k + 2, len(toks)):
                tm = toks[m]
                if tm.kind == 'op' and tm.val == '(':
                    paren += 1
                elif tm.kind == 'op' and tm.val == ')':
                    paren -= 1
                elif tm.kind == 'op' and tm.val == ';' and paren == 0:
                    break
                elif tm.kind == 'id' and paren == 0 and (tm.val in TYPE_KEYWORDS or tm.val in ('fun', 'val', 'var')):
                    break
                elif tm.kind == 'op' and tm.val == '{' and paren == 0:
                    spans.append((m, _match(toks, m, '{', '}'), toks[k + 1].val))
                    break
    return spans


def _js_call(toks, k):
    """toks[k] is it/test/describe... Returns (title index or None, open, close) of the main call."""
    n = len(toks)
    if k and toks[k - 1].kind == 'op' and toks[k - 1].val == '.':
        return None
    if k and toks[k - 1].kind == 'id' and toks[k - 1].val in ('function', 'def', 'fun', 'class'):
        return None
    j = k + 1
    steps = 0
    while j < n and steps < 8:
        t = toks[j]
        if t.kind == 'op' and t.val == '.' and j + 1 < n and toks[j + 1].kind == 'id':
            j += 2
            steps += 1
            continue
        if t.kind == 'str':          # tagged template table: test.each`...`
            j += 1
            steps += 1
            continue
        if t.kind == 'op' and t.val == '(':
            close = _match(toks, j, '(', ')')
            first = toks[j + 1] if j + 1 < close else None
            if first is not None and first.kind == 'str':
                return j + 1, j, close
            if steps == 0:              # it(name, fn) with a variable title: a test, no title to drop
                return None, j, close
            j = close + 1
            steps += 1
            continue
        break
    return None


def _excluded(toks, lang):
    """Indices of string tokens that are names (display names, titles, skip reasons), not values."""
    ex = set()
    n = len(toks)

    def strings_in(a, b):
        for m in range(a, b + 1):
            if toks[m].kind == 'str':
                ex.add(m)

    for k in range(n):
        t = toks[k]
        if lang in ('java', 'kotlin'):
            if t.kind == 'op' and t.val == '@' and k + 1 < n and toks[k + 1].kind == 'id':
                name, end = _annotation_end(toks, k)
                if name in ('DisplayName', 'Tag', 'Tags', 'Description', 'Ignore', 'Issue') \
                        or name.startswith('Disabled') or name.startswith('Enabled'):
                    strings_in(k, end - 1)
        elif lang == 'csharp':
            if t.kind == 'id' and t.val in ('DisplayName', 'Skip', 'Description', 'Reason') \
                    and k + 2 < n and toks[k + 1].val == '=' and toks[k + 2].kind == 'str':
                ex.add(k + 2)
            if t.kind == 'id' and t.val in ('Trait', 'Category', 'Description', 'Ignore') \
                    and k + 1 < n and toks[k + 1].val == '(':
                strings_in(k, _match(toks, k + 1, '(', ')'))
        elif lang == 'js':
            if t.kind == 'id' and (t.val in JS_TEST_FUNCS or t.val in JS_BLOCK_FUNCS):
                res = _js_call(toks, k)
                if res and res[0] is not None:
                    ex.add(res[0])
        elif lang == 'go':
            if t.kind == 'id' and t.val in ('Run', 'Skip', 'Skipf', 'Log', 'Logf') and k and toks[k - 1].val == '.' \
                    and k + 1 < n and toks[k + 1].val == '(':
                close = _match(toks, k + 1, '(', ')')
                if t.val == 'Run':
                    if k + 2 < n and toks[k + 2].kind == 'str':
                        ex.add(k + 2)
                else:
                    strings_in(k, close)
    return ex


def _count_skips(toks, lang):
    count = 0
    n = len(toks)
    for k, t in enumerate(toks):
        if t.kind != 'id':
            continue
        prev = toks[k - 1].val if k else ''
        nxt = toks[k + 1].val if k + 1 < n else ''
        if lang in ('java', 'kotlin'):
            if prev == '@' and (t.val.startswith('Disabled') or t.val == 'Ignore'):
                count += 1
            elif t.val in ('assumeTrue', 'assumeFalse', 'assumingThat', 'abort') and nxt == '(':
                count += 1
        elif lang == 'csharp':
            if t.val == 'Skip' and nxt == '=':
                count += 1
            elif t.val in ('Ignore', 'Explicit') and prev in ('[', ','):
                count += 1
            elif t.val in ('Ignore', 'Inconclusive') and prev == '.' and nxt == '(':
                count += 1
        elif lang == 'js':
            if t.val in ('xit', 'xdescribe', 'xtest', 'xcontext', 'xspecify') and nxt in ('(', '.'):
                count += 1
            elif t.val in ('skip', 'skipIf', 'todo', 'fixme') and prev == '.' and k >= 2 \
                    and (toks[k - 2].val in JS_TEST_FUNCS or toks[k - 2].val in JS_BLOCK_FUNCS):
                count += 1
        elif lang == 'go':
            if t.val in ('Skip', 'Skipf', 'SkipNow') and prev == '.' and nxt == '(':
                count += 1
    return count


def scan_clike(src, lang):
    """Returns (tests, support values, skips). tests = [(name, [values])]."""
    toks = tokenize(src, lang)
    n = len(toks)
    ex = _excluded(toks, lang)
    regions = []          # (start, end, name)

    if lang in ('java', 'kotlin'):
        spans = _type_spans(toks)
        k = 0
        while k < n:
            t = toks[k]
            if t.kind == 'op' and t.val == '@' and k + 1 < n and toks[k + 1].kind == 'id':
                name, after = _annotation_end(toks, k)
                if name in JVM_TEST_ANNOTATIONS:
                    end = _find_body_end(toks, after, lang)
                    owners = [s[2] for s in spans if s[0] < k < s[1]]
                    regions.append((k, end, '.'.join(owners + [_decl_name(toks, k, end, lang)])))
                    k = end + 1
                    continue
            k += 1
    elif lang == 'csharp':
        spans = _type_spans(toks)
        k = 0
        while k < n:
            t = toks[k]
            if t.kind == 'op' and t.val == '[' and k + 1 < n and toks[k + 1].kind == 'id':
                close = _match(toks, k, '[', ']')
                names = set()
                depth = 0
                for m in range(k + 1, close):
                    tm = toks[m]
                    if tm.kind == 'op' and tm.val == '(':
                        depth += 1
                    elif tm.kind == 'op' and tm.val == ')':
                        depth -= 1
                    elif tm.kind == 'id' and depth == 0:
                        nm = tm.val[:-9] if tm.val.endswith('Attribute') else tm.val
                        names.add(nm)
                if names & CS_TEST_ATTRIBUTES:
                    end = _find_body_end(toks, close + 1, lang)
                    owners = [s[2] for s in spans if s[0] < k < s[1]]
                    regions.append((k, end, '.'.join(owners + [_decl_name(toks, k, end, lang)])))
                    k = end + 1
                    continue
                k = close + 1
                continue
            k += 1
    elif lang == 'js':
        blocks = []
        for k, t in enumerate(toks):
            if t.kind == 'id' and t.val in JS_BLOCK_FUNCS:
                res = _js_call(toks, k)
                if res:
                    title = toks[res[0]].val if res[0] is not None else '?'
                    blocks.append((k, res[2], title))
        k = 0
        while k < n:
            t = toks[k]
            if t.kind == 'id' and t.val in JS_TEST_FUNCS:
                res = _js_call(toks, k)
                if res:
                    title = toks[res[0]].val if res[0] is not None else '?'
                    owners = [b[2] for b in blocks if b[0] < k < b[1]]
                    regions.append((k, res[2], ' > '.join(owners + [title])))
                    k = res[2] + 1
                    continue
            k += 1
    elif lang == 'go':
        k = 0
        while k < n - 2:
            t = toks[k]
            if t.kind == 'id' and t.val == 'func':
                j = k + 1
                if toks[j].kind == 'op' and toks[j].val == '(':
                    j = _match(toks, j, '(', ')') + 1
                if j + 1 < n and toks[j].kind == 'id' and re.match(r'(Test|Benchmark|Fuzz|Example)', toks[j].val) \
                        and toks[j + 1].val == '(':
                    params_end = _match(toks, j + 1, '(', ')')
                    m = params_end + 1
                    while m < n and not (toks[m].kind == 'op' and toks[m].val == '{'):
                        m += 1
                    end = _match(toks, m, '{', '}') if m < n else n - 1
                    regions.append((k, end, toks[j].val))
                    k = end + 1
                    continue
            k += 1

    inside = set()
    tests = []
    for start, end, name in regions:
        vals = []
        for m in range(start, end + 1):
            inside.add(m)
            if m in ex:
                continue
            v = _tok_value(toks, m)
            if v is not None:
                vals.append(v)
        tests.append((name, vals))
    support = []
    for m in range(n):
        if m in inside or m in ex:
            continue
        v = _tok_value(toks, m)
        if v is not None:
            support.append(v)
    return tests, support, _count_skips(toks, lang)


# ---------------------------------------------------------------- Python (ast)

PY_SKIP_NAMES = {'skip', 'skipif', 'xfail', 'skipTest', 'skipIf', 'skipUnless', 'expectedFailure',
                 'importorskip'}


def _py_call_name(func):
    if isinstance(func, ast.Attribute):
        return func.attr
    if isinstance(func, ast.Name):
        return func.id
    return ''


def _py_const(value):
    if isinstance(value, bool):
        return 'b:' + ('true' if value else 'false')
    if value is None:
        return 'null'
    if isinstance(value, int):
        return 'n:' + str(value)
    if isinstance(value, float):
        return 'n:' + norm_num(repr(value))
    if isinstance(value, complex):
        return 'n:' + repr(value)
    if isinstance(value, str):
        return 's:' + norm_str(value, False)
    if isinstance(value, bytes):
        return 's:' + value.decode('utf-8', 'replace')
    return None


def _py_values(root, excluded, skip_nodes=()):
    out = []
    stack = [root]
    while stack:
        node = stack.pop()
        if id(node) in skip_nodes:
            continue
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)) \
                and isinstance(node.operand, ast.Constant) and isinstance(node.operand.value, (int, float)) \
                and not isinstance(node.operand.value, bool):
            if id(node.operand) not in excluded:
                v = _py_const(node.operand.value)[2:]
                out.append('n:' + (negate(v) if isinstance(node.op, ast.USub) else v))
            continue
        if isinstance(node, ast.Constant):
            if id(node) not in excluded:
                v = _py_const(node.value)
                if v is not None:
                    out.append(v)
            continue
        stack.extend(ast.iter_child_nodes(node))
    return out


def scan_python(src, path):
    tree = ast.parse(src, filename=path)
    excluded = set()
    skips = 0

    def exclude_all(node):
        for sub in ast.walk(node):
            if isinstance(sub, ast.Constant):
                excluded.add(id(sub))

    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
                    and isinstance(body[0].value.value, str):
                excluded.add(id(body[0].value))
        if isinstance(node, ast.Attribute) and node.attr in PY_SKIP_NAMES:
            skips += 1
        elif isinstance(node, ast.Name) and node.id in PY_SKIP_NAMES:
            skips += 1
        if isinstance(node, ast.Call):
            name = _py_call_name(node.func)
            if name == 'parametrize' and node.args:
                exclude_all(node.args[0])
            if name in ('skip', 'skipTest', 'importorskip', 'fail') and node.args:
                exclude_all(node.args[0])
            if name in ('skipif', 'skipIf', 'skipUnless', 'xfail') and len(node.args) > 1:
                for arg in node.args[1:]:
                    exclude_all(arg)
            if name == 'fixture':
                for kw in node.keywords:
                    if kw.arg in ('name', 'scope'):
                        exclude_all(kw.value)
            for kw in node.keywords:
                if kw.arg in ('ids', 'id', 'reason'):
                    exclude_all(kw.value)

    tests = []

    def visit(body, prefix):
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith('test'):
                tests.append((prefix + node.name, node))
            elif isinstance(node, ast.ClassDef):
                visit(node.body, prefix + node.name + '.')

    visit(tree.body, '')
    test_nodes = {id(node) for _, node in tests}
    result = [(name, _py_values(node, excluded)) for name, node in tests]
    support = _py_values(tree, excluded, test_nodes)
    return result, support, skips


# ---------------------------------------------------------------- scanning a project

class Scan(object):
    def __init__(self):
        self.tests = []        # (file, name, [values])
        self.support = {}      # file -> [values]
        self.skips = 0
        self.files = 0
        self.unsupported = []
        self.errors = []


def iter_files(roots, all_files):
    seen = set()
    for root in roots:
        if os.path.isfile(root):
            candidates = [root]
        elif os.path.isdir(root):
            candidates = []
            for dirpath, dirnames, filenames in os.walk(root):
                dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith('.'))
                for f in sorted(filenames):
                    candidates.append(os.path.join(dirpath, f))
        else:
            raise SystemExit('values_guard: test folder not found: %s' % root)
        for path in candidates:
            rel = os.path.relpath(path).replace(os.sep, '/')
            if rel in seen:
                continue
            seen.add(rel)
            yield rel


def scan_roots(roots, all_files=False):
    scan = Scan()
    for rel in iter_files(roots, all_files):
        ext = os.path.splitext(rel)[1].lower()
        lang = EXT_LANG.get(ext)
        if lang is None:
            if ext in ('.rb', '.php', '.swift', '.scala', '.groovy', '.rs', '.cpp', '.c', '.ex', '.exs', '.dart'):
                scan.unsupported.append(rel)
            continue
        if lang == 'go' and not rel.endswith('_test.go'):
            continue
        if not all_files and not is_test_path(rel):
            continue
        try:
            with open(rel, encoding='utf-8', errors='replace') as fh:
                src = fh.read()
        except OSError as e:
            scan.errors.append('%s: %s' % (rel, e))
            continue
        try:
            if lang == 'python':
                tests, support, skips = scan_python(src, rel)
            else:
                tests, support, skips = scan_clike(src, lang)
        except SyntaxError as e:
            scan.errors.append('%s: cannot parse (%s)' % (rel, e))
            continue
        scan.files += 1
        scan.skips += skips
        for name, vals in tests:
            scan.tests.append((rel, name, vals))
        if support:
            scan.support[rel] = support
    return scan


def fingerprint(values):
    return tuple(sorted(values))


# ---------------------------------------------------------------- commands

def check_lock_path(path):
    """The lock is a .lock file inside the project, and never replaces a file that isn't a lock."""
    if not path.endswith('.lock'):
        raise SystemExit('values_guard: the lock file name must end with .lock (got %s)' % path)
    project = os.path.realpath(os.getcwd())
    full = os.path.realpath(path)
    if os.path.commonpath([project, full]) != project:
        raise SystemExit('values_guard: the lock file must be inside the project folder; run from the project root')
    if os.path.exists(full):
        with open(full, encoding='utf-8', errors='replace') as fh:
            first = fh.readline()
        if '"values_guard"' not in first:
            raise SystemExit('values_guard: %s exists and is not a values lock; not overwriting it' % path)


def write_lock(path, roots, all_files, scan):
    check_lock_path(path)
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    header = {'values_guard': VERSION, 'roots': roots, 'all_files': all_files, 'files': scan.files,
              'tests': len(scan.tests), 'skips': scan.skips,
              'note': 'Locked test values. Do not edit by hand; re-lock only after a human approves a business change.'}
    with open(path, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps(header, ensure_ascii=False) + '\n')
        for rel, name, vals in sorted(scan.tests, key=lambda t: (t[0], t[1])):
            fh.write(json.dumps({'test': name, 'file': rel, 'values': sorted(vals)}, ensure_ascii=False) + '\n')
        for rel in sorted(scan.support):
            fh.write(json.dumps({'support': rel, 'values': sorted(scan.support[rel])}, ensure_ascii=False) + '\n')


def read_lock(path):
    if not os.path.isfile(path):
        raise SystemExit('values_guard: no lock file at %s (run "lock" first)' % path)
    header, tests, support = None, [], []
    with open(path, encoding='utf-8') as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            if 'values_guard' in obj:
                header = obj
            elif 'test' in obj:
                tests.append(obj)
            elif 'support' in obj:
                support.append(obj)
    if header is None:
        raise SystemExit('values_guard: %s is not a values lock' % path)
    return header, tests, support


def report_problems(scan, fatal_only=False):
    for err in scan.errors:
        print('  [FAIL] ' + err)
    if scan.unsupported and not fatal_only:
        print('  [note] %d file(s) in a language this guard does not read; review their diff by hand:' % len(scan.unsupported))
        for rel in scan.unsupported[:10]:
            print('         ' + rel)


def cmd_lock(args):
    roots = args.tests or []
    if not roots:
        raise SystemExit('values_guard: give the test folder(s) with --tests')
    scan = scan_roots(roots, args.all_files)
    report_problems(scan)
    if scan.errors:
        print('values_guard: fix the files above first; nothing was locked.')
        return 2
    write_lock(args.lock, roots, args.all_files, scan)
    support_count = sum(len(v) for v in scan.support.values())
    print('values guard: locked %d tests in %d files (%d test values, %d helper/fixture values, %d skip markers)'
          % (len(scan.tests), scan.files, sum(len(t[2]) for t in scan.tests), support_count, scan.skips))
    print('  lock file: %s' % args.lock)
    print('  From now on: tests may move or be renamed; their values may not change.')
    if not scan.tests:
        print('  [warn] no tests were recognised; only file values are locked. Check --tests and the language.')
    return 0


def _similarity(a, b):
    ca, cb = Counter(a), Counter(b)
    inter = sum((ca & cb).values())
    union = sum((ca | cb).values())
    return inter / union if union else 1.0


def cmd_check(args):
    header, locked_tests, locked_support = read_lock(args.lock)
    roots = list(header.get('roots', [])) + list(args.tests or [])
    all_files = header.get('all_files', False) or args.all_files
    scan = scan_roots(roots, all_files)

    cur_fp = Counter(fingerprint(v) for _, _, v in scan.tests)
    lock_fp = Counter(fingerprint(t['values']) for t in locked_tests)
    missing = lock_fp - cur_fp
    surplus = cur_fp - lock_fp

    by_fp = {}
    for t in locked_tests:
        by_fp.setdefault(fingerprint(t['values']), []).append(t)
    missing_tests = []
    for fp, count in missing.items():
        missing_tests.extend(by_fp[fp][:count])

    candidates = [(rel, name, vals) for rel, name, vals in scan.tests if surplus[fingerprint(vals)] > 0]

    lock_support = Counter()
    where = {}
    for s in locked_support:
        lock_support.update(s['values'])
        for v in s['values']:
            where.setdefault(v, s['support'])
    cur_support = Counter()
    for vals in scan.support.values():
        cur_support.update(vals)
    missing_support = lock_support - cur_support

    locked_count = len(locked_tests)
    unchanged = locked_count - len(missing_tests)
    new_tests = max(0, len(scan.tests) - unchanged)
    print('values guard: %s' % args.lock)
    print('  locked tests: %d   still unchanged: %d   other tests now: %d (not locked, fine)'
          % (locked_count, unchanged, new_tests))
    report_problems(scan)
    failed = bool(scan.errors)

    if missing_tests:
        failed = True
        print('  [FAIL] %d locked test(s) no longer check the same values:' % len(missing_tests))
        for t in missing_tests:
            print('    - %s   (locked in %s)' % (t['test'], t['file']))
            best, best_score = None, 0.0
            last = t['test'].split('.')[-1].split(' > ')[-1]
            for c in candidates:
                score = _similarity(t['values'], c[2]) + (0.5 if c[1].split('.')[-1].split(' > ')[-1] == last else 0)
                if score > best_score:
                    best, best_score = c, score
            if best is not None and best_score >= 0.3:
                gone = Counter(t['values']) - Counter(best[2])
                added = Counter(best[2]) - Counter(t['values'])
                print('        closest now: %s   (%s)' % (best[1], best[0]))
                if gone:
                    print('        values gone: %s' % ', '.join(show_value(v) for v in sorted(gone.elements())))
                if added:
                    print('        values new:  %s' % ', '.join(show_value(v) for v in sorted(added.elements())))
            else:
                print('        not found anywhere (deleted, or moved outside %s?)' % ', '.join(roots))
                print('        values: %s' % ', '.join(show_value(v) for v in t['values'][:12]))
    else:
        print('  [ok] every locked test still checks the same values')

    if missing_support:
        failed = True
        print('  [FAIL] values gone from helpers, fixtures or test fields:')
        for v in sorted(missing_support.elements()):
            print('    - %s   (was in %s)' % (show_value(v), where.get(v, '?')))
    else:
        print('  [ok] helper, fixture and test-field values all still there')

    locked_skips = header.get('skips', 0)
    if scan.skips > locked_skips:
        failed = True
        print('  [FAIL] skip/disable markers went from %d to %d: a test was switched off' % (locked_skips, scan.skips))
    else:
        print('  [ok] no new skipped or disabled tests')

    if failed:
        print('STOP: a locked test value changed, so business behaviour changed (or a test was switched off).')
        print('Undo the change that needed it. A new value is a business decision: the human approves it,')
        print('it goes in test-first (tests-first skill), and only then is the lock renewed.')
        return 1
    print('OK: no locked value changed.')
    return 0


def cmd_show(args):
    if args.lock and not args.tests:
        header, tests, support = read_lock(args.lock)
        print('Locked in %s (%d tests):' % (args.lock, len(tests)))
        for t in tests:
            print('- %s  [%s]' % (t['test'], t['file']))
            print('    ' + ', '.join(show_value(v) for v in t['values']))
        for s in support:
            print('- helper/fixture values in %s:' % s['support'])
            print('    ' + ', '.join(show_value(v) for v in s['values']))
        return 0
    if not args.tests:
        raise SystemExit('values_guard: give --tests (or --lock to show a lock)')
    scan = scan_roots(args.tests, args.all_files)
    report_problems(scan)
    by_file = {}
    for rel, name, vals in scan.tests:
        by_file.setdefault(rel, []).append((name, vals))
    for rel in sorted(set(by_file) | set(scan.support)):
        print(rel)
        for name, vals in by_file.get(rel, []):
            print('  test %s' % name)
            print('    ' + (', '.join(show_value(v) for v in vals) or '(no literal values)'))
        if rel in scan.support:
            print('  helper/fixture values: ' + ', '.join(show_value(v) for v in scan.support[rel]))
    print('%d tests, %d files, %d skip markers' % (len(scan.tests), scan.files, scan.skips))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description='Lock the values in tests, then check none changed.')
    sub = parser.add_subparsers(dest='command')
    for name in ('lock', 'check', 'show'):
        p = sub.add_parser(name)
        p.add_argument('--tests', action='append', help='test folder or file (repeatable)')
        p.add_argument('--lock', default='values.lock' if name != 'show' else None, help='lock file path')
        p.add_argument('--all-files', action='store_true',
                       help='read every supported file under --tests, not only test files')
    args = parser.parse_args(argv)
    if args.command == 'lock':
        return cmd_lock(args)
    if args.command == 'check':
        return cmd_check(args)
    if args.command == 'show':
        return cmd_show(args)
    parser.print_help()
    return 2


if __name__ == '__main__':
    try:
        code = main()
    except BrokenPipeError:      # output piped into head or less, closed early
        sys.stdout = None
        code = 1
    sys.exit(code)
