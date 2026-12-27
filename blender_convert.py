"""Run inside Blender 4.x to convert FBX and OBJ meshes."""
import argparse
import sys
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    source, output = args.source.resolve(), args.output.resolve()
    if not source.is_file() or source.suffix.lower() not in {'.fbx', '.obj'}:
        parser.error('Expected an existing FBX or OBJ file')
    if output.exists() or not output.parent.is_dir() or output.suffix.lower() not in {'.fbx', '.obj'}:
        parser.error('Expected a new FBX or OBJ path in an existing directory')
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if source.suffix.lower() == '.fbx':
        bpy.ops.import_scene.fbx(filepath=str(source))
    else:
        bpy.ops.wm.obj_import(filepath=str(source))
    if output.suffix.lower() == '.fbx':
        bpy.ops.export_scene.fbx(filepath=str(output))
    else:
        bpy.ops.wm.obj_export(filepath=str(output))

if __name__ == '__main__':
    main()
