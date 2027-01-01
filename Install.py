"""Prepare CUEFORM's private runtime. No system or CLI installation."""
import os
from pathlib import Path
import plistlib
import shutil
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
RUNTIME = ROOT / 'Runtime'
MAC = sys.platform == 'darwin'
PYTHON = RUNTIME / ('bin/python' if MAC else 'Scripts/python.exe')
LAUNCHER = 'OPEN CUEFORM.command' if MAC else 'OPEN CUEFORM.cmd'


def mac_launcher():
    # Build locally so the executable follows the extracted folder, even with spaces.
    app = ROOT / 'CUEFORM.app'
    contents = app / 'Contents'
    executable = contents / 'MacOS' / 'CUEFORM'
    resources = contents / 'Resources'
    if app.exists() and not (contents / 'cueform-launcher').is_file():
        raise FileExistsError('An unrelated CUEFORM.app exists. Keep it separate.')
    for folder in (app, contents, resources, executable.parent):
        if folder.is_symlink():
            raise OSError('Expected a local application folder.')
        folder.mkdir(exist_ok=True)
    (contents / 'cueform-launcher').touch()
    shutil.copyfile(ROOT / 'Engine/CUEFORM.icns', resources / 'CUEFORM.icns')
    info = dict(CFBundleName='CUEFORM', CFBundleDisplayName='CUEFORM',
                CFBundleIdentifier='com.daniellawrencekilgore.cueform',
                CFBundleExecutable='CUEFORM', CFBundleIconFile='CUEFORM.icns',
                CFBundlePackageType='APPL', CFBundleVersion='1',
                CFBundleShortVersionString='4.2', NSHighResolutionCapable=True)
    (contents / 'Info.plist').write_bytes(plistlib.dumps(info))
    executable.write_text("""#!/bin/bash
set -eu
cd -- "$(dirname -- "$0")/../../.."
/bin/bash "./OPEN CUEFORM.command" </dev/null >/dev/null 2>&1 &
""", encoding='utf-8', newline='\n')
    executable.chmod(0o755)
    os.utime(app, None)


def windows_launcher():
    # Pass paths as data, including spaces and apostrophes.
    powershell = Path(os.environ['SystemRoot']) / 'System32/WindowsPowerShell/v1.0/powershell.exe'
    script = """
$ErrorActionPreference = 'Stop'
$root = (Get-Location).Path
$shell = New-Object -ComObject WScript.Shell
$link = $shell.CreateShortcut((Join-Path $root 'CUEFORM.lnk'))
$link.TargetPath = Join-Path $root 'OPEN CUEFORM.cmd'
$link.WorkingDirectory = $root
$link.IconLocation = (Join-Path $root 'Engine/CUEFORM.ico') + ',0'
$link.Description = 'Open CUEFORM'
$link.Save()
"""
    subprocess.run([str(powershell), '-NoProfile', '-NonInteractive', '-Command', script],
                   cwd=ROOT, check=True)


def install():
    if not MAC and os.name != 'nt':
        raise SystemExit('Use macOS or Windows with 64-bit Python 3.11 or newer.')
    if sys.version_info < (3, 11) or struct.calcsize('P') != 8:
        raise SystemExit('Install 64-bit Python 3.11 or newer from python.org and retry.')
    files = ['requirements.txt', 'Engine/qstudio.py', 'Engine/advisor.py',
             'Engine/CUEFORM.html', 'Engine/spectral.py', LAUNCHER,
             'Engine/CUEFORM.png', 'Engine/CUEFORM.icns' if MAC else 'Engine/CUEFORM.ico']
    if not all((ROOT / path).is_file() for path in files):
        raise SystemExit('Extract the complete CUEFORM release first.')
    if not PYTHON.is_file():
        if RUNTIME.exists():
            raise SystemExit('Incomplete Runtime directory. Rename that folder and retry.')
        print('Creating a private Python environment in Runtime...', flush=True)
        subprocess.run([sys.executable, '-I', '-m', 'venv', str(RUNTIME)], check=True)
    env = dict(os.environ, TEMP=str(RUNTIME), TMP=str(RUNTIME), TMPDIR=str(RUNTIME))
    def run(*args):
        subprocess.run([str(PYTHON), '-I', '-B', *args], cwd=ROOT, env=env, check=True)

    run('-c', "import sys,struct; sys.exit(0 if sys.prefix != sys.base_prefix and "
        "struct.calcsize('P')==8 and sys.version_info >= (3,11) else "
        "'Expected 64-bit Python 3.11+ in a virtual environment. Rename Runtime and retry.')")
    run('-m', 'pip', '--isolated', '--disable-pip-version-check', '--no-cache-dir',
        'install', '--only-binary=:all:', '-r', 'requirements.txt')
    run('-c', "import sys; sys.path.insert(0,'Engine'); import qstudio; "
        "assert qstudio.load_science(), 'Scientific libraries failed to load'")
    if MAC:
        # Finder may start a universal Python through Rosetta. Match the CPU
        # of the interpreter that successfully loaded the installed wheels.
        cpu = subprocess.check_output(
            [str(PYTHON), '-I', '-B', '-c', 'import platform; print(platform.machine())'],
            cwd=ROOT, env=env, text=True).strip()
        if cpu not in ('arm64', 'x86_64'):
            raise SystemExit('Unsupported Mac runtime architecture.')
        (RUNTIME / 'cueform-arch').write_text(cpu, encoding='ascii')
        launcher = ROOT / LAUNCHER
        launcher.chmod(launcher.stat().st_mode | 0o100)
    try:
        if MAC:
            mac_launcher()
        else:
            windows_launcher()
        print('CUEFORM is ready. Double-click the purple CUEFORM icon in this folder.')
    except (OSError, subprocess.CalledProcessError) as exc:
        print('Shortcut unavailable:', exc)
        print('Start with', 'bash "OPEN CUEFORM.command"' if MAC else LAUNCHER)
    print('Optional AI analysis uses your own signed-in Codex or Claude Code CLI.')
    print('No accounts were connected and no audio was sent during installation.')


if __name__ == '__main__':
    try:
        install()
    except (OSError, subprocess.CalledProcessError) as error:
        raise SystemExit('Setup failed. Check folder permissions, Python and network access. '
                         'You can rerun this script.\n' + str(error)) from error
