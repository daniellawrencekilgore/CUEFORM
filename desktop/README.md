# Desktop build

CUEFORM Desktop packages the same studio and local DSP engine as the source edition. Electron supplies the window, Web Audio and WebGL. PyInstaller bundles the engine and its scientific libraries in a private runtime. The parent starts the engine over a private pipe, verifies readiness and injects a per-launch header for loopback requests. Closing the window closes the pipe. Renderer Node access is disabled.

## Build on the target operating system

Use 64-bit Python 3.11 or 3.12 in a clean virtual environment and Node 24. Windows builds also use the .NET Framework C# compiler for the small root launcher. On a Mac use the native Python and Node architecture, Xcode command line tools and the system codesign tool. From the repository root run

```sh
python -m pip install --only-binary=:all: -r requirements.txt pyinstaller==6.22.3
npm ci --prefix desktop --ignore-scripts --no-audit --no-fund
python -m unittest discover -s tests
python desktop/build.py
```

Look in `desktop/out`. Move previous builds elsewhere before rebuilding. Keep the whole Windows output together. A Mac ZIP must preserve the bundle's relative framework links, extended attributes and executable permissions. The macOS workflow uses ditto and verifies the local signature. This is ad hoc signing only. A trusted public release requires separate publisher signing and Apple notarization.

Run the built executable with `--cueform-smoke` to test an isolated disposable profile with provider requests blocked. On macOS run `CUEFORM.app/Contents/MacOS/CUEFORM --cueform-smoke`. The test exercises the real embedded engine, unauthorized loopback rejection, playback, themes, local WAV import, saved layer reuse and WAV export. A successful process returns zero. Test files live in a new system temporary folder. No CLI credentials are required.

The [license](../LICENSE) permits private builds. Only the rights holder or someone with written permission may distribute release builds. Package only the public build. Never include a private demo, source media, profile, credentials, analysis data or development directories. Runtime licenses ship with Electron and the bundled engine.

