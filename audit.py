"""Read-only structural checks for Chinese novels."""
import argparse
import hashlib
import json
import re
from pathlib import Path


def read(folder):
    if not folder.is_dir():
        raise ValueError(f'目录不存在：{folder}')
    for file in sorted(folder.iterdir()):
        if file.is_symlink() or not file.is_file() or file.suffix.lower() not in ('.txt', '.md'):
            continue
        match = re.match(r'^(?:第)?([0-9]{1,6})(?![0-9])', file.stem)
        if match:
            yield int(match[1]), file.name, file.read_text(encoding='utf-8-sig')


def audit(folder, outlines=None, start=1, end=None, minimum=2500, maximum=4000):
    if minimum < 0 or maximum < minimum or start < 0 or (end is not None and end < start):
        raise ValueError('范围无效')
    files, seen, targets, rows, issues = {}, {}, {}, [], []
    if outlines is not None:
        for number, name, text in read(outlines):
            if number in targets:
                raise ValueError(f'重复大纲编号：{number}')
            match = re.search(r'(?:字数目标|目标字数|随机参考字数)[：:\s]*(\d+)', text)
            targets[number] = int(match[1]) if match else None
    for number, name, text in read(folder):
        if number in files:
            issues.append(f'重复编号：{files[number]} / {name}')
        files[number] = name
        text = re.sub(r'^\s*(?:#{1,6}[ \t]+|第[0-9]+章)[^\n]*', '', text, count=1)
        body = re.sub(r'\s+', '', text)
        size = len(body)
        digest = hashlib.sha256(body.encode()).digest()
        if body and digest in seen:
            issues.append(f'重复正文：{seen[digest]} / {name}')
        seen[digest] = name
        if not body or not minimum <= size <= maximum:
            issues.append(f'篇幅异常：{name}（{size}）')
        if outlines is not None and number not in targets:
            issues.append(f'缺少大纲：{name}')
        target = targets.get(number)
        rows.append(dict(chapter=number, file=name, count=size, target=target,
                         delta=None if target is None else size-target))
    if not files:
        raise ValueError('未找到以阿拉伯数字或第N章开头的章节')
    last = max(files) if end is None else end
    missing = sorted((set(range(start, last+1)) | set(targets)) - set(files))
    if missing:
        issues.append('缺章：' + ', '.join(map(str, missing)))
    return dict(chapters=sorted(rows, key=lambda r: r['chapter']), issues=issues)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder', type=Path)
    cli.add_argument('--outlines', type=Path)
    for key, default in [('min', 2500), ('max', 4000), ('start', 1), ('end', None)]:
        cli.add_argument('--'+key, type=int, default=default)
    cli.add_argument('--json', action='store_true')
    cli.add_argument('--strict', action='store_true')
    args = cli.parse_args()
    try:
        result = audit(args.folder, args.outlines, args.start, args.end, args.min, args.max)
    except (ValueError, OSError) as exc:
        cli.error(str(exc))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for r in result['chapters']:
            print(r['file'], r['count'], '字符', '与目标差值', r['delta'] if r['delta'] is not None else '—')
        print('\n'.join(result['issues']) or '结构检查通过')
    if args.strict and result['issues']:
        raise SystemExit(1)
