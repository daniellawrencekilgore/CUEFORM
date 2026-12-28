# Third-party notices

The [CUEFORM Software License](LICENSE) applies only to the material it covers. Each third-party component remains under its own license, including any broader permissions. Preserve the accompanying license and attribution files.

## Desktop distributions

- [Electron](https://github.com/electron/electron/blob/main/LICENSE) includes Chromium and Node.js. See `LICENSE` and `LICENSES.chromium.html` in the Windows `App` folder or the Mac bundle's `Contents/Resources` folder for the runtime and bundled notices. These files are distinct from the CUEFORM license.
- [Python](https://docs.python.org/3/license.html) includes its own license and acknowledgements in `Python.txt`.
- [NumPy](https://numpy.org/doc/stable/license.html) and [SciPy](https://scipy.org/legal/) include their own licenses and notices for bundled numerical libraries. See the corresponding distribution folders, including any bundled library exceptions.
- [PyInstaller](https://pyinstaller.org/en/stable/license.html) packages the engine. Its bootloader exception and applicable licenses are included with the PyInstaller notices.

For the last three entries, open `App/resources/studio-engine/Notices` on Windows. On macOS choose **Show Package Contents** on CUEFORM.app and open `Contents/Resources/studio-engine/Notices`. The CUEFORM terms and policies are in the adjacent `Legal` folder. Installed components can vary by operating system and CPU.

## Source installations and other services

Source installations use the licenses included with your installed Python packages. Build tools and browsers have their own terms. The desktop packager and its development dependencies are listed in `desktop/package-lock.json`.

Codex and Claude Code are optional, separately installed tools. No provider subscription or account is included. CUEFORM is independent of OpenAI and Anthropic. Check [provider and privacy details](README.md#optional-providers-and-privacy) before using a provider.

Recordings and other media remain subject to the rights of their owners. No license to third-party music is supplied.
