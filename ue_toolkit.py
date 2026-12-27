import argparse
import json
import re
import zipfile
from pathlib import Path


def inventory(root):
    root = root.resolve()
    return [{'path': p.relative_to(root).as_posix(), 'bytes': p.stat().st_size}
            for p in sorted((root / 'Content').rglob('*'))
            if p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root) and p.suffix.lower() in {'.uasset', '.umap'}]


def analyze(path):
    pattern = re.compile(r'\b(Error|Warning|Fatal error)\s*:', re.I)
    return [{'line': i, 'message': line.strip()} for i, line in enumerate(path.read_text(encoding='utf-8', errors='replace').splitlines(), 1) if pattern.search(line)]


def backup(root, output):
    root = root.resolve()
    output = output.resolve()
    if output.exists():
        raise FileExistsError(output)
    files = [p for folder in ('Content', 'Config', 'Source', 'Plugins') for p in (root / folder).rglob('*') if p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root)]
    files += [p for p in root.glob('*.uproject') if p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(root)]
    files = sorted(set(p for p in files if p.resolve() != output))
    # Exclusive creation prevents overwriting an existing backup.
    with output.open('xb') as stream:
        try:
            with zipfile.ZipFile(stream, 'w', zipfile.ZIP_DEFLATED) as archive:
                for p in files:
                    archive.write(p, p.relative_to(root))
        except BaseException:
            stream.close()
            output.unlink(missing_ok=True)
            raise
    return len(files)


def verify_backup(path):
    """Check archive integrity without extracting or modifying files."""
    with zipfile.ZipFile(path, 'r') as archive:
        bad = archive.testzip()
        return {'valid': bad is None, 'files': len(archive.infolist()),
                'first_corrupt_file': bad}


def main():
    parser = argparse.ArgumentParser(description='Unreal Engine project utilities')
    sub = parser.add_subparsers(dest='command', required=True)
    for name in ('inventory', 'backup'):
        cmd = sub.add_parser(name)
        cmd.add_argument('project', type=Path)
        if name == 'backup':
            cmd.add_argument('output', type=Path)
    sub.add_parser('analyze').add_argument('log', type=Path)
    sub.add_parser('verify-backup').add_argument('archive', type=Path)
    args = parser.parse_args()
    if args.command == 'analyze':
        result = analyze(args.log)
    elif args.command == 'verify-backup':
        result = verify_backup(args.archive)
        print(json.dumps(result, indent=2))
        return 0 if result['valid'] else 1
    else:
        root = args.project.resolve()
        if not list(root.glob('*.uproject')):
            parser.error('Expected a directory containing a .uproject file')
        result = inventory(root) if args.command == 'inventory' else {'files': backup(root, args.output.resolve())}
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    raise SystemExit(main())
