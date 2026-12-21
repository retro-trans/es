# Native subtitles · 0.5.0

Start the patched Disc 1 GDI in a Dreamcast emulator, or use the workspace launcher for muted Flycast. The game draws subtitles itself. Remove the previous version's optional caption pair from any separate test profile before switching versions. Keep VMU backups. Disc changes should use this same version on all three discs.

## What is on disc

The original 1ST_READ.BIN is identical on all three source discs. The local source builder checks its SHA-256, every patched instruction and the empty sector range before placing an expanded executable at LBA 46000. It changes only the boot file's ISO directory extent and length in both byte orders. The old executable remains at its retail location as unused bytes. AFS directories, movie packets, encoded audio, the IP boot sector and both low-density tracks remain untouched by the renderer. UI replacement tiles are applied separately.

The new entry point copies a 122,968-byte payload with the program, font, subtitle table and prompts to 0x8cfc9700 through the uncached alias before the original BSS clear. Startup resumes at 0x8c0bd2c0. The heap initializer's reference at 0x8c027e00 now points to a dedicated bound in alignment padding at 0x8c0fc414. This reserves 128 KiB for the hook plus a small alignment gap within 16 MiB of main RAM. The remaining SDK heap starts at 0x8cfe9700.

The exit at 0x8c0fc408 of the display-buffer service branches to entry.S. It restores r10 through r14 and saves PR, MACH and MACL around the integer-only C routine. The routine checks the observed 640 × 480 RGB565 configuration and the two framebuffer offsets 0x200000 and 0x600000. It skips transparent pixels. When both pixels of an aligned RGB565 pair are covered, one 32-bit store paints them together. At single-pixel edges it issues a 16-bit store so the adjacent image pixel stays intact. It skips repeat calls for the same displayed buffer. The game redraws the buffer on subsequent swaps.

## Timing and layout

The movie decoders occupy the first two ADX slots. Independent voices use the other three. Handle records start at 0x8c10da74, stride 0xa4. Decoder records start at 0x8cf647b8, stride 0x9c. The hook validates the record pair and playback state before matching 44.1 kHz sample totals and searching for the active time interval. A lead estimate of 8,192 samples compensates for decode buffering. The first matching active channel has priority.

Two movie durations overlap other recordings. The stream file sizes distinguish them. For ten ambiguous voice totals, the code checks the archive-relative sector in the stream record first. It falls back to the first encoded word in the ADX ring only when the match is unique. Repeated clips with identical captions may resolve to the same table entry.

The table holds 212 recordings and 1,480 visible source cues. Long cues flow across 1,489 timed pages. Source row IDs stay intact. The 22 px proportional font has antialiased white letters with a rounded two-pixel black outline. The compiler pads each glyph by two pixels on both sides and records a coverage bit plus three grayscale bits per pixel. The renderer combines the adjacent glyphs' outlines before writing a cell. Existing advances, cue times and line breaks are unchanged. Captions use at most two centered 26-pixel lines. The opening date sits above the Japanese date in the original film so both remain visible. See [page map](../work/ui/native_pages.json) for page ID, clip, one-based source row, start and end sample, and lines. Scenes provides the searchable text.

## Control guide

A small yellow **X** in the upper right means the controls guide is available. Tap Dreamcast X (Square on the project PS4 mapping) to open it. In Kiyotake's Room the next press switches from analog to D-pad instructions, and a third closes the guide. Scenes with one page close on the second press. The guide already displays its own X.

The 16 address literals for the original guide handler at 0x8c02551e point to a short SH-4 routine at 0x8cfc9724. It sets a flag at 0x8cfc9738 and jumps to the original handler with its arguments and return address intact. On each new framebuffer the renderer consumes the flag once. It draws a 28 × 28 RGB565 icon at (580, 32) only when the game polled the guide, X input is enabled (0x8c73794c is zero), and the guide is closed (0x8c70f9ac is zero). The game still controls opening and closing the guide. The extra call path and video memory writes need console testing.

Muted Flycast verification on Disc 1 covered Kiyotake's Room and the photo. All 616 opaque pixels matched the generated icon before and after opening the guide. The corner icon was absent on both stick and D-pad pages.

## Dive Tuning

Tap Dreamcast **A** when the yellow button appears. The prompt stays visible throughout the game's confirmation stage, including when the image wobbles. The original timing and scoring still apply. No controller input is generated.

The renderer checks gameplay mode, the active scene record and its update callback before reading the stage. The three callbacks at 0x8c01e8b4, 0x8c01e98e and 0x8c022754 call the shared routine at 0x8c01a660. Stage 8 polls the transition at 0x8c01aa06. In the opening scene, condition 5 at 0x8c0387bc checks the new A press. Retry stage 7 and accepted stage 9 both hide the prompt. The 140 × 48 RGB565 graphic starts at (250, 340), above the normal subtitle rows. Its transparent pixels skip writes.

The prompt preview is a host replay using a captured Flycast frame and RAM with the stage changed to 8 offline. Host tests check every pixel for all 11 stages, the three callbacks, an unrelated scene, inactive gameplay and invalid pointers. The A prompt still needs live timing and hardware checks. Its 16-bit video writes are confined to the confirmation window.

The DCP patcher can repack the filesystem. Sector numbers here describe the local development images.

## Rebuild and test

Run from the project root with the three original disc folders in work/source, 64-bit Python 3.11, NumPy, Pillow, psutil, Arial Bold and WSL Ubuntu. The optional setup script unpacks Debian's SH-4 GCC and binutils into work/cache/cross. The replay test also uses a host GCC on PATH. Run Python commands without --write first to preview.

    wsl -d Ubuntu -- bash tools/native/setup.sh
    py -3.11 tools/inventory.py --write
    py -3.11 tools/native_subs.py --write
    py -3.11 tools/test_captions.py --write
    py -3.11 tools/vwf.py --write
    py -3.11 tools/qa.py --write
    py -3.11 tools/build.py --write
    py -3.11 tools/package_local.py --write
    py -3.11 tools/check_disc.py

The compiler rejects stale tables. The host replay maps the renderer's hardware accesses to arrays and checks page selection, output bounds, repeated cues, alternate decoder slots, fallback signatures and stop behavior. It passed 3,822 page renders and 578 clip/channel combinations. The disc checker compares the full retail and rebuilt tracks in blocks, verifies regenerated parity and requires every SFD and ADX extent to fall entirely within byte-identical sectors.

## Verification

Each disc boots the same 1,201,760-byte executable with SHA-256 `ea2ac991b393f3b508207ec9980802e84de22ab238470913954f95b4a44b6ad9`. Host replay builds an independent pixel mask from the padded glyphs and checks white, black, gray and transparent pixels against the renderer for all 3,822 cases.

Muted Flycast captures from Disc 1 of 0.2.1 show the date above the original lettering, a bright scene and two lines on a darker scene. Across all three discs, 126 SFD and 251 ADX entries including duplicates matched the original recordings byte for byte.

The same session continued into investigation dialogue on channel 4. The first cue changed to the second cue and cleared over the stationary scene.

The [raw xdelta comparison](patch_sizes.json) covers the historical builds 0.1.0 and 0.2.0. Earlier builds are stored as DCP files.

## Limits

Real hardware has not been tested. The smaller heap, video-memory writes in the display service, cache behavior at boot and relocation of the boot file need console validation. Unsupported framebuffer modes intentionally skip drawing. Long recording sequences, preloaded clips, overlapping voices, disc swaps and skip behavior need wider gameplay testing. Full-route timing and English editorial review are still open. The original recordings retain their Japanese voices and any writing baked into the video.
