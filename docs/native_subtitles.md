# Native subtitles · 0.5.2

Start the patched Disc 1 GDI in a Dreamcast emulator, or use the workspace launcher for muted Flycast. The game draws subtitles itself. Remove the previous version's optional caption pair from any separate test profile before switching versions. Keep VMU backups. Disc changes should use this same version on all three discs.

## What is on disc

The original 1ST_READ.BIN is identical on all three source discs. The local source builder checks its SHA-256, every patched instruction and the empty sector range before placing an expanded executable at LBA 46000. It changes only the boot file's ISO directory extent and length in both byte orders. The old executable remains at its retail location as unused bytes. AFS directories, movie packets, encoded audio, the IP boot sector and both low-density tracks remain untouched by the renderer. UI replacement tiles are applied separately. Sector numbers describe local builds. The DCP patcher can repack the filesystem.

The new entry point copies a 124,236-byte payload with the program, font, subtitle table and prompts to 0x8cfc9700 through the uncached alias before the original BSS clear. Startup resumes at 0x8c0bd2c0. The heap initializer's reference at 0x8c027e00 now points to a dedicated bound in alignment padding at 0x8c0fc414. This reserves 128 KiB for the hook plus a small alignment gap within 16 MiB of main RAM. The remaining SDK heap starts at 0x8cfe9700.

## PowerVR overlays

The renderer leaves the stock display-buffer service intact. The two scene submission paths use the function pointer at 0x8c0c8750. The replacement saves PR, MACH and MACL, appends overlay polygons, restores the registers and tail-calls the original routine at 0x8c0e4d00. This puts the overlays in the same scene as the game graphics, before the SDK closes the lists. Flycast can render them with Full Framebuffer Emulation off.

The SH-4 sends a translucent textured strip with four vertices per rectangle. It submits 32-byte packets through the store queues, with both QACRs set to 16 as in the SDK. The renderer checks the active list table and the aligned TA cursor at 0x8cf88508 before appending at most six strips (960 bytes). It advances the SDK cursor so even a frame that originally had an empty translucent list gets a proper list terminator. The renderer uses nearest sampling, source alpha, no depth writes and an always-pass depth test. It encodes positions and UVs with integer instructions to preserve the game's FPU state.

The SDK's 8 MiB allocator initialization at 0x8c0f9a7a now reserves the top of each heap before it creates free lists. The boundary between banks remains 0x400000. The renderer checks both heap sizes and the second bank base at runtime. The following addresses are offsets in the linear texture aperture at 0xa4000000.

| VRAM offset range | Use |
| --- | --- |
| 0x3e0000–0x3fffff | Two 512 × 64 ARGB4444 caption textures |
| 0x7f4000–0x7f7fff | Two 64 × 64 extensions for lines wider than 512 pixels |
| 0x7f8000–0x7fffff | One 256 × 64 texture containing the X and Press A prompts |

The renderer uploads a caption only when the selected page changes. It alternates slots so the previous scene can finish sampling the old page. It submits fresh geometry on every scene where a cue or button is active. Opaque black is 0xf000. Transparent pixels use zero. The compiler rejects a line exceeding 576 pixels including padding. The longest line in this build is 572 pixels.

## Timing and layout

The movie decoders occupy the first two ADX slots. Independent voices use the other three. Handle records start at 0x8c10da74, stride 0xa4. Decoder records start at 0x8cf647b8, stride 0x9c. The hook validates the record pair and playback state before matching 44.1 kHz sample totals and searching for the active time interval. A lead estimate of 8,192 samples compensates for decode buffering. The first matching active channel has priority.

Two movie durations overlap other recordings. The stream file sizes distinguish them. For ten ambiguous voice totals, the code checks the archive-relative sector in the stream record first. It falls back to the first encoded word in the ADX ring only when the match is unique. Repeated clips with identical captions may resolve to the same table entry.

The 214 captioned recordings have 1,482 visible source cues. EBA_000 and E15_048 share the same duration and the same opening report caption. They use one decoder entry and one page, indexed under EBA_000. The compiled table holds 213 entries and 1,490 timed pages. Source row IDs stay intact. The 22 px proportional font has antialiased white letters with a rounded two-pixel black outline. The compiler pads each glyph by two pixels on both sides and records a coverage bit plus three grayscale bits per pixel. The renderer combines the adjacent glyphs' outlines before writing a cell. Existing advances, cue times and line breaks are unchanged. Captions use at most two centered 26-pixel lines. The opening date sits above the Japanese date in the original film so both remain visible. See [page map](../work/ui/native_pages.json) for page ID, clip, one-based source row, start and end sample, and lines. Scenes provides the searchable text.

## Control guide

A small yellow **X** in the upper right means the controls guide is available. Tap Dreamcast X (Square on the project PS4 mapping) to open it. In Kiyotake's Room the next press switches from analog to D-pad instructions, and a third closes the guide. Scenes with one page close on the second press. The guide already displays its own X.

