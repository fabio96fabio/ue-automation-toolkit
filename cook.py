"""Run Unreal Editor commandlet cooking with explicit engine and project paths."""
import argparse
import subprocess
from pathlib import Path


def build_command(engine, project, platform):
    engine = Path(engine).resolve()
    project = Path(project).resolve()
    if project.suffix.lower() != '.uproject' or not project.is_file():
        raise ValueError('Expected an existing .uproject file')
    editor = engine / 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
    if not editor.is_file():
        raise ValueError('UnrealEditor-Cmd.exe not found in engine directory')
    return [str(editor), str(project), '-run=Cook',
            '-TargetPlatform=' + platform, '-unattended', '-stdout']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('engine')
    parser.add_argument('project')
    parser.add_argument('--platform', choices=['Windows', 'Linux'], default='Windows')
    parser.add_argument('--execute', action='store_true', help='Actually start cooking')
    args = parser.parse_args()
    try:
        command = build_command(args.engine, args.project, args.platform)
    except ValueError as exc:
        parser.error(str(exc))
    print(subprocess.list2cmdline(command), flush=True)
    if args.execute:
        return subprocess.run(command, shell=False).returncode
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
