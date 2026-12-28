"""Build the platform's self-contained audio engine, then package the window."""
import argparse, os, shutil, subprocess, sys, importlib.metadata
from pathlib import Path

here=Path(__file__).resolve().parent
engine=here.parent/'Engine'
build=here/'build'
os.chdir(here)
args=argparse.ArgumentParser()
args.add_argument('--engine-only', action='store_true')
args.add_argument('--reuse-engine', action='store_true')
args.add_argument('--private-demo',type=Path,help='Local testing only. Never publish this build.')
opt=args.parse_args()
assets=opt.private_demo.resolve() if opt.private_demo else engine
if sys.platform not in ('darwin','win32'):raise SystemExit('Build on Windows or macOS.')
if not opt.reuse_engine:
    data=['CUEFORM.html','CUEFORM.png']
    if opt.private_demo:
        data.extend('demo/part%d.flac'%i for i in range(7))
        data.append('demo/part7.mp3')
    cmd=[sys.executable,'-m','PyInstaller','--noconfirm','--clean','--onedir',
         '--console','--noupx','--name','studio-engine','--specpath',str(build),
         '--distpath',str(build),'--workpath',str(build/'pyi'),
         '--exclude-module','tkinter','--exclude-module','matplotlib',
         '--exclude-module','pytest','--exclude-module','IPython',
         '--log-level','WARN']
    for name in data:
        cmd+=['--add-data',str(assets/name)+os.pathsep+str(Path(name).parent)]
    subprocess.run(cmd+[str(engine/'qstudio.py')],check=True)
if not opt.engine_only:
    folder=build/'studio-engine'
    bundle=folder/'_internal'
    if (bundle/'demo').exists()!=bool(opt.private_demo) or (assets/'CUEFORM.html').read_bytes()!=(bundle/'CUEFORM.html').read_bytes():
        raise SystemExit('Mismatched or stale engine. Rebuild without --reuse-engine.')
    legal=folder/'Legal'
    legal.mkdir(exist_ok=True)
    for name in ('LICENSE','CONTRIBUTING.md','TRADEMARKS.md','THIRD-PARTY-NOTICES.md'):
        shutil.copyfile(here.parent/name,legal/name)
    notices=folder/'Notices'
    notices.mkdir(exist_ok=True)
    python_license=next((x for x in (Path(sys.base_prefix)/'LICENSE.txt',Path(os.__file__).parent/'LICENSE.txt',Path(sys.base_prefix)/'LICENSE') if x.is_file()),None)
    if python_license:
        shutil.copyfile(python_license, notices/'Python.txt')
    else:
        (notices/'Python.txt').write_text(Path(sys.base_prefix,'lib','python'+sys.version[:4],'LICENSE.txt').read_text())
    for name in ('numpy','scipy','pyinstaller'):
        d=importlib.metadata.distribution(name)
        for f in d.files or []:
            # Multiple bundled libraries use the same filename. Keep their paths.
            if not f.parts[0].endswith('.dist-info') or '..' in f.parts:
                continue
            if 'licenses' in f.parts or f.name.lower().startswith(('license','copying','notice','authors')):
                target=notices/name/Path(*f.parts[1:])
                target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(d.locate_file(f),target)
    subprocess.run(['node','package.mjs']+(['--private-demo'] if opt.private_demo else []),check=True)

