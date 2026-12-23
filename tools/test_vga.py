"""Verify VGA video code and BIOS flags on all three built discs."""
from build import BUILD, Disc, WORK, sha
import vmu

REFERENCE = WORK.parent / 'incoming/VGA_1ST_READ.BIN'
VIDEO_RANGES = ((0xb7e78, 2), (0xccd08, 4), (0xd30a0, 16),
                (0xd33f0, 4), (0xef080, 0x1f6))


def check():
    reference = REFERENCE.read_bytes() if REFERENCE.exists() else None
    if reference is not None:
        assert sha(reference) == 'aafd285ae4819ed9b9f09a1303cfe1e5ff6aea91234d11ef4973be82527c04be'
    for n in (1, 2, 3):
        src, disc = Disc(n), Disc(n, BUILD)
        ip = bytearray(src.read(45000, 32768))
        assert ip[0x38:0x3f] == b'0619A00'
        ip[0x3d] = ord('1')
        assert disc.read(45000, 32768) == ip
        original = src['1ST_READ.BIN']
        current = bytearray(disc['1ST_READ.BIN'])
        # Validate and undo only the VMU images and their 28 table pointers
        # before comparing the VGA build against its historical baseline.
        expected = bytearray(original)
        vmu.patch(expected)
        for _, _, slot, start, width in vmu.records(original):
            for pos, size in ((slot, 4), (start, 16 + width*16)):
                area = slice(pos, pos+size)
                assert current[area] == expected[area]
                current[area] = original[area]
        assert sha(current) == '9f8f1afc12c4108b27f908bccf171fa3cc4cb1b7470b09889b7c1b99d2fafb6e'
        for start, length in VIDEO_RANGES:
            end = start + length
            if reference is not None:
                assert current[start:end] == reference[start:end], (n, hex(start))
            current[start:end] = original[start:end]
        # Removing only the VGA edits must give back the published v0.5.2
        # program, including every byte of its PowerVR renderer and text.
        assert sha(current) == 'f701e8ade629f14944be83f306a3659963300d49645558ac748349ec5605ca2d'
        print('Disc', n, 'VGA flag and v0.5.2 preservation passed')
    if reference is not None:
        print('All five video ranges match the supplied VGA/NTSC patch')


if __name__ == '__main__':
    check()
