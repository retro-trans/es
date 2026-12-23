# Debugging with Flycast

Use a dedicated copy of Flycast 2.7 with Lua support in work/emulator/flycast. The launcher uses its full executable path, a separate VMU, HLE boot, default graphics with full framebuffer emulation off, and volume zero. It rewrites that copy's emu.cfg and flycast.lua. Keep personal profiles separate. Run one instance at a time. Use disposable VMU copies. A test session stalled on exit.

Place the executable at `work/emulator/flycast/flycast.exe` and create `work/emulator/states` before taking snapshots. The launcher expects the folders produced by the [local build](editing.md). To play the DCP release, open its `disc.gdi` directly in your emulator.

## Boot and capture

For [VGA output](vga.md), boot with `py -3.11 tools/debug.py start 1 --cable vga --write`. The standard launcher uses `--cable tv`. After startup run `py -3.11 tools/debug.py video` to read the active scan timing. Use a fresh boot when changing cables.

    py -3.11 tools/debug.py start 1
    py -3.11 tools/debug.py start 1 --write
    py -3.11 tools/debug.py status
    py -3.11 tools/debug.py window
    py -3.11 tools/debug.py press start 5
    py -3.11 tools/debug.py press a 38
    py -3.11 tools/debug.py axis 1 -60
    py -3.11 tools/debug.py axis 1 0
    py -3.11 tools/debug.py stop

Use 1, 2 or 3. Add --original to boot from work/source. The press duration is in vertical blanks. Buttons include a, b, x, y, start and the four directions. Stick axes 1 and 2 take values from -128 through 127. Reset an axis to zero when done. The Lua command file accepts one request at a time.

Exit from running gameplay. The overlay callback requests normal shutdown so Flycast can finish saving the VMU. If the emulator is paused, resume first. Never force an exit while a save is in progress.

Use `window` to check PowerVR subtitles and prompts on Windows. Install optional capture support in the workspace with `py -3.11 -m pip install --target work/cache/capture windows-capture==2.0.1 opencv-python`. The command captures only the dedicated Flycast window, including its title and borders, and saves the image under `work/ui`.

For raw framebuffer comparisons launch with `py -3.11 tools/debug.py start 1 --write --framebuffer` and run `py -3.11 tools/debug.py shot`. With normal graphics settings the raw framebuffer can be stale or empty. The raw screenshot reader uses FB_R_SOF1 at 0xa05f8050, FB_R_CTRL at 0xa05f8044 and FB_R_SIZE at 0xa05f805c. Captures use the 640 × 480, 16-bit game framebuffer. Boot logos in other pixel formats may be unavailable. Emulator notifications live outside this buffer. Screenshots have a frame number and a unique suffix in work/ui.

## RAM and VRAM

    py -3.11 tools/debug.py dump 0x8c10dbbc 492
    py -3.11 tools/debug.py watch 0x8c10dbbc 600
    py -3.11 tools/debug.py snapshot title

Watch logs a frame, address and value on each change of one aligned 32-bit RAM word. It samples at VBlank. Snapshot records 16 MiB of RAM at 0x8c000000 and 8 MiB of banked VRAM at 0xa5000000. The CPU remains in the VBlank callback during the copy. These are offline dumps. Flycast cannot resume from them. Native saveState from VBlank hung in testing, so use the emulator's normal state UI for resumable saves.

## Live text preview

    py -3.11 tools/debug.py dump 0x8cfc9740 136
    py -3.11 tools/debug.py watch 0x8cfc975c 600

The 136-byte renderer state starts with eight little-endian words for magic (0x53554232), calls, accepted scenes, captioned scenes, last submitted TA cursor, selected channel, adjusted sample position and current page. Page zero means no active cue. Five records follow with total samples, decoded position, one-based clip index and age. At 0x8cfc97b0 the last six words give the prompt mask (1 for X and 2 for A), current texture slot, cached page, page upload count, icon initialization flag and rejected scene count. The page ID maps to [native_pages.json](../work/ui/native_pages.json). See [native build instructions](native_subtitles.md).

## Voice hook and debugging limits

Use py -3.11 tools/test_captions.py --write after compiling the renderer to replay synthetic decoder states. Natural playback and window captures exercise the SH-4 binary. The old caption preview and reload commands were specific to the 0.1.0 emulator overlay. The current launcher uses a debug-only Lua script for controls and captures.

## Flycast regression check

1. Boot Disc 1 fresh with Full Framebuffer Emulation off. Start a new game. Check the opening date and the first conversation, especially the black outlines against the light background.
2. After the opening movie, leave the hospital bed scene untouched for at least 30 seconds. Watch for both lines of the spoken hint, then check that the caption clears. Pressing A early advances to Dive Tuning and skips this check.
3. In Dive Tuning, align the images and check that Press A appears when the game accepts a match. Let the first window expire, then align again and tap A during the next prompt.
4. In Kiyotake's Room, press X three times. The upper-right X should disappear on the analog and D-pad guide pages, then return when the guide closes.
