# Phenom Universal Symbols: user-supplied visual evidence

For Entropy PR301 and paired QMK PR68. Original recording supplied by Иван as “screen recording with the latest test Entropy and test firmware for Phenom.” This is evidence from the previously delivered test pair, not independently identified publication-head binaries and not a new Mini/Micro test.

## Visible observations

- 03s: About connected device says Phenom / Ergohaven. Firmware metadata says 1.0, package `1.0_phenom_v1.uf2`; those generic UI metadata values do not uniquely identify the flashed UF2.
- Around 12–21s: Modules shows module-specific trackball/touchpad/encoder controls. The obsolete Universal controls are absent from the demonstrated pages.
- 24s: Live Integrations shows the Universal Symbols keyboard-type selector, current value ISO, with ANSI and ISO dropdown choices. This demonstrates placement and displayed value, not persistence through power cycling or protocol readback.
- Later frames show the key picker; no new typing acceptance is claimed from those frames.
- Separate user screenshots: Modules, right trackball selected, without the obsolete Universal controls; Live Integrations with ISO selected; About Entropy showing `0.7 (82418ae5)`, `macOS arm64`, development-build status. These are original user screenshots, not video frame extractions. The displayed commit is the historical base identifier and does not uniquely encode the uncommitted Live-UI feature overlay or prove publication-head execution.

## Build attribution and limits

The user's identification is the latest delivered Entropy/Phenom test pair for this task. The associated retained test lineage is Entropy Live-UI test `6750ca15` (source manifest `6750ca15571c18d6a717fa34dcbd18979d94f35c7f8f3f38f61ffd3b6c93d653`, based on `82418ae52847a1f21f9fe3509ea522b2e3027b5b`) and the full-size `Phenom-Universal-Symbols-Windows-fixed-UF2-test.zip` (SHA256 `8456b59869217b5c20c31a34821739b1aae064dc3d907bdd54717d63e9ae5b04`, based on `8023febafbae2e1c965baf14b8e10d246c25b0fa`). This association comes from the user's latest-test statement plus delivery history; the video itself does not display a unique application build/hash or uniquely identify the flashed UF2. No stronger independent binary attribution is asserted.

Publication heads are separately `0573e98fb44590a2527934a1ba73c70dae5c883b` (Entropy) and `8b69bd0ee231ac00e3bb4c72d00e96141f3ff082` (QMK). The recording does not establish hardware testing of those advanced source trees. Native/host checks and cross-build evidence remain separate.

## Integrity

`phenom-settings-recording.mp4` preserves the supplied original bytes.

- Duration: 35.026667 seconds
- Dimensions: 1200 × 982
- Video SHA256: `818ce62643c1b5312ac37c61153250a44bca391ed482e988007885abce6733bb`
- JPEGs are extracted frames at the named timestamps, not authored mockups.

No production source, feature PR head, accepted test package or reviewer approval state is changed by publishing these evidence files.
