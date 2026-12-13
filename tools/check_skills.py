#!/usr/bin/env python3
"""Check the skills in this repository before a commit.

    python3 tools/check_skills.py               # check everything
    python3 tools/check_skills.py --sync-demo   # copy the skills into demo/snackoverflow/.agents/skills first

Checks: frontmatter (name, description, YAML-safe), files named in SKILL.md exist, every
reference file is mentioned, the parent mentions every child skill, duplicated scripts are
identical, the demo copies match. Standard library only.
"""

import filecmp
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEMO_SKILLS = os.path.join(ROOT, 'demo', 'snackoverflow', '.agents', 'skills')
PARENT = 'untangle-solid'
DUPLICATES = [('write-tests/scripts/values_guard.py', 'refactor-in-stages/scripts/values_guard.py')]
IGNORED = {'.DS_Store', '__pycache__'}


def skills():
    return sorted(d for d in os.listdir(ROOT)
                  if os.path.isfile(os.path.join(ROOT, d, 'SKILL.md')))


def frontmatter(text):
    if not text.startswith('---\n'):
        return None
    end = text.find('\n---\n', 4)
    if end < 0:
        return None
    fields = {}
    for line in text[4:end].splitlines():
        if ':' in line and not line.startswith(' '):
            key, _, value = line.partition(':')
            fields[key.strip()] = value.strip()
    return fields


def check_skill(name, problems):
    path = os.path.join(ROOT, name, 'SKILL.md')
    with open(path, encoding='utf-8') as fh:
        text = fh.read()
    fm = frontmatter(text)
    if fm is None:
        problems.append('%s: SKILL.md has no frontmatter' % name)
        return
    if fm.get('name') != name:
        problems.append('%s: name is %r, expected the folder name' % (name, fm.get('name')))
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', name) or len(name) > 64:
        problems.append('%s: name must be lowercase-with-hyphens, at most 64 characters' % name)
    desc = fm.get('description', '')
    if not 40 <= len(desc) <= 1024:
        problems.append('%s: description is %d characters (40 to 1024)' % (name, len(desc)))
    if ': ' in desc or ' #' in desc or desc[:1] in '\'"[{>|*&!%@`':
        problems.append('%s: description would break plain YAML (": ", " #" or a special first character)' % name)
    try:
        import yaml  # optional
        data = yaml.safe_load(text[4:text.find('\n---\n', 4)])
        if not isinstance(data, dict) or data.get('description') != desc:
            problems.append('%s: YAML parser reads the frontmatter differently' % name)
    except ImportError:
        pass
    for ref in sorted(set(re.findall(r'`((?:references|scripts)/[\w./-]+)`', text))):
        if not os.path.exists(os.path.join(ROOT, name, ref)):
            problems.append('%s: SKILL.md names %s, which does not exist' % (name, ref))
    for folder in ('references', 'scripts'):
        full = os.path.join(ROOT, name, folder)
        if os.path.isdir(full):
            for f in sorted(os.listdir(full)):
                if f in IGNORED:
                    continue
                if '%s/%s' % (folder, f) not in text:
                    problems.append('%s: %s/%s is never mentioned in SKILL.md' % (name, folder, f))
    for root, _, files in os.walk(os.path.join(ROOT, name)):
        for f in files:
            if f in IGNORED:
                continue
            with open(os.path.join(root, f), encoding='utf-8', errors='replace') as fh:
                content = fh.read()
            if re.search('[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff\U000e0000-\U000e007f]', content):
                problems.append('%s: invisible Unicode characters in %s' % (name, os.path.relpath(os.path.join(root, f), ROOT)))
    long_lines = [i + 1 for i, line in enumerate(text.splitlines()) if len(line) > 110 and not line.startswith('|')
                  and not line.startswith('description:')]
    if long_lines:
        problems.append('%s: lines over 110 characters in SKILL.md: %s' % (name, long_lines[:8]))


def check_parent(all_skills, problems):
    with open(os.path.join(ROOT, PARENT, 'SKILL.md'), encoding='utf-8') as fh:
        text = fh.read()
    for name in all_skills:
        if name != PARENT and '`%s`' % name not in text:
            problems.append('%s: never mentions the skill `%s`' % (PARENT, name))


def same_tree(a, b):
    cmp = filecmp.dircmp(a, b, ignore=list(IGNORED))
    if cmp.left_only or cmp.right_only or cmp.diff_files or cmp.funny_files:
        return False
    for sub in cmp.common_dirs:
        if not same_tree(os.path.join(a, sub), os.path.join(b, sub)):
            return False
    # dircmp compares shallowly; compare contents for real
    for f in cmp.common_files:
        if not filecmp.cmp(os.path.join(a, f), os.path.join(b, f), shallow=False):
            return False
    return True


def sync_demo(all_skills):
    os.makedirs(DEMO_SKILLS, exist_ok=True)
    for name in os.listdir(DEMO_SKILLS):
        target = os.path.join(DEMO_SKILLS, name)
        if os.path.isdir(target) and name not in all_skills:
            shutil.rmtree(target)
    for name in all_skills:
        target = os.path.join(DEMO_SKILLS, name)
        if os.path.isdir(target):
            shutil.rmtree(target)
        shutil.copytree(os.path.join(ROOT, name), target,
                        ignore=shutil.ignore_patterns(*IGNORED))
    print('synced %d skills into %s' % (len(all_skills), os.path.relpath(DEMO_SKILLS, ROOT)))


def main(argv):
    all_skills = skills()
    if '--sync-demo' in argv:
        sync_demo(all_skills)
    problems = []
    for name in all_skills:
        check_skill(name, problems)
    if PARENT in all_skills:
        check_parent(all_skills, problems)
    for a, b in DUPLICATES:
        if not filecmp.cmp(os.path.join(ROOT, a), os.path.join(ROOT, b), shallow=False):
            problems.append('%s and %s differ; keep them identical' % (a, b))
    if os.path.isdir(DEMO_SKILLS):
        for name in all_skills:
            demo = os.path.join(DEMO_SKILLS, name)
            if not os.path.isdir(demo) or not same_tree(os.path.join(ROOT, name), demo):
                problems.append('demo copy of %s is missing or out of date (run with --sync-demo)' % name)
    print('checked %d skills: %s' % (len(all_skills), ', '.join(all_skills)))
    if problems:
        print('%d problem(s):' % len(problems))
        for p in problems:
            print('  - ' + p)
        return 1
    print('all good')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
