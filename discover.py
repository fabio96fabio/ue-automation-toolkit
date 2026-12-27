"""Discover Unreal Engine installations in common Windows locations."""
import json
import os
from pathlib import Path

def discover(roots):
    found = set()
    for root in roots:
        root = Path(root)
        for candidate in [root, *root.glob('UE_*')]:
            if (candidate / 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe').is_file():
                found.add(str(candidate.resolve()))
    return sorted(found)

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('roots', nargs='*', type=Path)
    args = parser.parse_args()
    roots = args.roots or [Path(os.environ.get('ProgramFiles', 'C:/Program Files')) / 'Epic Games']
    print(json.dumps(discover(roots), indent=2))
