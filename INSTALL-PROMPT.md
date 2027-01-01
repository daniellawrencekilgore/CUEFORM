# Set up CUEFORM with an assistant

Review the [free-use license](LICENSE) and [provider data flows](README.md#optional-providers-and-privacy). Share the official link. Copy this into an assistant with permission to download files and run software on your computer.

```text
Install CUEFORM from https://github.com/daniellawrencekilgore/CUEFORM/releases/latest. Check my operating system and CPU. On Windows x64 use CUEFORM-Windows-x64.zip by default or CUEFORM-Connected-Browser.zip if I ask for browser mode. On Mac use CUEFORM-Connected-Browser.zip. For other platforms report the requirements before proceeding.

Verify the ZIP against SHA256SUMS.txt from the same release. Extract into a fresh writable folder and preserve older installations, profiles and saved analyses. Respect OS security controls. Stop and report any security warning. Never disable a protection, remove quarantine or approve an exception.

For Windows desktop, keep the App folder next to CUEFORM.exe and open the executable. No Python installation is needed.
For browser mode, verify 64-bit Python 3.11+ is available. If absent, point me to python.org and ask before installing anything system-wide. On Windows launch OPEN CUEFORM.cmd. On macOS run python3 Install.py in the extracted folder then open the CUEFORM.app it created there. The first setup installs NumPy and SciPy locally. Keep the folder together. Verify the studio uses 127.0.0.1. Never open a standalone HTML file in place of the launcher.

Check the availability of codex login status and claude auth status without exposing account details. Help me connect my preferred official CLI. Let me complete authentication myself. Never request secrets. Do not submit a provider request or upload any media. Verify Afterglow loads, show me where to launch next time, and explain how to choose Model, save the effort and click Analyze. Tell me what goes to each provider and that usage limits may apply.
```

## Ask Codex to check both integrations

The [Intel and Apple silicon tests](https://github.com/daniellawrencekilgore/CUEFORM/actions/runs/53186974874) passed with simulated Codex and Claude Code responses. Live analysis with both providers was verified on Windows only.

If either provider fails, open your extracted **CUEFORM Browser** folder in Codex and paste the prompt below. If you only use one provider, name it in your request.

```text
Please set up or troubleshoot the Codex and Claude Code integrations for CUEFORM on this computer. Use the existing installation and preserve my recordings, settings and saved analyses.

Check that CUEFORM opens through its launcher, the local audio engine is running, and the launcher can find each CLI. On Mac, compare the paths available from Finder and Terminal. Check the installed versions and sign-in status using codex login status and claude auth status. Keep account details private. Help me install missing tools from their official sources with my approval. Let me sign in myself. Never ask for passwords, tokens or API keys.

Fix local setup problems and help me restart CUEFORM. Respect all security warnings. Ask before making system-wide changes, sending any audio or measurements, or spending provider allowance.

Report each provider separately. Distinguish an installed CLI, a signed-in account and a successful live analysis. If I approve testing, use a different short synthetic signal per provider, disable review and fallback for the test, and verify the actual provider and model under How it works. A cached result or Local only does not verify a live connection. Restore my settings afterward. Tell me what remains unverified.
```
