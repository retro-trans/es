"""Typeset scrolling VMU dialogue using the game's 16-row CLMV bitmaps."""
import struct
from vwf import read

LOAD = 0x8c010000
GROUPS = (4, 4, 4, 4, 2, 2, 4, 2, 2)
TABLE = 0x3ed4c
START, END = 0x44eec, 0x5a7ac  # file offsets, excluding the 48x32 animations
HEADER = struct.Struct('<4sIII')

# Each pair of hex digits is a row, most significant ink bit on the left.
# Capitals start at y=2, lowercase at y=5. The baseline is row 11.
GLYPHS = {
    "A": "04040a0a11111f111111", "B": "1e1111111e111111111e",
    "D": "1c12111111111111121c", "E": "1f1010101e101010101f",
    "G": "0e11101010171011110e", "H": "111111111f1111111111",
    "I": "07020202020202020207", "N": "11191915151515131311",
    "T": "1f040404040404040404",
    "a": "0e11010f11110f", "b": "10101016191111111916",
    "c": "0e11101010110e", "d": "0101010d13111111130d",
    "e": "0e11111f10110e", "f": "0304040e040404040404",
    "g": "0000000d13111111130d01110e", "h": "10101016191111111111",
    "i": "01000001010101010101", "j": "01000001010101010101010502",
    "k": "10101011121418141211", "l": "01010101010101010101",
    "m": "36494949494949", "n": "16191111111111", "o": "0e11111111110e",
    "p": "00000016191111111916101010", "r": "0b0c0808080808",
    "s": "0e11100e01110e", "t": "0004040e040404040503",
    "u": "1111111111130d", "v": "1111110a0a0404", "w": "414149492a2a14",
    "y": "000000111111110a0a04040810",
    "?": "0e111101020404000404", "!": "01010101010101000101",
    "'": "01010100000000000000", ",": "000000000000000001010102",
    ".": "00000000000000000101",
}


def render(text, width, marker):
    """Keep the retail arrow, then space the glyphs without scaling any strokes."""
    if not text or text.strip() != text or '  ' in text:
        raise ValueError(f'Invalid VMU line {text!r}')
    image = bytearray(width * 16)
    if marker:
        for y in range(16):
            image[y*width:y*width+16] = marker[y*16:y*16+16]
    x = 16 if marker else 1
    glyphs = [bytes.fromhex(GLYPHS[ch]) if ch != ' ' else b'' for ch in text]
    advances = [max(rows).bit_length()+1 if rows else 3 for rows in glyphs]
    spare = width - x - sum(advances)
    if spare < 0:
        raise ValueError(f'VMU line exceeds {width} pixels by {-spare}: {text}')
    # Use extra room first between words, then between letters. Do not
    # separate punctuation from its preceding letter or split contractions.
    spaces = text.count(' ')
    padding = min(3, spare // spaces) if spaces else 0
    for i, ch in enumerate(text):
        if ch == ' ':
            advances[i] += padding
    spare -= spaces * padding
    gaps = [i for i in range(len(text)-1) if text[i:i+2].isalpha()]
    extra = min(len(gaps), spare)
    for j, i in enumerate(gaps):
        advances[i] += (j+1)*extra//len(gaps) - j*extra//len(gaps)
    for rows, advance in zip(glyphs, advances):
        if rows:
            bits = max(rows).bit_length()
            for y, row in enumerate(rows, 5 if len(rows) == 7 else 2):
                for dx in range(bits):
                    if row & (1 << (bits-1-dx)):
                        image[y*width+x+dx] = 8
        x += advance
    return bytes(image)


def records(source):
    """Follow only the text references of the nine retail event records."""
    cursor = START
    for group, count in enumerate(GROUPS):
        base = TABLE + group*36
        if struct.unpack_from('<I', source, base+20)[0] != count:
            raise ValueError('Unexpected VMU event table')
        for index in range(count):
            slot = base + 4*index
            desc = struct.unpack_from('<I', source, slot)[0] - LOAD
            tag, width, height, ptr = HEADER.unpack_from(source, desc)
            if (tag, height, ptr, desc) != (b'CLMV', 16, LOAD+cursor, cursor+width*16):
                raise ValueError('Unexpected VMU image layout')
            yield group, index, slot, cursor, width
            cursor = desc + HEADER.size
    if cursor != END:
        raise ValueError('Unexpected end of VMU dialogue')


def patch(raw):
    groups = read('vmu')
    if tuple(map(len, groups)) != GROUPS:
        raise ValueError('Expected 28 messages in nine VMU conversations')
    for group, index, slot, start, width in records(raw):
        # Only the first two messages in each conversation have an arrow.
        marker = b''.join(raw[i:i+16] for i in range(start, start+16*width, width)) if index < 2 else None
        pixels = render(groups[group][index], width, marker)
        # Move each bitmap past its descriptor in the same allocation.
        # Keep the scroll width, event parameters and memory footprint intact.
        struct.pack_into('<I', raw, slot, LOAD+start)
        HEADER.pack_into(raw, start, b'CLMV', width, 16, LOAD+start+HEADER.size)
        begin = start + HEADER.size
        raw[begin:begin+len(pixels)] = pixels
