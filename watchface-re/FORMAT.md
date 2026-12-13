# oraimo Watch Nova 2R (OSW-834, fw V1.2.2) — custom watch-face format notes

Captured from the oraimo Health iOS app installing two custom dials (solid red, solid blue).
All multi-byte values little-endian unless noted. Status: images fully decoded; checksums unknown.

## Bluetooth transport (GATT handles as seen in the capture)
| Handle | Direction | Use |
|---|---|---|
| 0x0020 | phone → watch (write cmd) | control frames |
| 0x0022 | watch → phone (notify)    | control replies |
| 0x0029 | phone → watch (write cmd) | bulk file data, 256-byte packets |

Control frame: `FE EA 20 <total_len> <cmd> <payload...>`

| Frame | Meaning (best guess) |
|---|---|
| `b4 26 03 01 00 01 01 01 ff ff ff 01 ab 00 8b 00 07 8e 00 3e 00 ...` | custom-dial settings (ffffff = time colour white?; other fields unknown) |
| reply `b4 26 01 d2 01 d2 01 e9 00 18 01 18 01 e9 00 b5 00 41 00 b5 00 1a 00` | watch geometry: 466x466 screen, centre 233, preview 280x280, ... |
| `6e 00 00 <u16 BE file size>` | start file transfer |
| reply `ba 01 00 20` | block size 0x2000 (8192 bytes)? |
| reply `6e 00 <n>` | watch requests block n (8192 bytes = 32 x 256-byte packets) |
| reply `6e ff ff <2 bytes>` | transfer complete + watch-computed value (checksum? algorithm unknown) |
| `6e 00 00 00 00` | phone acknowledges end |
| `29` / reply `29 04`, `b4 12`, `b4 10` | status queries after install |

## File layout ("UBG CODE")
| Offset | Size | Field |
|---|---|---|
| 0x00 | 8 | magic `UBG CODE` |
| 0x08 | 4 | (end of last image block) − 0x0C |
| 0x0C | 4 | 1 |
| 0x18 | 4 | offset of 2nd image block, relative to 0x100 |
| 0x100 | … | image block 0: preview, 280x280 (35x35 tiles) |
| … | … | padding `ff` to 4-byte alignment |
| … | … | image block 1: background, 472x472 (59x59 tiles; screen is 466) |
| end−2 | 2 | unknown (checksum? not any standard CRC-16 / sum tested) |

### Image block
`05 02 00 00` | u32 size (bytes after this 8-byte header) | tile table | tile data

* Tile table: one u32 per 8x8 tile, row-major. bits 0–21 = offset of the tile's data
  (relative to the start of the table), bits 22–31 = byte length of the tile's data.
* Tile data: 64 pixels, row-major inside the tile, RLE-compressed:
  * `1ccccccc` + 1 pixel → repeat that pixel c times
  * `0ccccccc` + c pixels → c literal pixels
* Pixel: RGB565, little-endian (red = `00 f8`, blue = `1f 00`).
* The app masks the image to a circle with black outside.

## Open questions
1. The final 2 bytes of the file, and the value in `6e ff ff ..`.
2. The meaning of the `b4 26` settings fields (time position / style / colour).
3. Whether the watch validates (1) at all.
