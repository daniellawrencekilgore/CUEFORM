# CUEFORM for Mac

[Download the connected browser ZIP](https://github.com/daniellawrencekilgore/CUEFORM/releases/download/v4.3.3/CUEFORM-Connected-Browser.zip) for Apple silicon or Intel. The browser is the interface. A local Python service connects to your signed-in Codex or Claude Code and processes the audio on your Mac.

## Install once

1. Make sure [64-bit Python 3.11 or newer](https://www.python.org/downloads/macos/) is installed. Use Chrome for folder selection. Install [Codex](https://developers.openai.com/codex/cli/) or [Claude Code](https://code.claude.com/docs/en/setup) if you want AI analysis.
2. Double-click the ZIP to extract it. Move **CUEFORM Browser** to a writable folder where you want to keep it. Open that folder.
3. Open Terminal, type `python3` followed by a space, then drag **Install.py** from Finder into Terminal. Press Return. Setup needs internet access and installs the audio libraries into **Runtime** inside the folder. It sends no recording to a provider.
4. Sign in to your chosen CLI using `codex login` or `claude auth login`. Check with `codex login status` or `claude auth status`. Keep your credentials in the official CLI.
5. Double-click the new **CUEFORM.app** inside **CUEFORM Browser**. This locally created launcher opens the browser. Leave it in the folder. You can drag its icon to the Dock for next time.

If you already use Terminal, run `python3 Install.py` from the extracted folder. Running the installer again in the same folder can repair the launcher without replacing your saved analyses.

## If Codex or Claude Code won’t connect

The [Intel and Apple silicon tests](https://github.com/daniellawrencekilgore/CUEFORM/actions/runs/53186974874) passed with simulated Codex and Claude Code responses. Live analysis with both providers was verified on Windows only.

Open the **CUEFORM Browser** folder in Codex and [paste the troubleshooting prompt](../INSTALL-PROMPT.md#ask-codex-to-check-both-integrations). Codex can check the local launcher, CLI installation and sign-in status. Complete any sign-in yourself. You only need the provider you plan to use.

## Check the connection

Choose **Model**, select a provider and effort and save the choice. Import a recording you have permission to share. Click **Analyze**. **How it works** shows the actual route, including any local result. Check [provider privacy and account requirements](../README.md#optional-providers-and-privacy) before sharing audio.

**Show layers** opens a previously analyzed file without another provider call. New browser installations have their own **Saved analyses** folder. Keep it private. When upgrading, close CUEFORM and copy your own saved .cfa files into the new folder without overwriting existing results.

If only Local is available, check that the studio address starts with `http://127.0.0.1:`. A tab opened directly from an HTML file has no engine. Close that tab and use the launcher. If a CLI is missing, verify its sign-in and restart the local service. A compatible CLI, an eligible account and access to the selected model are required.

## If you downloaded an older native Mac app

The archived v4.3.2 Mac desktop ZIPs lack Developer ID signing and Apple notarization. Both failed Gatekeeper assessment. If macOS says **“CUEFORM” Not Opened**, choose **Done** and leave that copy closed. Apple’s warning alone does not establish whether an app contains malware. [Apple explains its warnings](https://support.apple.com/en-us/102445).

Use the connected browser package linked above. Respect system warnings. If macOS blocks an item, detects malware or reports damage, stop. Do not disable Gatekeeper or change quarantine settings.

To check the browser ZIP in Downloads, run this in Terminal and compare the entire hash with [SHA256SUMS.txt](https://github.com/daniellawrencekilgore/CUEFORM/releases/download/v4.3.3/SHA256SUMS.txt).

```sh
shasum -a 256 "$HOME/Downloads/CUEFORM-Connected-Browser.zip"
```

A matching hash confirms that the bytes match the listed release. It does not certify the publisher.
