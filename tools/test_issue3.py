"""Read back the keyword, office and paper textures from the local GDI build."""
import argparse
import struct
import numpy as np
from build import BUILD, Disc, Renderer, WORK, inventory, read
from native_subs import generate
from tiles import Image, decode, unpack


def check(write=False):
    discs = {n: Disc(n, BUILD) for n in (1, 2, 3)}
    rows = {r['id']: r for r in inventory() if r['kind'] == 'tile'}
    renderer = Renderer()
    expected = renderer.render()

    def tile(key, original=False):
        r = rows[key]
        d = Disc(r['disc']) if original else discs[r['disc']]
        data = d.read(r['lba'], r['size'])
        if not original:
            assert data == expected[key], key
        return unpack(data)

    exe = discs[1]['1ST_READ.BIN']
    assert all(d['1ST_READ.BIN'] == exe for d in discs.values())
    source = Disc(1)['1ST_READ.BIN']
    sprites = []
    for offset, tag, mode, key, boxes in (
        (0x83bd8, b'500B', 3, 'E02_139', [(0, 80, 160)]),
        (0x83cd4, b'320B', 0, 'E02_140', [(0, 160, 80), (80, 160, 80)]),
    ):
        pos = offset - 0x10000
        # Includes the event ID, parent, texture pointer, position and action.
        assert exe[pos:pos+26] == source[pos:pos+26]
        assert exe[pos+8:pos+12] == tag
        assert exe[pos+26:pos+28] == bytes((mode, len(boxes)))
        addr = struct.unpack_from('<I', exe, pos+16)[0] - 0x8c010000
        for i, (x, y, width) in enumerate(boxes):
            assert exe[addr+4*i:addr+4*i+4] == bytes((x, y, width-1, 39))
            cell = tile(key)[y:y+40, x:x+width]
            alpha = cell >> 12
            assert alpha.any()
            if i == 0:
                assert not alpha[:, [0, -1]].any() and not alpha[[0, -1]].any()
                sprites.append(cell)

    for n, group, start, base in ((1, 'E02A', 196, 23), (2, 'E06', 410, 19), (3, 'E12', 319, 19)):
        def get(index, original=False):
            key = f'{group}_{index:03}'
            assert rows[key]['disc'] == n
            return tile(key, original)
        page = np.hstack([get(start), get(start+1)])
        old = np.hstack([get(start, True), get(start+1, True)])
        assert np.array_equal(page[:64], old[:64])
        assert (page[64:, :240] >> 12).any() and (page[64:, 240:480] >> 12).any()
        assert not (page[64:, 480:] >> 12).any()
        buttons = []
        for index, x, y in ((start-6, 44, 164), (start-3, 34, 1)):
            new, old = get(index), get(index, True)
            changed = new != old
            assert changed.any()
            changed[y:y+23, x:x+54] = False
            assert not changed.any()
            buttons.append(new[y-1:y+25, x-2:x+56])
        papers = [get(base+i) for i in range(120)]
        if n == 1:
            reference = papers
        else:
            assert all(np.array_equal(a, b) for a, b in zip(papers, reference))

    for i, blocks in enumerate(read('papers'), 1):
        lines = [a for a in renderer.bounds if a[0] == f'paper{i}']
        assert ' '.join(a[5] for a in lines).split() == ' '.join(b[5] for b in blocks).split()
        assert all(a[6] <= 188 and a[7] >= 14 for a in lines)
        occupied = np.zeros((1280, 1024), dtype=bool)
        for _, x, y, w, h, *_ in lines:
            area = occupied[y:y+h, x:x+w]
            assert area.shape == (h, w) and not area.any()
            area[:] = True

    movies = read('movies')
    assert movies['EBA_000'] == movies['E15_048']
    _, trace = generate()
    cue, = [a for a in trace if a[1] in ('EBA_000', 'E15_048')]
    assert cue[3:5] == [22050, 262395] and len(cue[5]) == 2
    assert cue[5] == movies['EBA_000'][0][2].splitlines()
    print('Verified keyword records, three office screens, six papers per disc and shared report')

    if write:
        # Texture samples only. No emulator or video decoding is involved.
        preview = Image.new('RGB', (480, 320), '#141641')
        for u, xy in zip([page[:, :480], *buttons, *sprites],
                         [(0, 0), (12, 256), (80, 256), (174, 250), (365, 250)]):
            layer = decode(u, '4444')
            preview.paste(layer, xy, layer)
        preview.crop((0, 0, 480, 298)).save(WORK/'ui/issue3-office.png')
        panel = np.block([papers[100+i:102+i] for i in (4, 8)])
        decode(panel[49:289, 32:264], 'y').resize((640, 480)).save(WORK/'ui/issue3-paper.png')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true', help='save texture previews under work/ui')
    check(parser.parse_args().write)
