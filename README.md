# es — translation project

An English fan translation of **es** for the Sega Dreamcast. It covers all three discs of the Japanese release **T45501M, V1.001**. The game draws subtitles during movies and investigations while the original Japanese voices and video play unchanged.

## Contribute

Join the [Retro translation Discord](https://discord.gg/nZBZfTDfCP) to help proofread or playtest. You can also [report an issue](https://github.com/retro-trans/es/issues). Include the disc, scene, emulator or hardware, and the action that led to the problem. For a translation correction, include the recording ID and time from the scene index. Please keep spoilers out of issue titles.

## Play it

[Download es English v0.5.0](https://github.com/retro-trans/es/releases/tag/v0.5.0) for the three Japanese Dreamcast discs. It includes English menus, investigation text, native subtitles and two minigame prompts. Supply your own copy of the game.

### Apply

Extract each original **CUE and three BIN tracks** into its own folder. Keep the filenames referenced by the CUE. Use separate output folders and keep all three patched discs on the same version.

**Automatic** · In [Retro Trans for Windows v0.5.28](https://github.com/retro-trans/retro-trans-tools/releases/tag/v0.5.28), open **Automatic** and choose Disc 1's original CUE. Select **Latest**, confirm the disc and version, choose **GDI** and a new folder, then click **Patch**. Repeat for Discs 2 and 3. Allow at least 12 GB of free working space.

**Manual** · In the **DCP** tab, choose the original CUE and the matching patch below. For example, pair `Es (Japan) (Disc 1).cue` with the Disc 1 patch. Choose **GDI** and a new folder, then click **Apply DCP**.

| Japanese CUE/BIN set | Full patch |
| --- | --- |
| Disc 1 of 3 | [es-English-v0.5.0-Disc1.dcp](https://github.com/retro-trans/es/releases/download/v0.5.0/es-English-v0.5.0-Disc1.dcp) |
| Disc 2 of 3 | [es-English-v0.5.0-Disc2.dcp](https://github.com/retro-trans/es/releases/download/v0.5.0/es-English-v0.5.0-Disc2.dcp) |
| Disc 3 of 3 | [es-English-v0.5.0-Disc3.dcp](https://github.com/retro-trans/es/releases/download/v0.5.0/es-English-v0.5.0-Disc3.dcp) |

Compare your BIN track sizes and SHA-256 hashes with [DCP-AUTOMATIC.json](https://github.com/retro-trans/es/releases/download/v0.5.0/DCP-AUTOMATIC.json). Check the release files with [SHA256SUMS.txt](https://github.com/retro-trans/es/releases/download/v0.5.0/SHA256SUMS.txt) and the rebuilt GDI files with [VALIDATION.json](https://github.com/retro-trans/es/releases/download/v0.5.0/VALIDATION.json).

Start with the resulting Disc 1 `disc.gdi` and change discs when prompted. The verified route uses original CUE/BIN input and GDI output.

Back up your VMU and boot the patched disc fresh. An emulator save state can retain the old executable. Compatibility with every existing save has not been verified.

**Controls** · When the yellow **X** appears in the upper right, press Dreamcast X to open the controls guide. In Kiyotake's Room, press X again for D-pad controls and a third time to close it. In Dive Tuning, tap Dreamcast **A** when **Press A** appears. On a standard PS4 layout these buttons are Square and Cross respectively.

## Check the translation

Download [Scenes.html](https://github.com/retro-trans/es/releases/download/v0.5.0/Scenes.html) and open it locally, or run `py -3.11 tools/review.py` from the repository root and open `work/output/Scenes.html`. Search 1,480 English captions by text or recording ID, or choose a recording to read its lines in order. Times are relative to the start of that recording. The index contains spoilers and needs no game files.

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
- The renderer uses glyphs generated from Arial Bold. The font file is not included. Development used Python, NumPy, Pillow, GNU tools and Flycast.
- [Retro Trans](https://github.com/retro-trans/retro-trans-tools) and its Universal Dreamcast Patcher 2.1.8 engine build and apply the DCP packages. The [glossary](work/glossary/es.json) lists the sources used to check names and locations.

## Status

English covers 58 movie recordings, 154 investigation voice recordings, and 559 distinct texture entries. These figures describe the identified assets. They do not establish a completion percentage. Original credits, VMU metadata, writing embedded in video and some background text remain Japanese or unverified.

The native renderer passed 3,822 simulated page draws. Flycast checks covered the opening, investigation dialogue, save prompts and both guide pages in Kiyotake's Room. All routes, disc changes, endings, bonus content and real hardware still need testing. See the [changelog](CHANGELOG.md).
