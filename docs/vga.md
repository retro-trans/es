# VGA and TV output

Each disc supports both cable types. Open `work/output/0.5.4/Play Disc 1 VGA.cmd` for muted Flycast in VGA mode or `Play Disc 1.cmd` for TV. In a separate Flycast installation choose the VGA cable before starting the new GDI. Leave Full Framebuffer Emulation off. Use a fresh boot because emulator states can restore older code and video registers.

## Build

The supplied `incoming/VGA_1ST_READ.BIN` carries the marker “VGA/NTSC Patch Beta Release 1” and matches the v0.5.0 executable outside five video ranges. Copying it wholesale would restore an older subtitle renderer. The local build assembles [the video code](../tools/native/vga.S) separately and applies it to the current executable. No copy of the supplied file is required to rebuild. The original patch author is unconfirmed.

| SH-4 address | Purpose |
| --- | --- |
| 0x8c0c7e78 | Set the SDK's fallback video argument |
| 0x8c0dcd08 | Initialize the SDK with the TV cable value |
| 0x8c0e30a0 | Redirect display setup to 0x8c0ff12a |
| 0x8c0e33f0 | Redirect video initialization to 0x8c0ff080 |
| 0x8c0ff080 | Read the cable pins, use the VGA timing table for VGA and call the original NTSC routine otherwise |

The BIOS flag at byte 0x3d of the high-density IP.BIN changes from ASCII 0 to 1. The other 32,767 bytes are identical to retail in each local build. The builder regenerates sector parity. Any future DCP needs to reproduce the new flag and validate the resulting boot sector. Reusing v0.5.2 boot metadata would lose VGA support.

## Verification and limitations

Run `py -3.11 tools/test_vga.py` to check the header, validate the VMU edits and compare the remaining code against the v0.5.3 and v0.5.2 baselines. With the reference file present it compares all five video ranges directly.

The local v0.5.3 archives were verified by applying each DCP to the Japanese disc. The patcher uses a complete custom `bootsector/IP.BIN` entry. An experimental delta for that entry failed boot verification. Check the rebuilt header against the VGA target when packaging future versions.

With VGA selected, muted Flycast reported FB_R_CTRL 0x800005, SPG_CONTROL 0x100, SPG_LOAD 0x020c0359 and SPG_VBLANK 0x00280208. The blanking boundaries at lines 40 and 520 give 480 active lines. Disc 1 displayed the outlined opening date. The TV test reported FB_R_CTRL 0x5 and SPG_CONTROL 0x150, with interlacing enabled.

Real console startup, RGB output, CRT framing, timing across disc swaps and the full game remain untested. The beta code changes PowerVR timing and framebuffer registers directly. Use a 31 kHz-capable display for VGA. Check for cropping, unstable sync or a blank screen on real hardware.
