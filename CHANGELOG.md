# Changelog

## 0.5.5 · 2026-12-30 · Dreamcast intro fix

- A console tester confirmed the [Disc 1 layout fix](docs/disc1-intro.md) worked after reporting missing intro music and a freeze before the menu. Disc 1 matches the test build exactly. Discs 2 and 3 use the same layout approach and still need console testing.
- All three discs keep the original archive and sound driver positions. The English files, VGA support, VMU messages and recordings are unchanged from v0.5.4.
- In Retro Trans Automatic, select the standalone Track 3 BIN for each disc. Use the Japanese original or the exact v0.5.4 GDI track. A matching GDI needs no CUE. Manual xdelta patches are also available.

## 0.5.5-test.1 · 2026-12-30 · Disc 1 console layout test

- A console tester reported missing intro music followed by a freeze before the title menu with v0.5.4. The original works on their console. This [diagnostic prerelease](docs/disc1-intro.md) keeps the English v0.5.4 game files and restores the original archive and sound driver locations.
- Choose one manual xdelta patch for the Japanese Disc 1 Track 3 or the published English v0.5.4 Track 3. Both produce the same test image. Discs 2 and 3 and the stable Automatic release remain at v0.5.4. The cause and hardware result are still open.

## 0.5.4 · 2026-12-23 · English VMU messages and VGA support

Includes full patches for all three Japanese Dreamcast discs and upgrades from the corresponding public v0.5.2 GDIs. This release includes the local v0.5.3 video changes described below.

