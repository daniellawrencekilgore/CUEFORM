# Performance notes

Measurements on one shared Windows machine. These are elapsed times unless marked otherwise. Independent rows overlap and must not be added together. The original build used embedded files and opened a longer arrangement. Public Afterglow and the private recording have different startup workloads.

## Ranked by impact on a new listener

| Priority | What changed | Before | After | Evidence and scope |
|---|---|---:|---:|---|
| 1 | Launch service while loading scientific modules in parallel | 3,056 ms | 160 ms | Median of three fresh processes to browser-open request only |
| 1 | Split private assets out of HTML, bounded parallel decoding, shorter arrangement, defer GPU | 5.63 s | 1.85 s | Three Chrome page loads, median, same eight source files. A second optimized batch measured 1.43 s. |
| 1 | Standalone public demo | 35.32 MB original document | ~159 kB | New generated example, no third-party recording. Median 3.16 s to ready on three loads under load. |
| 1 | Launch without a duplicated long arrangement | Up to ~471 MiB additional stereo PCM | Zero extra extended PCM until selected | Analytical estimate for 7 × 200.2 s × 44,100 × 2 × 4 bytes, not measured RSS |
| 2 | Offline synthetic single pass, 33 s | 5.197 s | 1.805 s | One controlled comparison of the combined changes. Rendered 25+33 s before, 33 s after. Both maximum errors 8.94e-8. |
| 2 | Three-minute stereo DSP profile, eight layers | 68.93 s | 59.99 s | Mean of three profiles, fixed existing program, no provider time. All output hashes identical. |
| 2 | DSP process CPU and mean sampled peak working set | 66.28 s / 454.8 MiB | 55.58 s / 448.0 MiB | Five-millisecond sampling requested. Paging and concurrent work affect readings. |
| 2 | Local browser filters, stereo / mono / center | 466 / 446 / 370 ms | 416 / 418 / 359 ms | Fixed frequency weights, reduced mono allocations. Four-second Node fixture, five paired runs, median. Retained outputs matched byte for byte. |
| 2 | Short analysis, six seconds | 1,790 ms | 717 ms | Local simulated provider, three layers, includes avoiding duplicate render |
| 2 | Merge/check 75 s, seven layers | 751 ms / 53.63 MiB | 319 ms / 22.09 MiB | Chunked error check and shared correlations. Traced Python allocations. |
| 2 | Stream 75 s, seven stereo layers | 234 ms / 25.24 MiB | 143 ms / 2.00 MiB | Null writer, bounded serialization. Traced allocations. |
| 3 | Scripted browser CPU workload | 2,627 ms | 281 ms | One Chrome profile, 9.35× faster synchronous JavaScript. Excludes GPU presentation, providers, startup and export. |
| 3 | A/B change and same-waveform redraw | 9.99 / 6.28 ms | 0.38 / 0.05 ms | Reused waveforms, synchronized effective levels and retained remix controls |
| 3 | Playing Studio frame and slider handler | 1.273 / 0.302 ms | 0.030 / 0.041 ms | Update changed values and affected channel only |
| 3 | Paused Studio and Spectrum work | 1.42 / 5.21 ms | ~0.001 / below clock resolution | Skip clean frames |
| 3 | Spectrum 80-row draw | 6.67 ms | 1.67 ms | Reduced repeated drawing |
| 3 | Soul steady readback | 27.3 ms | 25.7 ms | Adaptive mesh, 19/60 probe points still hit. First-use setup is deferred. |
| 3 | View-switch dispatch | 21.54 ms | 0.12 ms | Layout moved to next frame. Does not measure time until pixels appear. |
| 4 | Warm HTML generation | 62.74 ms / 67.37 MiB | 0.20 ms / ~0.002 MiB | Same large fixture, subsequent requests only, no network |
| 4 | Similarity distance tile and median filters | 134.22 / 106.01 ms | 12.15 / 19.84 ms | Eight paired numerical microbenchmarks, median |
| 4 | Full feature block and frequency-only block | 151.59 / 150.79 ms | 62.90 / 8.43 ms | Compute only feature families referenced by the program |
| 4 | Eight-layer scoring | 35.56 ms | 28.93 ms | Paired kernel timing |
| 4 | Interior frame view preparation | 5.24 ms | 0.072 ms | 30 s view setup only. Boundary-only padding avoids a ~60.56 MiB full stereo copy at 180 s. |

The full DSP passes varied with system load. One run regressed from 78.69 to 85.12 s. A repeat went from 64.06 to 45.63 s. The mean includes both and a third run. The profile covers measurement, context, rendering and evaluation, excluding CLI wait, imports, and cache I/O. It measures the local engine before the additional single-pass orchestration shortcut. No universal 10× claim is supported.

## Flame graphs

![CPU work by browser function](browser.svg)

![Elapsed DSP stages and sampled memory](dsp.svg)

Width represents measured time. The DSP graph groups stages and reports process memory separately. No private recordings or user profiles are bundled.

## Functional checks

- Original previously left the remix sliders visible. With Low rider, all seven faders now read 100 on A. B restores 106, 78, 56, 113, 63, 75 and 45. The selected channel updates too.
- Checked Studio playback, section seek, Spectrum, bass picking, inspector, weave/unfold, themes, resize, shortcuts, export, Score & FX undo, and reselecting after Demo and reload.
- Checked installer in a folder with spaces and reran it. Cache validation, duplicate servers, requests during active processing, cancellation and install-specific reconnection have dedicated server code or tests. Direct media reads are capped while streaming. Double export is guarded.
- Claude now verifies the returned model ID. Sonnet changed from 5.5 to 5.6. Live Medium calibration with two synthetic tones returned two estimates from each provider, with no fallback. Sonnet 5.6 took 19.41 s, Opus 5.6 took 12.38 s, and Astra took 13.53 s. Maximum reconstruction error was 1.20e-7 or below. These are connectivity checks, not a quality ranking or a provider speed benchmark.
- The provider can still dominate latency. Overlap, muted instruments and short passages remain difficult. No improvement in musical isolation is inferred from equal sample hashes.

## Reproduce

From the repository root with the installed runtime, run `Runtime\Scripts\python.exe tests\benchmark.py` and `Runtime\Scripts\python.exe -B -m unittest discover -s tests`. The first uses a deterministic synthetic input and substitutes a known model response.

For browser testing install Node and Chrome, then `npm install --no-save --package-lock=false playwright-core`. Use a Python environment containing the requirements on PATH. Run `node tests/browser.cjs` and `node tests/interaction.cjs`. For a profile, run `node benchmarks/profile.cjs Engine/CUEFORM.html after`. Run the same command against a baseline file with the final argument `before`, then `python benchmarks/flame.py`. Keep both JSON outputs in your current directory. These tests use no provider calls.

Exact private-song profiles require the original audio and the same separation program. Neither is included. Timing depends on CPU, GPU, browser settings, machine load and the chosen recording.

