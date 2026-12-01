#!/usr/bin/env python3
"""hdr_swatch.py - a flat colour that an HDR screen shows brighter than white, as a CSS data URI.

    python hdr_swatch.py '#58C4D0' --boost 3            prints  url("data:image/jpeg;base64,...")
    python hdr_swatch.py '#FFFFFF' --boost 2 --out white.jpg

The file is a 16x16 JPEG of the colour with a gain map beside it (Ultra HDR, ISO 21496-1): a second, grey
JPEG that tells a screen with headroom to multiply each pixel, here every pixel by --boost in linear light.
A browser that reads gain maps on a display in HDR draws the brighter colour (Chrome 137 and Safari 26 were
the first), and everything else draws the plain JPEG. Painted as a CSS background it lights a fill, clipped
to text it lights a word, and under a mask it lights a line.

The container's layout follows the one libultrahdr writes, as worked out in the open by
https://github.com/Safdar-Ali-India/brighter-than-white (MIT), whose page is the technique's demonstration.
Standard library only: the JPEG is written here, which a flat colour makes short - every block is its DC
coefficient and an end-of-block.
"""
import argparse
import base64
import math
import struct
import sys

SIZE = 16
DC_BITS = [0, 1, 5, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0]
DC_VALS = list(range(12))
AC_BITS = [0, 2, 1, 3, 3, 2, 4, 3, 5, 5, 4, 4, 0, 0, 1, 0x7D]
AC_VALS = ([0x01, 0x02, 0x03, 0x00, 0x04, 0x11, 0x05, 0x12, 0x21, 0x31, 0x41, 0x06, 0x13, 0x51, 0x61, 0x07, 0x22, 0x71, 0x14, 0x32,
            0x81, 0x91, 0xA1, 0x08, 0x23, 0x42, 0xB1, 0xC1, 0x15, 0x52, 0xD1, 0xF0, 0x24, 0x33, 0x62, 0x72, 0x82, 0x09, 0x0A]
           + [h * 16 + l for h in (1,) for l in range(6, 11)] + [h * 16 + l for h in (2,) for l in range(5, 11)]
           + [h * 16 + l for h in (3,) for l in range(4, 11)] + [h * 16 + l for h in range(4, 9) for l in range(3, 11)]
           + [h * 16 + l for h in range(9, 14) for l in range(2, 11)] + [h * 16 + l for h in (14, 15) for l in range(1, 11)])
assert len(AC_VALS) == sum(AC_BITS) == 162 and len(set(AC_VALS)) == 162


def codes(bits, vals):
    """The canonical Huffman code of each symbol: {symbol: (code, length)}."""
    out, code, k = {}, 0, 0
    for length, n in enumerate(bits, start=1):
        for _ in range(n):
            out[vals[k]] = (code, length)
            code += 1
            k += 1
        code <<= 1
    return out


def segment(marker, body):
    return b"\xff" + bytes([marker]) + struct.pack(">H", len(body) + 2) + body


