# es — translation project

An English fan translation of **es** for the Sega Dreamcast. It covers all three discs of the Japanese release **T45501M, V1.001**. The game draws subtitles during movies and investigations while the original Japanese voices and video play unchanged.

## Contribute

Join the [Retro translation Discord](https://discord.gg/nZBZfTDfCP) to help proofread or playtest. You can also [report an issue](https://github.com/retro-trans/es/issues). Include the disc, scene, emulator or hardware, and the action that led to the problem. For a translation correction, include the recording ID and time from the scene index. Please keep spoilers out of issue titles.

## Play it

[Download es English v0.5.5](https://github.com/retro-trans/es/releases/tag/v0.5.5) for all three Japanese Dreamcast discs. This release addresses [missing intro music and a freeze before the menu](docs/disc1-intro.md) on a Dreamcast. The console tester confirmed the Disc 1 fix worked. If you already have the working Disc 1 layout test, keep it and patch Discs 2 and 3.

All three discs now support 480p VGA output and display 28 scrolling VMU messages in English. To play in VGA mode, choose the VGA cable before booting. TV output remains available on the same discs. Use a VGA-compatible display on a console. See [VGA support](docs/vga.md) for testing limits.

**Flycast** · Leave Full Framebuffer Emulation off. Movies, investigation dialogue and button prompts use [PowerVR textured polygons](docs/native_subtitles.md). Boot the new disc fresh. An old emulator save state can retain the previous renderer.

### Apply

**GDI users need no CUE.** Supply your own game. Use one patch per disc. Each requires a standalone MODE1/2352 Track 3 BIN of 1,185,760,800 bytes at file offset zero. Check the source and output SHA-256 values in [BUILD-MANIFEST.json](https://github.com/retro-trans/es/releases/download/v0.5.5/BUILD-MANIFEST.json). CHD, CDI and 2048-byte tracks are unsupported as direct inputs.

1. Back up your VMU and copy each complete disc folder. Keep the originals.
2. Open **Automatic** in [Retro Trans for Windows](https://github.com/retro-trans/retro-trans-tools/releases/latest). Select **Track 3 itself** from the original folder, usually `track03.bin` for GDI or `(Track 3).bin` for CUE/BIN. Selecting a descriptor or using the DCP tab can lead to the older release.
3. Choose **Latest** and confirm the disc number and **0.5.5**. Patch to a new BIN. Replace only Track 3 in the copied folder, keeping the exact filename listed in the descriptor. Leave the descriptor and first two tracks alone. Repeat for each disc.
4. Boot the copied Disc 1 GDI or CUE fresh and switch discs when prompted. Compatibility with every existing save is unverified.

**Manual installation** uses xdelta3. Choose the full patch for a clean Japanese track or the upgrade for the matching English v0.5.4 GDI track produced by Retro Trans. Check [download hashes](https://github.com/retro-trans/es/releases/download/v0.5.5/SHA256SUMS.txt). For a clean Disc 1, run `xdelta3 -d -s track03.bin es-English-v0.5.5-Disc1-Track03.xdelta patched.bin`, then install the resulting BIN as in step 3.

| Disc | Japanese T45501M V1.001 Track 3 | English v0.5.4 GDI Track 3 |
| --- | --- | --- |
| 1 | [Full patch](https://github.com/retro-trans/es/releases/download/v0.5.5/es-English-v0.5.5-Disc1-Track03.xdelta) | [Upgrade](https://github.com/retro-trans/es/releases/download/v0.5.5/es-English-v0.5.5-Disc1-Track03-from-v0.5.4.xdelta) |
| 2 | [Full patch](https://github.com/retro-trans/es/releases/download/v0.5.5/es-English-v0.5.5-Disc2-Track03.xdelta) | [Upgrade](https://github.com/retro-trans/es/releases/download/v0.5.5/es-English-v0.5.5-Disc2-Track03-from-v0.5.4.xdelta) |
| 3 | [Full patch](https://github.com/retro-trans/es/releases/download/v0.5.5/es-English-v0.5.5-Disc3-Track03.xdelta) | [Upgrade](https://github.com/retro-trans/es/releases/download/v0.5.5/es-English-v0.5.5-Disc3-Track03-from-v0.5.4.xdelta) |

**Controls** · When the yellow **X** appears in the upper right, press Dreamcast X to open the controls guide. In Kiyotake's Room, press X again for D-pad controls and a third time to close it. In Dive Tuning, tap Dreamcast **A** when **Press A** appears. On a standard PS4 layout these buttons are Square and Cross respectively.

## Check the translation

Download [Scenes.zip](https://github.com/retro-trans/es/releases/download/v0.5.5/Scenes.zip), extract it and open `Scenes.html` locally, or run `py -3.11 tools/review.py` from the repository root and open `work/output/Scenes.html`. Search 1,482 English captions by text or recording ID, or choose a recording to read its lines in order. Times are relative to the start of that recording. The index contains spoilers and needs no game files.

## Translate it

Start with the [editing and build guide](docs/editing.md). Run `tools/inventory.py --write` with Python, edit the [English JSON files](work/translation/en), regenerate the [native tables](tools/native_subs.py), then build and verify the three images. Check unfamiliar names against the [glossary](work/glossary/es.json).

## What is here

| Path | Purpose |
| --- | --- |
| [work/translation/en](work/translation/en) | Timed dialogue, menus, investigation terms, documents and other English text |
| [work/glossary/es.json](work/glossary/es.json) | Character names, readings and editorial notes with spoilers |
| [work/ui](work/ui) | Texture coordinates and timed subtitle pages |
| [tools](tools) | Disc reader, proportional typesetter, build scripts, review tools and tests |
| [tools/native](tools/native) | SH-4 assembly, subtitle and prompt renderer, and host replay tests |
| [docs](docs) | [Coverage](docs/coverage.json), [implementation notes](docs/native_subtitles.md) and [debugging](docs/debug_tools.md) |

## Using these tools

The scene index uses Python 3.11. Building the game also requires NumPy, Pillow, psutil, Arial Bold, a host GCC, and Ubuntu on WSL with an SH-4 cross-compiler. See [setup and commands](docs/editing.md). Playing the patches requires no compiler, subtitle plug-in or Lua script.

## Do not sell this

This is a free fan translation. Please do not sell the patch or distribute patched game images. Supply your own copy of the game. The game and its assets belong to their respective rights holders.

## Credits

- **pow** leads the project.
- Codex assisted with English translation, editing, reverse engineering, tooling and testing. Speech recognition supported transcription. Independent human review is incomplete.
- The subtitle renderer uses glyphs generated from Arial Bold. The VMU uses a custom pixel font. VGA support adapts VGA/NTSC Patch Beta Release 1. Its author is unconfirmed. The font file is not included. Development used Python, NumPy, Pillow, GNU tools and Flycast.
- [Retro Trans](https://github.com/retro-trans/retro-trans-tools) and xdelta3 apply the Track 3 patches. Universal Dreamcast Patcher 2.1.8 produced the earlier GDI sets used for upgrade tests. The [glossary](work/glossary/es.json) lists the sources used to check names and locations.

## Status

English covers 60 movie recordings, 154 investigation voice recordings, 571 distinct texture entries and 28 scrolling VMU messages. These figures describe the identified assets. They do not establish a completion percentage. Original credits, VMU metadata, writing embedded in video and some background text remain Japanese or unverified.

The native renderer passed 3,824 simulated page draws. All three v0.5.4 discs booted in Flycast in VGA mode with Full Framebuffer Emulation off. A display test sampled all 28 VMU messages on each disc. Story triggers and physical LCD readability still need testing. The office computer, keyword animations, newspaper scrolling and emergency dive report still need in-game review. Full routes, disc changes, endings, bonus content and hardware beyond the Disc 1 retest still need testing. See the [changelog](CHANGELOG.md).