The 16 address literals for the original guide handler at 0x8c02551e point to a short SH-4 routine at 0x8cfc9724. It sets a flag at 0x8cfc9738 and jumps to the original handler with its arguments and return address intact. On each scene submission the renderer consumes the flag once. It draws a 28 × 28 ARGB4444 icon at (580, 32) only when the game polled the guide, X input is enabled (0x8c73794c is zero), and the guide is closed (0x8c70f9ac is zero). The game still controls opening and closing the guide. The extra call path and texture uploads need console testing.

Muted Flycast verification on Disc 1 covered Kiyotake's Room and the photo. All 616 opaque pixels matched the generated icon before and after opening the guide. The corner icon was absent on both stick and D-pad pages.

## Dive Tuning

Tap Dreamcast **A** when the yellow button appears. The prompt stays visible throughout the game's confirmation stage, including when the image wobbles. The original timing and scoring still apply. No controller input is generated.

The renderer checks gameplay mode, the active scene record and its update callback before reading the stage. The three callbacks at 0x8c01e8b4, 0x8c01e98e and 0x8c022754 call the shared routine at 0x8c01a660. Stage 8 polls the transition at 0x8c01aa06. In the opening scene, condition 5 at 0x8c0387bc checks the new A press. Retry stage 7 and accepted stage 9 both hide the prompt. The 140 × 48 ARGB4444 graphic starts at (250, 340), above the normal subtitle rows. It uses the same transparent texture format as the captions.

Host tests check all 11 stages, the three callbacks, an unrelated scene, inactive gameplay and invalid pointers. The game still owns every input and transition.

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

The compiler rejects stale tables. The host replay maps the renderer's hardware accesses to arrays and checks page selection, output bounds, repeated cues, alternate decoder slots, fallback signatures and stop behavior. It passed 3,824 page renders and 580 clip/channel combinations. The disc checker compares the full retail and rebuilt tracks in blocks, verifies regenerated parity and requires every SFD and ADX extent to fall entirely within byte-identical sectors.

## Verification

Each disc boots the same 1,203,040-byte executable with SHA-256 `f701e8ade629f14944be83f306a3659963300d49645558ac748349ec5605ca2d`. Host replay decodes the polygon packets, samples the uploaded textures and checks their pixels against an independent mask for all 3,824 decoder and page combinations. Each case also repeats with the same sample position, verifying that geometry is redrawn without a redundant upload.

The keyword change uses two existing draw modes in the original executable. B005 uses one 160 × 40 sprite on E02_139. B023 uses two 80 × 40 sprites on E02_140 for clear and blurred states. The patch checks the old bytes before changing the mode and count at 0x8c083bf2 and 0x8c083cee and the source rectangles at 0x8c083614 and 0x8c0836fc. Selection behavior still needs a live check.

All three local 0.5.2 GDIs booted in muted Flycast with Full Framebuffer Emulation off. Memory readback checked the renderer entry code, the two keyword IDs, draw modes and source rectangles after initialization. Flycast showed X coordinates of 533 for B005 and 121 for B023 after the game's position adjustment. This test stops during startup. It does not exercise those scenes.

### 0.5.1 gameplay tests

On Windows, muted Flycast v2.7-1-g44e4c7b50 booted all three local GDIs with default rendering and Full Framebuffer Emulation off. Discs 2 and 3 reached the Continue menu. The following gameplay checks used Disc 1 at 640 × 480 and captured the displayed window.

- The opening date and all 48 pages of E00_000 appeared. Across 265 samples from that movie, all 1,643,211 opaque text and outline pixels matched the expected RGB values, including the part of long lines beyond 512 pixels.
- After about 30 seconds idle at the hospital bed, the game played E00_003 as standalone investigation audio on channel 4. The two captions appeared in order and cleared. All 27,690 opaque pixels across nine samples matched. One disposable Flycast process stalled during shutdown after this test and was stopped with its VMU idle.
- In Kiyotake's Room, the X prompt disappeared on both guide pages and returned when the guide closed. In Dive Tuning, X and Press A appeared together. All 616 opaque pixels of X and 3,285 of Press A matched the icon textures. The first window timed out, then pressing A in the next window advanced the game.

### Earlier framebuffer tests

Muted Flycast captures from Disc 1 of 0.2.1 show the date above the original lettering, a bright scene and two lines on a darker scene. Across all three discs, 126 SFD and 251 ADX entries including duplicates matched the original recordings byte for byte.

The same session continued into investigation dialogue on channel 4. The first cue changed to the second cue and cleared over the stationary scene.

The [raw xdelta comparison](patch_sizes.json) covers the historical builds 0.1.0 and 0.2.0. Earlier builds are stored as DCP files.

## Limits

Real hardware has not been tested. The SDK has 128 KiB less main memory and 176 KiB less texture space. Verify allocation under heavy texture loads, boot relocation, store-queue timing, translucent ordering and texture upload costs on a console. Observed free texture space can fall to 8 KiB in the first bank. If the heap layout or TA pointer checks fail, the overlay skips that scene. Long sequences, overlapping voices, disc swaps, skips, full routes and editorial review still need broader testing. The original recordings retain their Japanese voices and writing baked into the video.