def flat_jpeg(samples):
    """A baseline JPEG, SIZE square, of one colour: `samples` is (Y, Cb, Cr) or (grey,). Quantisation is all ones."""
    dc, ac = codes(DC_BITS, DC_VALS), codes(AC_BITS, AC_VALS)
    out = [b"\xff\xd8", segment(0xE0, b"JFIF\0\x01\x01\0\0\x01\0\x01\0\0"), segment(0xDB, b"\0" + bytes([1]) * 64)]
    n = len(samples)
    out.append(segment(0xC0, b"\x08" + struct.pack(">HH", SIZE, SIZE) + bytes([n]) + b"".join(bytes([i + 1, 0x11, 0]) for i in range(n))))
    out.append(segment(0xC4, b"\x00" + bytes(DC_BITS) + bytes(DC_VALS)))
    out.append(segment(0xC4, b"\x10" + bytes(AC_BITS) + bytes(AC_VALS)))
    out.append(segment(0xDA, bytes([n]) + b"".join(bytes([i + 1, 0x00]) for i in range(n)) + b"\0\x3f\0"))
    acc, nbits, data = 0, 0, bytearray()

    def put(code, length):
        nonlocal acc, nbits
        acc, nbits = (acc << length) | code, nbits + length
        while nbits >= 8:
            byte = (acc >> (nbits - 8)) & 0xFF
            data.append(byte)
            if byte == 0xFF:
                data.append(0)
            nbits -= 8
        acc &= (1 << nbits) - 1

    last = [0] * n
    for _ in range((SIZE // 8) ** 2):
        for c, value in enumerate(samples):
            coefficient = 8 * (value - 128)  # a flat block's DC, and with it the whole block
            diff, last[c] = coefficient - last[c], coefficient
            size = abs(diff).bit_length()
            put(*dc[size])
            if size:
                put(diff if diff > 0 else diff + (1 << size) - 1, size)
            put(*ac[0x00])
    if nbits:
        put((1 << (8 - nbits)) - 1, 8 - nbits)
    return b"".join(out) + bytes(data) + b"\xff\xd9"


def ycbcr(r, g, b):
    y = 0.299 * r + 0.587 * g + 0.114 * b
    cb = 128 - 0.168736 * r - 0.331264 * g + 0.5 * b
    cr = 128 + 0.5 * r - 0.418688 * g - 0.081312 * b
    return tuple(max(0, min(255, round(v))) for v in (y, cb, cr))


XMP = b"http://ns.adobe.com/xap/1.0/\0"
ISO = b"urn:iso:std:iso:ts:21496:-1\0"
PRIMARY_XMP = ('<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="Adobe XMP Core 5.1.2"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
               '<rdf:Description xmlns:Container="http://ns.google.com/photos/1.0/container/" xmlns:Item="http://ns.google.com/photos/1.0/container/item/" '
               'xmlns:hdrgm="http://ns.adobe.com/hdr-gain-map/1.0/" hdrgm:Version="1.0"><Container:Directory><rdf:Seq>'
               '<rdf:li rdf:parseType="Resource"><Container:Item Item:Semantic="Primary" Item:Mime="image/jpeg"/></rdf:li>'
               '<rdf:li rdf:parseType="Resource"><Container:Item Item:Semantic="GainMap" Item:Mime="image/jpeg" Item:Length="%d"/></rdf:li>'
               '</rdf:Seq></Container:Directory></rdf:Description></rdf:RDF></x:xmpmeta>\n')
GAIN_XMP = ('<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="Adobe XMP Core 5.1.2"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
            '<rdf:Description rdf:about="" xmlns:hdrgm="http://ns.adobe.com/hdr-gain-map/1.0/" hdrgm:Version="1.0" hdrgm:GainMapMin="0" '
            'hdrgm:GainMapMax="%s" hdrgm:Gamma="1" hdrgm:OffsetSDR="0" hdrgm:OffsetHDR="0" hdrgm:HDRCapacityMin="0" hdrgm:HDRCapacityMax="%s" '
            'hdrgm:BaseRenditionIsHDR="False"/></rdf:RDF></x:xmpmeta>\n')
MPF_BODY = 86


def assemble(base, gain, boost):
    """The two JPEGs as one file: the base first, saying where the gain map is, then the gain map, saying what it means."""
    stops = math.log2(boost)
    shown = "%.6g" % stops
    numerator, denominator = round(stops * 2 ** 22), 2 ** 22
    iso = struct.pack(">HHB", 0, 0, 0x40) + struct.pack(">II", 0, 1) + struct.pack(">II", numerator, denominator) + struct.pack(">iI", 0, 1) \
        + struct.pack(">iI", numerator, denominator) + struct.pack(">II", 1, 1) + struct.pack(">iI", 0, 1) + struct.pack(">iI", 0, 1)
    assert len(iso) == 61
    secondary = gain[:2] + segment(0xE1, XMP + (GAIN_XMP % (shown, shown)).encode()) + segment(0xE2, ISO + iso) + gain[2:]
    app0_end = 2 + 2 + struct.unpack(">H", base[4:6])[0]
    assert base[2:4] == b"\xff\xe0"
    sos = base.index(b"\xff\xda")
    head = base[:app0_end] + segment(0xE1, XMP + (PRIMARY_XMP % len(secondary)).encode()) + segment(0xE2, ISO + bytes(4))
    middle, tail = base[app0_end:sos], base[sos:]
    primary_length = len(head) + len(middle) + 4 + MPF_BODY + len(tail)
    mark = len(head) + len(middle) + 8  # where "MM" is: offsets in the index are counted from it
    mpf = b"MPF\0MM" + struct.pack(">HI", 0x2A, 8) + struct.pack(">H", 3) \
        + struct.pack(">HHI", 0xB000, 7, 4) + b"0100" + struct.pack(">HHII", 0xB001, 4, 1, 2) + struct.pack(">HHII", 0xB002, 7, 32, 50) \
        + struct.pack(">I", 0) + struct.pack(">IIII", 0x00030000, primary_length, 0, 0) + struct.pack(">IIII", 0, len(secondary), primary_length - mark, 0)
    assert len(mpf) == MPF_BODY
    return head + middle + segment(0xE2, mpf) + tail + secondary


def swatch(colour, boost):
    c = colour.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    if len(c) != 6:
        raise ValueError("a colour is #RGB or #RRGGBB")
    rgb = tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    if not boost > 1:
        raise ValueError("a boost is above 1: the multiple of the colour's own light")
    return assemble(flat_jpeg(ycbcr(*rgb)), flat_jpeg((255,)), boost)


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("colour", help="#RRGGBB: what a screen without HDR shows")
    p.add_argument("--boost", type=float, default=3.0, help="how many times brighter on a screen with the headroom (default 3)")
    p.add_argument("--out", help="write the JPEG here, where a data URI is not wanted")
    args = p.parse_args()
    try:
        data = swatch(args.colour, args.boost)
    except ValueError as e:
        print("hdr_swatch.py: %s" % e, file=sys.stderr)
        return 2
    if args.out:
        open(args.out, "wb").write(data)
        print("%s  %d bytes" % (args.out, len(data)))
    else:
        print('url("data:image/jpeg;base64,%s")' % base64.b64encode(data).decode())
    return 0


if __name__ == "__main__":
    sys.exit(main())
