# Editing and rebuilding es

## Review without game files

From the repository root, use 64-bit Python 3.11 and run `py -3.11 tools/review.py`. Open `work/output/Scenes.html` locally. The index contains spoilers. Record a scene ID, timestamp, current wording and suggested correction. The [glossary](../work/glossary/es.json) includes provisional readings.

Edit [English JSON](../work/translation/en) with a UTF-8 editor. Keep recording IDs, row order and placeholder rows intact. Review the meaning against the scene and audio, edit for clarity and the speaker's voice, then proofread in context. See [editorial notes](translation.md) for unresolved lines. Keep bilingual working copies and all game data private. Only English-only `*.en.json` files belong in the translation directory in Git.

## Prepare a local build

Use Windows, Arial Bold, a native GCC on PATH for the replay tests, and Ubuntu under WSL with bash, curl and dpkg-deb. The setup script downloads Debian's SH-4 compiler packages and unpacks them under `work/cache/cross`. Run these commands in PowerShell at the repository root.

    py -3.11 -m pip install numpy Pillow psutil
    wsl -d Ubuntu -- bash tools/native/setup.sh

Extract your Japanese T45501M V1.001 discs into `work/source/disc1`, `work/source/disc2` and `work/source/disc3`. Each folder needs the corresponding CUE and all three BIN tracks. For Disc 1 use `Es (Japan) (Disc 1).cue` and `Es (Japan) (Disc 1) (Track 1).bin` through `(Track 3).bin`. Use the matching disc numbers for 2 and 3. Keep backups elsewhere.

    py -3.11 tools/inventory.py --write

This creates the local AFS inventory. Repeat the inventory step if the input changes.

## Build and verify

After each edit run the following commands in order. Stop if any command fails. The export check rejects Japanese text in the English exports. It leaves your working files intact.

    py -3.11 tools/strip_jp.py
    py -3.11 tools/native_subs.py --write
    py -3.11 tools/test_captions.py --write
    py -3.11 tools/vwf.py --write
    py -3.11 tools/qa.py --write
    py -3.11 tools/build.py --write
    py -3.11 tools/build.py --verify
    py -3.11 tools/test_issue3.py
    py -3.11 tools/check_disc.py
    py -3.11 tools/package_local.py --write

The compiler produces the [page map](../work/ui/native_pages.json). The proportional typesetter records [layout rectangles](../work/ui/regions.json) in pixels. Check the [coverage report](coverage.json) and review changes to generated files. The builder replaces local output under `work/output/0.5.2`. The disc test checks sectors, parity and original media. No codec or movie encoder is required.

Run `py -3.11 tools/test_issue3.py --write` to save office, keyword and newspaper texture previews in `work/ui`. The newspaper preview approximates the zoom in the report. Check animation, panning and CRT legibility in the game. Newspaper blocks store x, y, width, height, font size, text and an optional column count. Read down each column before moving right.

Boot the new GDI in each disc folder. The [debug launcher](debug_tools.md) requires a separate local Flycast installation. Local builds preserve original sector positions for comparison. The distributed DCP patches rebuild the filesystem, so compare the game file hashes when checking a local build against a DCP result. See [renderer limitations](native_subtitles.md#limits) before testing on hardware.
