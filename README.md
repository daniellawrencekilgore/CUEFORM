<img src="Engine/CUEFORM.png" width="86" alt="CUEFORM app icon">

# CUEFORM

Explore a recording in layers, see where the sounds sit, and make your own mix. Use the standalone desktop app on Windows or open the single-file edition in Chrome on a Mac. Neither option requires installing Python or Node.js.

![Studio showing the seven demo channels and the bass mixer](docs/studio.png)

**[Free-use license](LICENSE)** · Use CUEFORM for personal, educational and professional work, including paid mixes. Please share the official link. Redistributing or rebranding the software or hosting it for others requires written permission. [License details](#license-and-contributions)

## Get started

> **Using a Mac?** [Download the browser edition](https://github.com/daniellawrencekilgore/CUEFORM/releases/download/v4.3.2/CUEFORM-Browser.html) and open the file in Chrome to try the mixer, local filters and WAV export. No installation or changes to your Mac's security settings are needed. Codex and Claude Code require the desktop app or a configured source installation.
>
> The 4.3.2 Mac app lacks Developer ID signing and Apple notarization. It did not pass Gatekeeper assessment. Please use the browser version on Mac. If you see **“CUEFORM” Not Opened**, choose **Done** and read [Mac first-launch help](docs/MAC.md).

**[All downloads and release notes](https://github.com/daniellawrencekilgore/CUEFORM/releases/latest)**

| System | Download | Open |
| --- | --- | --- |
| Windows x64 | [Windows ZIP](https://github.com/daniellawrencekilgore/CUEFORM/releases/download/v4.3.2/CUEFORM-Windows-x64.zip) | Choose **Extract All**, open the extracted folder and double-click **CUEFORM.exe**. Keep the **App** folder beside it. |
| Mac (Apple silicon or Intel) | [Browser download](https://github.com/daniellawrencekilgore/CUEFORM/releases/download/v4.3.2/CUEFORM-Browser.html) | Open **CUEFORM-Browser.html** in Chrome. [Mac first-launch help](docs/MAC.md) |

GitHub's green Code button downloads the source files. The original Mac desktop ZIPs remain archived in the release assets.

**First launch.** Windows may warn because the build has no publisher certificate. Check the source and checksums and respect your security settings. For provider support without a desktop download, developers can review the [source option](#optional-source-installation). No account is needed for the demo or local filters.

[Install with an assistant](INSTALL-PROMPT.md) · [Performance and flame graphs](docs/PERFORMANCE.md) · [Build desktop from source](desktop/README.md)

### Try the mixer

Click **Play**, choose **Drop I**, and try **Low rider**. Compare **A Original** with **B Remix**. Solo Keys & pad in Studio, open Spectrum, then click the violet bass strand in Soul and turn its level down. Use **Export** to save a stereo WAV.

**Afterglow** is the built-in practice track. The app synthesizes seven parts locally at 125 BPM. Try kick, snare, hats, 808 bass, keys, a high stab and texture without any AI usage. The LinkedIn walkthrough uses Gym Monster, which is not distributed in this repository. Switch between Graphite, Prism Glass and Y2K from the top bar or press L. The desktop app uses the demo's left-to-right wipe unless reduced motion is enabled.

## Use your own recording

Drop a file or choose **Import**. In the single-file browser edition, click **Analyze** to use local filters. In the desktop app or a configured source installation, you can first use **Model** to choose a provider and effort. When the file content matches a saved analysis, **Show layers** replaces Analyze. It opens the saved audio locally with no provider call, even if you changed the model. The current model and effort are preferred, then the latest available result. Changed files need a new analysis. To intentionally process a saved recording again, reopen its layers, choose **Analyze again** and confirm. Use **How it works** to check the actual route, whether the result was restored and which checks ran.

- **Studio** offers solos, mutes, EQ, pan, echo, section loops, presets, A/B, and export. The demo also supports reordering and a bass MIDI sketch. Imported recordings can have a Score & FX lane when you add a sound.
- **Spectrum** shows frequency history for the selected layer.
- **Soul** represents layers as interactive strands. Click one to mix it, drag to rotate, or press U to unfold. Keys 1–3 switch views and Space toggles playback.

Files must be 0.1 seconds to five minutes long, up to 250 MB, and decodable by the browser. Direct HTTPS media links require cross-origin permission. YouTube links open as references. WAV exports cover the full arrangement. Export edits before leaving. A saved analysis is not a saved mixing session.

## Optional providers and privacy

**Use your own signed-in accounts.** CUEFORM is independent software. No model access, subscription, API key, account or usage allowance is bundled. Provider availability, terms, usage limits and charges apply. Use only material you have permission to process and share. Check the [quick guide](Quick%20guide.txt) before enabling audio transfer.

| Choice | What leaves the computer | What stays local |
| --- | --- | --- |
| Local only | Nothing sent to an AI provider | Reduced signal filters, playback and export |
| Codex / GPT-6.3 Astra | With permission, the full soundtrack as a 16 kHz mono WAV, acoustic measurements and media type. Review may send the full track again and separated excerpts. | Original stereo processing, mixing, checks and export |
| Claude Code / Opus 5.6, Sonnet 5.6 or Fable 5.2 | Measurements and media type. Review can include the prior program and measured results. | Waveform processing and local rendering. If you explicitly enable and approve Codex fallback, the Astra audio rules apply. |

Install the official [Codex CLI](https://developers.openai.com/codex/cli/) or [Claude Code](https://code.claude.com/docs/en/setup) separately. Sign in via `codex login` or `claude auth login`, and check `codex login status` or `claude auth status`. Restart CUEFORM after installing a CLI. The integration expects ChatGPT or Claude account sign-in and a compatible CLI with access to the chosen model. CUEFORM does not read or distribute your login secrets. Do not copy credentials into this repo.

A model proposes a recording-specific set of equations based on timing, frequency, pitch, attacks and stereo position. CUEFORM validates the restricted expressions and applies them locally. It checks overlap and whether the layers recombine. Separation is approximate. Quiet or similar parts can merge, and a clean sum does not guarantee clean solos. The app does not download pretrained separation weights.

Desktop keeps saved audio in your user account, under `%APPDATA%\CUEFORM` on Windows or `~/Library/Application Support/CUEFORM` on macOS. **Saved analyses** contains provider results and **Profile** contains local storage and preferences. Keep both private. Export your mix before leaving a recording. The local service is restricted to this app window and exits when you quit. No website or public server is needed.

Upgrading from the source build? With CUEFORM closed, copy your own saved `.cfa` files from the original **Saved analyses** folder into the desktop **Saved analyses** folder. Keep the originals and avoid overwriting existing results. Local browser storage does not migrate automatically. Reselect the original recording and wait for **Show layers** before requesting a fresh analysis.

## Troubleshooting

- **CLI unavailable** — Check login and model access, or try Local only. Older CLIs may lack native audio input or model confirmation.
- **Slow analysis** — Start with a short passage and Medium. Review may make a second request. Cancellation cannot reverse already submitted usage.
- **Blank Soul view** — Check graphics acceleration and WebGL 2 support, then reopen CUEFORM. Studio and Spectrum remain usable.
- **No Python launcher** — Install [64-bit Python](https://www.python.org/downloads/) or run the installer with an existing compatible `python`. For an offline demo only, open `Engine/CUEFORM.html` directly.
- **Moving computers** — Extract a clean copy and rerun the installer. Keep saved analyses separate and never upload your Runtime folder.

## Optional source installation

To use the local Python engine and optional provider tools in a browser, download the [current source ZIP](https://github.com/daniellawrencekilgore/CUEFORM/archive/refs/heads/main.zip). The Mac startup fixes are in this branch. The source archives attached to v4.3.2 predate those fixes. The steps below apply only to source installations.

Extract the ZIP into a writable folder. Use 64-bit Python 3.11 or newer, with NumPy and SciPy wheels available for your system. Chrome is recommended for folder selection. Soul needs WebGL 2 and graphics acceleration. The installer creates a private Python environment in the project folder. Keep the whole folder together. Installation creates the app icon in that folder. Nothing is pinned automatically. The studio opens in a browser tab with the same icon.

### macOS from source

In Terminal, change to the extracted folder containing `Install.py` and run the following commands. You can type `cd ` and drag the folder into Terminal to insert the path.

```sh
python3 Install.py
open CUEFORM.app
```

The installer creates **CUEFORM.app** in this folder. Double-click its purple icon in Finder, or drag the icon to the Dock to pin it. Keep the app in its folder. If the launcher is unavailable, run `bash "OPEN CUEFORM.command"` in the same folder and leave Terminal open while working. CUEFORM opens Chrome when installed in Applications, or falls back to your default browser. The launcher is built locally and is not a signed or notarized distribution. Review the scripts before running them.

### Windows from source

In a terminal in the extracted folder, run `py -3 Install.py` (or `python Install.py` with a compatible Python). Double-click the purple **CUEFORM** shortcut created in the extracted folder. You can copy that shortcut to your desktop. If you move the folder, run the installer again. **OPEN CUEFORM.cmd** is the fallback.

## Project map

| Location | Purpose |
| --- | --- |
| `desktop/` | Standalone window, packaging and offline launch test |
| `Engine/CUEFORM.html` | Browser app, Web Audio mixer, visualizations and built-in demo |
| `Engine/qstudio.py` | Local server, analysis orchestration and cache |
| `Engine/advisor.py` | Provider authentication checks and one-shot requests |
| `Engine/spectral.py` | Local signal analysis, expression interpreter and rendering |
| `tests/` | Automated tests and offline benchmark |
| `benchmarks/`, `docs/` | Profiling tools, results and flame graphs |

Run `Runtime/bin/python -B -m unittest discover -s tests` on macOS or `Runtime\Scripts\python.exe -B -m unittest discover -s tests` on Windows for offline checks. The optional browser tests require Node, Chrome and playwright-core. They run with no AI calls. See [measurements and reproduction instructions](docs/PERFORMANCE.md).


## License and contributions

Copyright © 2026 Daniel Kilgore. All rights reserved except as expressly granted.

CUEFORM is source-available under the [CUEFORM Software License v1.0](LICENSE). It is free to use and has restrictions on redistribution. It is not open source.

| What you want to do | Permission |
| --- | --- |
| Make a paid mix, release your own music or teach with CUEFORM | Allowed. CUEFORM takes no royalties or ownership. You need rights to the material you use. |
| Study the source, make private changes, use it within a studio, fork on GitHub or propose a change | Allowed under the license and applicable GitHub terms. Keep notices intact. |
| Share a review, tutorial or link to the official download | Allowed. Make it clear who made the app. |
| Mirror the ZIP, publish a modified build, sell or rebrand the app, or run it as a third-party service | Get prior written permission, even for free redistribution. |

Read the full terms above or open **How it works → License & Legal** offline. Licensing requires no registration, acceptance tracking or data transfer. The app's local storage and optional AI connections are described under [providers and privacy](#optional-providers-and-privacy).

[Branding policy](TRADEMARKS.md) · [Contributing](CONTRIBUTING.md) · [Third-party notices](THIRD-PARTY-NOTICES.md) · [Request permission](https://github.com/daniellawrencekilgore/CUEFORM/issues)

Contributors keep copyright and grant rights for future releases, including commercial versions. Review section 6 of the license before submitting. Third-party terms and rights protected by law remain in effect.
