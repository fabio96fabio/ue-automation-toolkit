# UE Automation Toolkit

Experimental command-line utilities for Unreal Engine projects. Unofficial and not affiliated with Epic Games.

## Requirements
Python 3.10 or newer. No third-party dependencies.

## Usage
```powershell
python ue_toolkit.py inventory "C:\Projects\MyGame"
python ue_toolkit.py backup "C:\Projects\MyGame" "C:\Backups\MyGame.zip"
python ue_toolkit.py analyze "C:\Projects\MyGame\Saved\Logs\MyGame.log"
```
Inventory lists asset paths and sizes. Backup archives Content, Config, Source, Plugins and project descriptors; it refuses to overwrite an existing archive. Create the destination directory first. Close the editor before backing up. Verify archives before relying on them. Logs are scanned for explicit warning/error markers; this is not a full diagnostic engine.

## Development
Run `python -m unittest discover -s tests`.

## Status
Early prototype. Not yet tested against a live Unreal Engine project on Windows. Basic mesh conversion is experimental. Cooking is experimental. Contributions and reproducible bug reports are welcome. Never submit proprietary assets or confidential logs.

## Experimental cooking (Windows host, UE5)

```powershell
python cook.py "C:\Program Files\Epic Games\UE_5.2" "C:\Projects\MyGame\MyGame.uproject"
```
This previews the command without running it. Add `--execute` to start cooking. Cooking writes generated project data; use a backed-up project. The target platform defaults to Windows. This is not a packaging tool. Actual engine compatibility is not yet verified.

## Continuous integration
GitHub Actions runs unit tests on Windows and Ubuntu with Python 3.10 and 3.12. These tests do not install or run Unreal Engine.

## Engine discovery (Windows)
Run `python discover.py` or pass custom installation directories as arguments. Discovery checks for the editor executable; it does not inspect registry or launcher manifests.

## Experimental Blender 4.x conversion
Run from a terminal with Blender installed:

```powershell
blender --background --factory-startup --python-exit-code 1 --python blender_convert.py -- input.fbx output.obj
```
Use a new output path and a separate Blender process. FBX/OBJ conversion may lose materials, rigging or animation, especially when exporting OBJ. This is not a lossless conversion or Unreal asset importer. Blender integration has not yet been tested in a live Blender installation.

## Desktop interface (experimental)
Run `python gui.py` with Python and Tkinter installed. The interface exposes inventory, backup, log analysis, engine discovery and cooking. Cooking requires explicit confirmation. Blender conversion and texture scanning are also available from the interface. The GUI has not yet been tested on a Windows desktop.

## Texture inventory
`python textures.py PATH` reports source texture sizes and exact SHA-256 duplicates. It does not modify, resize or convert textures, nor inspect cooked Unreal textures.

## Windows preview builds
Open the Actions tab and select a successful Windows preview build. Download its artifact, extract the entire folder, and run UEAutomationToolkit.exe. Python is bundled; Unreal Engine and Blender are separate installations. Preview builds are unsigned and not yet validated on a real Windows desktop. See CONTRIBUTING.md for reporting issues.

## Verify a backup

Run `python ue_toolkit.py verify-backup PATH_TO_ZIP` to check archive CRC integrity without extracting files. A valid archive returns exit code 0; corrupt or unreadable archives return a nonzero exit code. This does not guarantee that all project files were backed up or that a restored project will open in Unreal Engine.
