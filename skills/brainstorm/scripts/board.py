#!/usr/bin/env python3
"""Persistent brainstorm state and a rebuildable Markdown idea map."""
import argparse
import json
import os
from pathlib import Path
import re
import tempfile

STATUS = {'open': '待探索', 'shortlisted': '入围', 'parked': '暂存',
          'rejected': '淘汰', 'selected': '选定', 'merged': '已合并'}
KINDS = {'direction': '方向', 'idea': '方案', 'step': '步骤'}
LINKS = {'derived_from', 'depends_on', 'related', 'merged_into'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def atomic(path, value):
    fd, name = tempfile.mkstemp(dir=path.parent, prefix='.board-')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as out:
            out.write(value)
            out.flush()
            os.fsync(out.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def encode(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + '\n'


def validate(s, old=None):
    require(s['schemaVersion'] == 1, 'Unsupported schema')
    require(type(s['revision']) is int and s['revision'] >= 0, 'Invalid revision')
    require(s['phase'] in {'diverge', 'converge', 'action'}, 'Invalid phase')
    for k in ('topic', 'goal', 'summary', 'nextStep'):
        require(isinstance(s[k], str), f'{k} must be text')
    for k in ('constraints', 'criteria'):
        require(isinstance(s[k], list) and all(isinstance(x, str) for x in s[k]), f'Invalid {k}')
    require(isinstance(s['ideas'], list) and isinstance(s['events'], list), 'Expected lists')
    nodes = {}
    for n in s['ideas']:
        ident = n['id']
        require(isinstance(ident, str) and re.fullmatch(r'I[0-9]{3,}', ident) and int(ident[1:]) > 0, 'Invalid ID')
        require(ident == f'I{int(ident[1:]):03d}' and ident not in nodes, 'Duplicate/noncanonical ID')
        nodes[ident] = n
        require(n['kind'] in KINDS and n['status'] in STATUS, f'Invalid kind/status: {ident}')
        require(n['author'] in {'user', 'assistant'}, 'Invalid author')
        require(n['decisionBy'] in {None, 'user', 'assistant'}, 'Invalid decisionBy')
        for k in ('title', 'detail', 'source', 'reason', 'assessment'):
            require(isinstance(n[k], str), f'Invalid {k}: {ident}')
        require(n['title'].strip() and isinstance(n['links'], list), 'Missing title/links')
        if n['status'] != 'open':
            require(n['decisionBy'] is not None and n['reason'].strip(), 'Status change needs decision and reason')
    for n in nodes.values():
        require(n['parent'] is None or n['parent'] in nodes, 'Missing parent')
        for link in n['links']:
            require(link['type'] in LINKS and link['target'] in nodes, 'Invalid link')
            require(link['target'] != n['id'], 'Self link')
        merged = [x for x in n['links'] if x['type'] == 'merged_into']
        if n['status'] == 'merged':
            require(len(merged) == 1 and nodes[merged[0]['target']]['status'] != 'merged', 'Invalid merge target')
    for relation in ('parent', 'derived_from', 'depends_on', 'merged_into'):
        done, active = set(), set()
        def visit(ident):
            require(ident not in active, f'Cycle in {relation}')
            if ident in done:
                return
            active.add(ident)
            n = nodes[ident]
            targets = ([n['parent']] if n['parent'] else []) if relation == 'parent' else [x['target'] for x in n['links'] if x['type'] == relation]
            for target in targets:
                visit(target)
            active.remove(ident)
            done.add(ident)
        for ident in nodes:
            visit(ident)
    for event in s['events']:
        require(event['actor'] in {'user', 'assistant'}, 'Invalid event actor')
        require(isinstance(event['action'], str) and isinstance(event['note'], str), 'Invalid event')
        require(isinstance(event['ids'], list) and all(x in nodes for x in event['ids']), 'Invalid event IDs')
    if old is not None:
        require(s['revision'] == old['revision'], 'Revision conflict: reread current state')
        prior = {n['id']: n for n in old['ideas']}
        require(prior.keys() <= nodes.keys(), 'Cannot delete existing nodes')
        require(len(s['events']) > len(old['events']) and s['events'][:len(old['events'])] == old['events'], 'Append an event; preserve history')
        maximum = max((int(x[1:]) for x in prior), default=0)
        require(all(int(x[1:]) > maximum for x in nodes.keys() - prior.keys()), 'Do not reuse old IDs')
        for ident, n in prior.items():
            require(nodes[ident]['author'] == n['author'] and nodes[ident]['source'] == n['source'], 'Preserve original provenance')


def render(s):
    def one_line(value):
        return ' '.join(value.split())
    lines = [f'# {one_line(s["topic"])}', '', f'阶段：{s["phase"]} · 版本：{s["revision"]}', '']
    counts = {k: sum(n['kind'] == k for n in s['ideas']) for k in KINDS}
    lines += [' · '.join(f'{KINDS[k]} {v}' for k, v in counts.items()), '']
    status_counts = {k: sum(n['kind'] == 'idea' and n['status'] == k for n in s['ideas']) for k in STATUS}
    lines += ['方案状态（含暂存分支）：' + ' · '.join(f'{STATUS[k]} {v}' for k, v in status_counts.items() if v), '']
    children = {}
    for n in s['ideas']:
        children.setdefault(n['parent'], []).append(n)
    def tree(parent, depth=0, excluded=None):
        for n in children.get(parent, []):
            inherited = f' · 上级{excluded}' if excluded else ''
            lines.append(f'{"  " * depth}- **{n["id"]}** {one_line(n["title"])}〔{KINDS[n["kind"]]} · {STATUS[n["status"]]}{inherited}〕')
            tree(n['id'], depth + 1, STATUS[n['status']] if n['status'] in {'parked', 'rejected', 'merged'} else excluded)
    tree(None)
    lines += ['', '## 进度', '', s['summary'] or '尚无摘要', '', '下一步：' + s['nextStep'], '', '## 点子详情', '']
    for n in s['ideas']:
        lines += [f'### {n["id"]} {one_line(n["title"])}', '', n['detail'], '', f'来源：{n["author"]} — {n["source"]}', f'状态依据：{n["reason"] or "尚未筛选"}', f'评估：{n["assessment"] or "待评估"}']
        lines += ['关系：' + ', '.join(f'{x["type"]} → {x["target"]}' for x in n['links']), ''] if n['links'] else ['']
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='cmd', required=True)
    for cmd in ('init', 'commit', 'show'):
        p = sub.add_parser(cmd)
        p.add_argument('directory', type=Path)
        if cmd == 'init':
            p.add_argument('--topic', required=True)
        elif cmd == 'commit':
            p.add_argument('candidate', type=Path)
        else:
            p.add_argument('--id')
    args = parser.parse_args()
    root = args.directory
    root.mkdir(parents=True, exist_ok=True)
    path = root / 'state.json'
    if args.cmd == 'show':
        s = read(path)
        validate(s)
        if args.id:
            found = [n for n in s['ideas'] if n['id'] == args.id]
            require(bool(found), 'Unknown idea ID')
            print(encode(found[0]))
        else:
            view = render(s)
            atomic(root / 'map.md', view)
            print(view.split('## 点子详情')[0])
        return
    # Prevent simultaneous writers without retaining a stale lock file.
    import fcntl
    with (root / '.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if args.cmd == 'init':
            require(not path.exists(), 'Session already exists')
            s = dict(schemaVersion=1, revision=0, topic=args.topic, phase='diverge', goal='', constraints=[], criteria=[], ideas=[], events=[], summary='', nextStep='')
            validate(s)
        else:
            old = read(path)
            validate(old)
            s = read(args.candidate)
            validate(s, old)
            history = root / 'history'
            history.mkdir(exist_ok=True)
            atomic(history / f'{old["revision"]:06d}.json', encode(old))
            s['revision'] += 1
        atomic(path, encode(s))
        atomic(root / 'map.md', render(s))
        print(encode({'saved': str(path.resolve()), 'revision': s['revision']}))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError) as error:
        raise SystemExit(f'Error: {error}')
