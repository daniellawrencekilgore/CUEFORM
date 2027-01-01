# Checking the connected browser

## What the automated test covers

The [package workflow](../.github/workflows/connected.yml) builds the allowlisted ZIP, extracts it to a new folder, installs its runtime and opens the generated Mac launcher. It checks the studio can load with scientific audio processing enabled.

A separate test starts the extracted engine with temporary CLI fixtures on its PATH. Chrome selects Astra and Opus in turn. It imports different synthetic calibration signals, verifies the CLI arguments, audio attachment or measurement payload, receives a test program, renders layers and switches to the demo and back. The test fails if **Show layers** makes another analysis call. No personal CLI credentials are passed to GitHub. Fixture results verify the integration protocol only.

## Optional live check for a developer

This test spends account allowance. Run only on a fresh browser installation with permission to send test audio. The live test uses two four-second synthetic signals. It accepts the audio consent prompt for this isolated test tab. No library files are read. It requests one Medium analysis per provider with no review or fallback. Results are saved in the test installation, so use a separate new folder for each run.

1. Install Chrome, Node.js and the two official CLIs, sign in, and verify your access to GPT-6.3 Astra with audio and Claude Opus 5.6. Use the connected browser package in a fresh folder. Open it with the platform launcher.
2. In the repository root install the test dependency using `npm install --ignore-scripts --no-save --no-audit --no-fund playwright-core@1.55.0`.
3. Check that the studio address starts with `http://127.0.0.1:`. Use only the port number after the colon below. Do not copy the private path. Replace 18851 if needed.

macOS

```sh
CUEFORM_TEST_PROVIDERS=synthetic-audio-only node tests/connected.cjs --live 18851
```

Windows PowerShell

```powershell
$env:CUEFORM_TEST_PROVIDERS='synthetic-audio-only'
node tests/connected.cjs --live 18851
Remove-Item Env:CUEFORM_TEST_PROVIDERS
```

Expect a confirmed model ID and one request per recording. A passing test does not measure source isolation quality on music. Do not commit provider transcripts, credentials, personal recordings or saved analyses.
