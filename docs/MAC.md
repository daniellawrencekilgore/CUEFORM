# Opening CUEFORM on a Mac

## Try it in your browser

[Download CUEFORM-Browser.html](https://github.com/daniellawrencekilgore/CUEFORM/releases/download/v4.3.2/CUEFORM-Browser.html) from the official 4.3.2 release. Open the downloaded file in Chrome on your Mac. You can drag the file from Downloads into a new Chrome tab. Keep the file in a stable location if you want to reuse local browser data.

You can play Afterglow, try the mixer, import audio, use local filters and export a WAV without installing the desktop app. The standalone HTML file cannot connect to Codex or Claude Code. Saved data is separate from the desktop app and depends on your browser. Export your work before leaving.

## Why the Mac app may be blocked

The 4.3.2 desktop ZIPs for Apple silicon and Intel Macs have an ad hoc signature. They have no Apple Developer ID Application signature or Apple notarization ticket. The fact that the app runs in a build test does not establish that Gatekeeper will accept a download.

If you see **“CUEFORM” Not Opened** and **“Apple could not verify…”**, select **Done**. Apple could not verify the app. This warning alone does not establish whether the app contains malware. [Apple explains the different warnings here](https://support.apple.com/en-us/102445).

**If macOS reports detected malware, damage or tampering, or your download doesn't match its checksum, stop.** Do not open that copy. Never disable Gatekeeper or remove quarantine attributes. On managed Macs, follow your administrator's policy.

## Check the desktop download

Only use the [official release](https://github.com/daniellawrencekilgore/CUEFORM/releases/tag/v4.3.2). Choose Apple menu → About This Mac. Use **arm64** for an Apple chip or **x64** for an Intel processor.

If you downloaded the ZIP into Downloads, run the matching command in Terminal and compare the entire result with [SHA256SUMS.txt](https://github.com/daniellawrencekilgore/CUEFORM/releases/download/v4.3.2/SHA256SUMS.txt).

```sh
# Apple silicon
shasum -a 256 "$HOME/Downloads/CUEFORM-Mac-arm64.zip"
# Intel
shasum -a 256 "$HOME/Downloads/CUEFORM-Mac-x64.zip"
```

A matching hash confirms that the bytes match the listed release. It does not certify the publisher or prove the software is safe. The [browser file has a separate checksum](https://github.com/daniellawrencekilgore/CUEFORM/releases/download/v4.3.2/CUEFORM-Browser.html.sha256).

## Desktop verification status

The released Mac app did not pass Gatekeeper assessment. The Intel distribution check also reported an internal XProtect error. That diagnostic is inconclusive. Keep the desktop app closed and use the browser edition while verification remains unresolved. Do not approve a security exception for this build.

For provider support, developers can review the [source installation instructions](../README.md#optional-source-installation). Use the current main branch and run its installer in a fresh folder. It matches Finder’s Python architecture to the installed audio libraries and avoids a network lookup during startup. This requires Python and your own configured provider tools. Read and understand the source before running it.
