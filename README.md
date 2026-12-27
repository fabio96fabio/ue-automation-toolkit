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
Early prototype. Not yet tested against a live Unreal Engine project on Windows. Asset conversion is not implemented. Cooking is experimental. Contributions and reproducible bug reports are welcome. Never submit proprietary assets or confidential logs.

## Experimental cooking (Windows host, UE5)

```powershell
python cook.py "C:\Program Files\Epic Games\UE_5.2" "C:\Projects\MyGame\MyGame.uproject"
```
This previews the command without running it. Add `--execute` to start cooking. Cooking writes generated project data; use a backed-up project. The target platform defaults to Windows. This is not a packaging tool. Actual engine compatibility is not yet verified.

## Continuous integration
GitHub Actions runs unit tests on Windows and Ubuntu with Python 3.10 and 3.12. These tests do not install or run Unreal Engine.
