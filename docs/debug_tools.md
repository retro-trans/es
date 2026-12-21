# Debugging with Flycast

Use a dedicated copy of Flycast 2.7 with Lua support in work/emulator/flycast. The launcher uses its full executable path, a separate VMU, HLE boot, framebuffer emulation and volume zero. It rewrites that copy's emu.cfg and flycast.lua. Keep personal profiles separate. Run one instance at a time. Use disposable VMU copies. A test session stalled on exit.

Place the executable at `work/emulator/flycast/flycast.exe` and create `work/emulator/states` before taking snapshots. The launcher expects the folders produced by the [local build](editing.md). To play the DCP release, open its `disc.gdi` directly in your emulator.

## Boot and capture

    py -3.11 tools/debug.py start 1
    py -3.11 tools/debug.py start 1 --write
    py -3.11 tools/debug.py status
    py -3.11 tools/debug.py shot
    py -3.11 tools/debug.py press start 5
    py -3.11 tools/debug.py press a 38
    py -3.11 tools/debug.py axis 1 -60
    py -3.11 tools/debug.py axis 1 0
    py -3.11 tools/debug.py stop

Use 1, 2 or 3. Add --original to boot from work/source. The press duration is in vertical blanks. Buttons include a, b, x, y, start and the four directions. Stick axes 1 and 2 take values from -128 through 127. Reset an axis to zero when done. The Lua command file accepts one request at a time.

Exit from running gameplay. The overlay callback requests normal shutdown so Flycast can finish saving the VMU. If the emulator is paused, resume first. Never force an exit while a save is in progress.

The screenshot reader uses FB_R_SOF1 at 0xa05f8050, FB_R_CTRL at 0xa05f8044 and FB_R_SIZE at 0xa05f805c. Captures use the 640 × 480, 16-bit game framebuffer. Boot logos in other pixel formats may be unavailable. Emulator notifications live outside this buffer. Screenshots have a frame number and a unique suffix in work/ui.

## RAM and VRAM

    py -3.11 tools/debug.py dump 0x8c10dbbc 492
    py -3.11 tools/debug.py watch 0x8c10dbbc 600
    py -3.11 tools/debug.py snapshot title

Watch logs a frame, address and value on each change of one aligned 32-bit RAM word. It samples at VBlank. Snapshot records 16 MiB of RAM at 0x8c000000 and 8 MiB of banked VRAM at 0xa5000000. The CPU remains in the VBlank callback during the copy. These are offline dumps. Flycast cannot resume from them. Native saveState from VBlank hung in testing, so use the emulator's normal state UI for resumable saves.

## Live text preview

    py -3.11 tools/debug.py dump 0x8cfc9740 112
    py -3.11 tools/debug.py watch 0x8cfc975c 600

Both kinds of subtitles now appear in raw framebuffer captures. The 112-byte state block starts with eight little-endian words for magic (0x53554232), calls, flips, painted frames, last buffer, selected channel, adjusted sample position and current page. Page zero means no active cue. Five records follow with total samples, decoded position, one-based clip index and age. The page ID maps to work/ui/native_pages.json. See [native build instructions](native_subtitles.md).

## Voice hook and debugging limits

Use py -3.11 tools/test_captions.py --write after compiling the renderer to replay synthetic decoder states. Natural playback and the raw captures exercise the SH-4 binary. The old caption preview and reload commands were specific to the 0.1.0 emulator overlay. The current launcher uses a debug-only Lua script for controls and captures.
