"""Inventory texture source files and identify duplicate content."""
import argparse
import hashlib
import json
from pathlib import Path

EXTENSIONS = {'.png', '.jpg', '.jpeg', '.tga', '.dds', '.exr', '.hdr', '.bmp', '.tif', '.tiff'}

def scan(root):
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError('Expected a directory')
    records = []
    groups = {}
    for path in sorted(root.rglob('*')):
        if path.is_symlink() or not path.is_file() or path.suffix.lower() not in EXTENSIONS:
            continue
        if not path.resolve().is_relative_to(root):
            continue
        digest = hashlib.sha256()
        with path.open('rb') as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                digest.update(chunk)
        name = path.relative_to(root).as_posix()
        key = digest.hexdigest()
        records.append({'path': name, 'bytes': path.stat().st_size, 'sha256': key})
        groups.setdefault(key, []).append(name)
    return {'textures': records, 'duplicates': [g for g in groups.values() if len(g) > 1]}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory')
    args = parser.parse_args()
    print(json.dumps(scan(args.directory), indent=2))
