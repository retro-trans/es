# es — translation project

An English fan translation of **es** for the Sega Dreamcast. It covers all three discs of the Japanese release **T45501M, V1.001**. The game draws subtitles during movies and investigations while the original Japanese voices and video play unchanged.

## Contribute

Join the [Retro translation Discord](https://discord.gg/nZBZfTDfCP) to help proofread or playtest. You can also [report an issue](https://github.com/retro-trans/es/issues). Include the disc, scene, emulator or hardware, and the action that led to the problem. For a translation correction, include the recording ID and time from the scene index. Please keep spoilers out of issue titles.

## Play it

[Download es English v0.5.4](https://github.com/retro-trans/es/releases/tag/v0.5.4) for the three Japanese Dreamcast discs. Supply your own game. Full patches use the original Japanese CUE and three BIN tracks. Upgrades use the exact English v0.5.2 GDI sets produced by Retro Trans.

All three discs now support 480p VGA output and display 28 scrolling VMU messages in English. To play in VGA mode, choose the VGA cable before booting. TV output remains available on the same discs. Use a VGA-compatible display on a console. See [VGA support](docs/vga.md) for testing limits.

**Flycast** · Leave Full Framebuffer Emulation off. Movies, investigation dialogue and button prompts use [PowerVR textured polygons](docs/native_subtitles.md). Boot the new disc fresh. An old emulator save state can retain the previous renderer.

### Apply

1. Open **Automatic** in [Retro Trans for Windows v0.5.29](https://github.com/retro-trans/retro-trans-tools/releases/tag/v0.5.29). Choose the original Disc 1 CUE or the v0.5.2 `disc.gdi`. Keep the companion tracks beside the descriptor.
2. Select **Latest**, confirm the disc number and v0.5.4, choose **GDI** and patch to a new folder. Allow at least 12 GB of free working space. Repeat for Discs 2 and 3 with separate output folders.
3. Back up your VMU. Start Disc 1's new `disc.gdi` and change discs when prompted. Compatibility with every existing save is unverified.

**Manual** · Open the **DCP** tab, select the input and matching patch below, choose **GDI** and a new output folder, then click **Apply DCP**. Use one patch per disc.

| Disc | Japanese T45501M V1.001 CUE/BIN | English v0.5.2 GDI |
| --- | --- | --- |
| 1 | [Full patch](https://github.com/retro-trans/es/releases/download/v0.5.4/es-English-v0.5.4-Disc1.dcp) | [Upgrade](https://github.com/retro-trans/es/releases/download/v0.5.4/es-English-v0.5.4-Disc1-from-v0.5.2.dcp) |
| 2 | [Full patch](https://github.com/retro-trans/es/releases/download/v0.5.4/es-English-v0.5.4-Disc2.dcp) | [Upgrade](https://github.com/retro-trans/es/releases/download/v0.5.4/es-English-v0.5.4-Disc2-from-v0.5.2.dcp) |
| 3 | [Full patch](https://github.com/retro-trans/es/releases/download/v0.5.4/es-English-v0.5.4-Disc3.dcp) | [Upgrade](https://github.com/retro-trans/es/releases/download/v0.5.4/es-English-v0.5.4-Disc3-from-v0.5.2.dcp) |

Compare your track sizes and SHA-256 hashes with [DCP-AUTOMATIC.json](https://github.com/retro-trans/es/releases/download/v0.5.4/DCP-AUTOMATIC.json). Check downloads against [SHA256SUMS.txt](https://github.com/retro-trans/es/releases/download/v0.5.4/SHA256SUMS.txt) and rebuilt GDI files against [VALIDATION.json](https://github.com/retro-trans/es/releases/download/v0.5.4/VALIDATION.json).

**Controls** · When the yellow **X** appears in the upper right, press Dreamcast X to open the controls guide. In Kiyotake's Room, press X again for D-pad controls and a third time to close it. In Dive Tuning, tap Dreamcast **A** when **Press A** appears. On a standard PS4 layout these buttons are Square and Cross respectively.

## Check the translation

Download [Scenes.html](https://github.com/retro-trans/es/releases/download/v0.5.4/Scenes.html) and open it locally, or run `py -3.11 tools/review.py` from the repository root and open `work/output/Scenes.html`. Search 1,482 English captions by text or recording ID, or choose a recording to read its lines in order. Times are relative to the start of that recording. The index contains spoilers and needs no game files.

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
- [Retro Trans](https://github.com/retro-trans/retro-trans-tools) and its Universal Dreamcast Patcher 2.1.8 engine build and apply the DCP packages. The [glossary](work/glossary/es.json) lists the sources used to check names and locations.

## Status

English covers 60 movie recordings, 154 investigation voice recordings, 571 distinct texture entries and 28 scrolling VMU messages. These figures describe the identified assets. They do not establish a completion percentage. Original credits, VMU metadata, writing embedded in video and some background text remain Japanese or unverified.

The native renderer passed 3,824 simulated page draws. All three v0.5.4 discs booted in Flycast in VGA mode with Full Framebuffer Emulation off. A display test sampled all 28 VMU messages on each disc. Story triggers and physical LCD readability still need testing. The office computer, keyword animations, newspaper scrolling and emergency dive report still need in-game review. All routes, disc changes, endings, bonus content and real hardware still need testing. See the [changelog](CHANGELOG.md).
