import argparse
import json
import re
import zipfile
from pathlib import Path


def inventory(root):
    return [{'path': p.relative_to(root).as_posix(), 'bytes': p.stat().st_size}
            for p in sorted((root / 'Content').rglob('*'))
            if p.is_file() and p.suffix.lower() in {'.uasset', '.umap'}]


def analyze(path):
    pattern = re.compile(r'\b(Error|Warning|Fatal error)\s*:', re.I)
    return [{'line': i, 'message': line.strip()} for i, line in enumerate(path.read_text(encoding='utf-8', errors='replace').splitlines(), 1) if pattern.search(line)]


def backup(root, output):
    if output.exists():
        raise FileExistsError(output)
    files = [p for folder in ('Content', 'Config', 'Source', 'Plugins') for p in (root / folder).rglob('*') if p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root)]
    files += list(root.glob('*.uproject'))
    with zipfile.ZipFile(output, 'x', zipfile.ZIP_DEFLATED) as archive:
        for p in files:
            if p.resolve() != output.resolve():
                archive.write(p, p.relative_to(root))
    return len(files)


def main():
    parser = argparse.ArgumentParser(description='Unreal Engine project utilities')
    sub = parser.add_subparsers(dest='command', required=True)
    for name in ('inventory', 'backup'):
        cmd = sub.add_parser(name)
        cmd.add_argument('project', type=Path)
        if name == 'backup':
            cmd.add_argument('output', type=Path)
    sub.add_parser('analyze').add_argument('log', type=Path)
    args = parser.parse_args()
    if args.command == 'analyze':
        result = analyze(args.log)
    else:
        root = args.project.resolve()
        if not list(root.glob('*.uproject')):
            parser.error('Expected a directory containing a .uproject file')
        result = inventory(root) if args.command == 'inventory' else {'files': backup(root, args.output.resolve())}
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
