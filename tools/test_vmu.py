"""Read the VMU strips through the event table in each built GDI."""
import argparse
import struct
from PIL import Image, ImageDraw
from build import BUILD, WORK, Disc, read
import vmu


def check(write=False):
    groups = read('vmu')
    sheet = Image.new('L', (354, 28*19), 255)
    for n in (1, 2, 3):
        stock = Disc(n)['1ST_READ.BIN']
        exe = Disc(n, BUILD)['1ST_READ.BIN']
        count = 0
        for g, i, slot, start, w in vmu.records(stock):
            descriptor = struct.unpack_from('<I', exe, slot)[0] - vmu.LOAD
            tag, width, height, address = vmu.HEADER.unpack_from(exe, descriptor)
            assert (tag, width, height) == (b'CLMV', w, 16)
            first = address - vmu.LOAD
            assert descriptor == start and first == start + 16
            pixels = exe[first:first+16*w]
            assert set(pixels) == {0, 8}
            orig = Image.frombytes('L', (w, 16), stock[start:start+16*w])
            arrow = orig.crop((0, 0, 16, 16)).tobytes() if i < 2 else None
            assert pixels == vmu.render(groups[g][i], w, arrow), (n, g, i)
            image = Image.frombytes('L', (w, 16), pixels)
            left, top, right, bottom = image.getbbox()
            assert left > 0 and right < w and top > 0 and bottom < 16
            if arrow:
                assert image.crop((0, 0, 16, 16)).tobytes() == arrow
            if n == 1:
                y = count*19
                ImageDraw.Draw(sheet).text((0, y), f'{g+1}.{i+1}', 0)
                sheet.paste(image.point(lambda v: 0 if v else 232), (28, y))
            count += 1
        assert count == 28
        assert exe[vmu.END:0x614cc] == stock[vmu.END:0x614cc]
        print(f'Disc {n} verified {count} VMU messages and 18 unchanged animation images')
    if write:
        path = WORK/'ui/vmu-en.png'
        sheet.resize((sheet.width*3, sheet.height*3), Image.Resampling.NEAREST).save(path)
        print(path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    check(parser.parse_args().write)
