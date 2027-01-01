"""Build the connected browser ZIP. Only include public application files."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import hashlib

root = Path(__file__).resolve().parents[1]
files = [
    'START HERE.txt', 'Quick guide.txt', 'LICENSE', 'TRADEMARKS.md', 'THIRD-PARTY-NOTICES.md',
    'OPEN CUEFORM.cmd', 'OPEN CUEFORM.command', 'Install.py', 'requirements.txt',
    'Engine/CUEFORM.html', 'Engine/CUEFORM.icns', 'Engine/CUEFORM.ico', 'Engine/CUEFORM.png',
    'Engine/advisor.py', 'Engine/qstudio.py', 'Engine/spectral.py',
]
dest = root / 'desktop/out/CUEFORM-Connected-Browser.zip'
dest.parent.mkdir(exist_ok=True, parents=True)
with ZipFile(dest, 'w') as archive:
    for name in files:
        file = root / name
        if file.is_symlink() or not file.resolve().is_relative_to(root):
            raise ValueError(name)
        data = file.read_bytes()
        if name == 'LICENSE' or name.endswith(('.md','.txt','.command','.py','.cmd','.html')):
            data = data.replace(b'\r\n', b'\n')
            if name.endswith('.cmd'):
                data = data.replace(b'\n',b'\r\n')
        info = ZipInfo('CUEFORM Browser/' + name, (2026, 1, 1, 0, 0, 0))
        info.create_system = 3
        info.external_attr = (0o100755 if name.endswith('.command') else 0o100644) << 16
        archive.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
print(hashlib.sha256(dest.read_bytes()).hexdigest(), dest.name)
