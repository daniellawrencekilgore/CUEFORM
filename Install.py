"""Prepare CUEFORM's private runtime. No system or CLI installation."""
import os
from pathlib import Path
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
RUNTIME = ROOT / 'Runtime'
MAC = sys.platform == 'darwin'
PYTHON = RUNTIME / ('bin/python' if MAC else 'Scripts/python.exe')
LAUNCHER = 'OPEN CUEFORM.command' if MAC else 'OPEN CUEFORM.cmd'


def install():
    if not MAC and os.name != 'nt':
        raise SystemExit('Use macOS or Windows with 64-bit Python 3.11 or newer.')
    if sys.version_info < (3, 11) or struct.calcsize('P') != 8:
        raise SystemExit('Install 64-bit Python 3.11 or newer from python.org and retry.')
    files = ['requirements.txt', 'Engine/qstudio.py', 'Engine/advisor.py',
             'Engine/CUEFORM.html', 'Engine/spectral.py', LAUNCHER]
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
        launcher = ROOT / LAUNCHER
        launcher.chmod(launcher.stat().st_mode | 0o100)
        print('CUEFORM is ready. Run bash "OPEN CUEFORM.command" in this folder.')
    else:
        print('CUEFORM is ready. Double-click OPEN CUEFORM.cmd.')
    print('Optional AI analysis uses your own signed-in Codex or Claude Code CLI.')
    print('No accounts were connected and no audio was sent during installation.')


if __name__ == '__main__':
    try:
        install()
    except (OSError, subprocess.CalledProcessError) as error:
        raise SystemExit('Setup failed. Check folder permissions, Python and network access. '
                         'You can rerun this script.\n' + str(error)) from error
