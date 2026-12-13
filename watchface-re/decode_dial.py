#!/usr/bin/env python3
"""Decode an oraimo "UBG CODE" watch-face file into PNG images.
Usage: python3 decode_dial.py dial.bin   (writes dial_img0.png, dial_img1.png, ...)
See FORMAT.md for the layout."""
import struct, sys
from PIL import Image

def rgb565(v):
    r, g, b = (v >> 11) & 31, (v >> 5) & 63, v & 31
    return (r * 255 // 31, g * 255 // 63, b * 255 // 31)

def decode_block(b, start):
    """Block: u16? hdr(4) | u32 size | tile table | tile data. Returns (image, end)."""
    hdr = b[start:start+4]; size = struct.unpack('<I', b[start+4:start+8])[0]
    base = start + 8
    first = struct.unpack('<I', b[base:base+4])[0] & 0x3fffff
    ntiles = first // 4
    side = int(round(ntiles ** 0.5))
    img = Image.new('RGB', (side*8, side*8))
    px = img.load()
    for t in range(ntiles):
        e = struct.unpack('<I', b[base+4*t:base+4*t+4])[0]
        off, ln = base + (e & 0x3fffff), e >> 22
        row = b[off:off+ln]; p = 0; pix = []
        while p < len(row):
            c = row[p]; p += 1
            if c & 0x80:
                pix += [struct.unpack('<H', row[p:p+2])[0]] * (c & 0x7f); p += 2
            else:
                pix += list(struct.unpack(f'<{c}H', row[p:p+2*c])); p += 2*c
        assert len(pix) == 64, (t, len(pix))
        tx, ty = (t % side) * 8, (t // side) * 8
        for i, v in enumerate(pix):
            px[tx + i % 8, ty + i // 8] = rgb565(v)
    return hdr, size, img, start + 8 + size

if __name__ == '__main__':
    b = open(sys.argv[1], 'rb').read()
    pos = 0x100; k = 0
    while pos + 8 < len(b) and b[pos:pos+2] == b'\x05\x02':
        hdr, size, img, end = decode_block(b, pos)
        out = f"{sys.argv[1][:-4]}_img{k}.png"; img.save(out)
        print(f"block at {pos:#x}: hdr={hdr.hex()} size={size:#x} image {img.size} -> {out}, ends {end:#x}")
        pos = (end + 3) & ~3; k += 1
    print(f"after blocks: pos={pos:#x}, file len={len(b):#x}, tail: {b[pos:].hex(' ')[:200]}")