- Added 480p VGA support on all three discs. Choose the VGA cable before booting. The same images still support TV output.
- Translated all 28 scrolling VMU messages across nine conversations on all three discs. The English strips use a proportional pixel font with the original arrows, scroll widths and timing.
- Preserved the 18 VMU animation images, including the logo and pulse traces. No additional runtime memory is required.
- Added [disc readback checks and a preview](docs/editing.md#vmu-dialogue). Verified one display sample per message on each disc in muted Flycast. Physical VMU readability and story triggers still need playtesting.

## 0.5.3 · 2026-12-23 · Local VGA test build

- Added 480p VGA output to all three Dreamcast discs using the supplied VGA/NTSC Patch Beta Release 1. The same discs retain standard TV output.
- Added separate muted VGA launchers and a Flycast video timing check. Start with `Play Disc 1 VGA.cmd` and boot fresh after changing cables.
- Verified the video changes against the supplied executable and preserved the v0.5.2 PowerVR renderer, text, keyword fixes and original recordings. Tested all three VGA boots, the opening subtitle and Disc 1 TV output in Flycast. [Hardware checks remain pending](docs/vga.md).

## 0.5.2 · 2026-12-22 · Office computer, keywords and newspaper layout

Includes full patches for all three Japanese discs and upgrades from the corresponding English v0.5.1 GDIs. Addressed the four reports in [issue #3](https://github.com/retro-trans/es/issues/3).

- Translated the office computer homepage and both Exit button states on all three discs.
- Changed the two affected keyword animations to draw “Killer” and “Melon bun” as whole words. Their positions and event IDs stay the same.
- Reflowed all six newspaper pages into columns with a maximum line width of 188 texture pixels. The English wording and photographs are unchanged.
- Added a two-line native caption for the emergency dive report at the start of two movie variants. The original audio and video are unchanged.
- Added disc readback tests and optional texture previews. The affected scenes still need in-game review, including a CRT readability check.

## 0.5.1 · 2026-12-22 · PowerVR subtitles and button prompts

- Added full patches for all three Japanese discs and upgrades from the corresponding v0.5.0 GDI sets.
- Moved movie captions, investigation dialogue, the controls guide X and the Dive Tuning A prompt to the game's translucent PowerVR list. This addresses [missing captions in Flycast](https://github.com/retro-trans/es/issues/1) with Full Framebuffer Emulation off.
- Preserved subtitle timing, outlined proportional text, controller logic and all original media. The SDK now reserves 176 KiB of texture memory. Console performance and full-route memory use still need testing.
- Added packet and texture replay tests, a Windows Flycast window capture command and an optional full framebuffer setting for raw captures.
- Fixed analog stick scaling in the Flycast debug tool so it can exercise Dive Tuning.
- Booted all three discs with default Flycast rendering. On Disc 1, verified the opening captions, standalone hospital dialogue, both guide pages and the Dive Tuning confirmation window.
- Applied all three local DCP patches to original Japanese CUE/BIN sets and checked the rebuilt game files, boot code and CD audio. See the [renderer tests and limitations](docs/native_subtitles.md#verification).

## 0.5.0 · 2026-12-21 · English translation for all three discs

- Published the [first full Dreamcast patches](https://github.com/retro-trans/es/releases/tag/v0.5.0) for the Japanese T45501M v1.001 CUE/BIN sets. The English build uses the game files tested in 0.2.3.
- Included native movie and investigation subtitles, English interface graphics, the X guide indicator and Dive Tuning A prompt. The original audio and video are preserved.
- Added a standalone scene index with all 1,480 visible cues. Rebuilt the index from the public source archive and verified it against the release download.
- Added English export validation and release checks against the original disc fingerprints, game files, boot code and CD audio. Full human proofreading, all routes, disc changes and real hardware remain unverified.

## 0.2.3 · 2026-12-21 · Controls guide

- Added a small yellow X in the upper right when the game accepts the guide button. Press Dreamcast X (Square on the project's PS4 mapping). The prompt hides while the guide is open and returns when it closes if help is still available.
- Routed the game's 16 guide references through a native SH-4 routine. Controller input, guide pages, Dive Tuning timing and recording data are unchanged.
- Added pixel tests for consecutive frames, both guide pages, pause, close and scene exit. Real Dreamcast performance remains untested.
- Verified both guide pages in two views of Kiyotake's Room in muted Flycast. All 126 SFD and 251 ADX entries matched the originals. Verified the three 0.2.2 DCP backups against their previous builds.

## 0.2.2 · 2026-12-21 · Dive Tuning prompt

- Added a yellow A button with outlined white text during the Dive Tuning confirmation window. Tap Dreamcast A when it appears. Timing, controller input, scoring and the original recordings are unchanged.
- Tested visibility across all 11 stages of the routine, three Dive Tuning handlers and an unrelated scene. The preview uses a captured frame with the confirmation state simulated in the host test. Live timing and real Dreamcast performance remain unverified.
- Allowed builds in a fresh version directory while an older disc is mounted. Existing output directories retain the emulator guard.
- Verified the original 126 SFD and 251 ADX entries across all discs. Reconstructed the three 0.2.1 executables and 18 changed archives from the local DCP backups. Retired the old images after Flycast exited.

## 0.2.1 · 2026-12-21 · Outlined subtitles

- Replaced the black bars on movie and investigation subtitles with antialiased white type and a two-pixel black outline. Transparent pixels preserve the underlying picture.
- Moved the English date above the date embedded in the original film. Kept existing timing, text, line breaks and original audio and video.
- Added reference-mask checks for all 3,822 host replay cases, including adjacent letters and partial pixel pairs. Real Dreamcast rendering and performance remain untested.
- Verified that all 126 movie and 251 audio entries across the three discs match the retail data. Archived 0.2.0 as three local DCP patches and verified reconstruction of the executable on each disc and all 18 changed AFS archives.

## 0.2.0 · 2026-12-20 · Native subtitles

- Added an SH-4 renderer and embedded the English cue tables and proportional font in the game executable on all three discs. The renderer handles movies and investigation dialogue.
- Switched to the original SFD and ADX data. Removed the Flycast subtitle dependency from playback and the movie encoding steps from the current build.
- Added 1,489 timed display pages for 1,480 cues, a date backing for the opening, and disambiguation of recordings with identical sample counts.
- Added native page maps, synthetic playback regression tests and whole-track validation. See [implementation and limitations](docs/native_subtitles.md).
- Archived 0.1.0 as three local DCP patches. Reconstructed all 31 changed AFS archives from those patches and checked them against the prior images. No public release.

## 0.1.0 · 2026-12-20 · Local English test build

- Indexed the three Dreamcast discs and built local GDI images with in-place AFS replacements and per-disc manifests.
- Added build-time variable-width rendering, 559 English texture IDs, 645 movie cues, 835 Flycast investigation cues and a searchable offline scene index.
- Added an English glossary, source inventory, review reports, UI geometry and in-game captures.
- Added a muted Flycast launcher, input, screenshots, RAM and VRAM inspection, watches, voice preview and matched menu texture reload.
- Fixed a movie stall by realigning MPEG groups and a VMU shutdown issue by exiting from the overlay callback.
- Verified sector boundaries, parity, audio preservation, startup and VMU loading on all three discs. Tested the opening and initial interaction on Disc 1.
- Remaining work includes credits, unclassified assets, full editorial and route review, hardware validation and native investigation subtitles. See [translation notes](docs/translation.md). No public release.
