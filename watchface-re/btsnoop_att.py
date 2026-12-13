#!/usr/bin/env python3
"""Extract Bluetooth LE (ATT) traffic from an Android btsnoop_hci.log.

Usage:
    python3 btsnoop_att.py btsnoop_hci.log [out_dir]

Writes to out_dir (default: ./capture_out):
  att.csv            every ATT write / notification: time, direction, opcode, handle, length, hex
  handle_XXXX_<dir>.bin   all payloads per handle+direction, concatenated in order
Prints a summary of bytes per handle: the watch-face transfer is the
handle with by far the most bytes written phone -> watch.
"""
import csv, os, struct, sys
from collections import defaultdict

ATT_OPS = {0x12: "write_req", 0x52: "write_cmd", 0x1B: "notify", 0x1D: "indicate",
           0x16: "prep_write", 0x0B: "read_rsp", 0x0A: "read_req"}

def records(path):
    with open(path, "rb") as f:
        hdr = f.read(16)
        if hdr[:8] != b"btsnoop\0":
            sys.exit("Not a btsnoop file")
        _ver, link = struct.unpack(">II", hdr[8:16])
        while True:
            rh = f.read(24)
            if len(rh) < 24:
                return
            _orig, incl, flags, _drops, ts = struct.unpack(">IIIIq", rh)
            data = f.read(incl)
            if link == 1002:            # H4: first byte is the packet type
                if not data or data[0] != 0x02:
                    continue            # not ACL data
                data = data[1:]
            elif link != 1001:
                continue
            yield ts, flags & 1, data   # flags bit0: 0 = phone->watch, 1 = watch->phone

def att_packets(path):
    """Reassemble ACL fragments into L2CAP frames and yield ATT PDUs."""
    pending = {}
    for ts, rx, acl in records(path):
        if len(acl) < 4:
            continue
        hf, ln = struct.unpack("<HH", acl[:4])
        handle, pb = hf & 0x0FFF, (hf >> 12) & 0x3
        body = acl[4:4 + ln]
        key = (handle, rx)
        if pb in (0b00, 0b10):          # start of an L2CAP frame
            pending[key] = bytearray(body)
        elif key in pending:            # continuation
            pending[key] += body
        else:
            continue
        buf = pending[key]
        if len(buf) < 4:
            continue
        l2len, cid = struct.unpack("<HH", buf[:4])
        if len(buf) < 4 + l2len:
            continue                    # wait for more fragments
        del pending[key]
        if cid == 0x0004:               # ATT channel
            yield ts, rx, bytes(buf[4:4 + l2len])

def main():
    path = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "capture_out"
    os.makedirs(out, exist_ok=True)
    streams = defaultdict(bytearray)
    counts = defaultdict(int)
    t0 = None
    with open(os.path.join(out, "att.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["t_sec", "dir", "op", "handle", "len", "hex"])
        for ts, rx, pdu in att_packets(path):
            op = pdu[0]
            if op not in ATT_OPS or op in (0x0A,) or len(pdu) < 3:
                continue
            h = struct.unpack("<H", pdu[1:3])[0] if op != 0x0B else 0
            val = pdu[3:] if op != 0x0B else pdu[1:]
            d = "watch->phone" if rx else "phone->watch"
            t0 = ts if t0 is None else t0
            w.writerow([f"{(ts - t0) / 1e6:.3f}", d, ATT_OPS[op], f"0x{h:04x}", len(val), val.hex()])
            streams[(h, d)] += val
            counts[(h, d)] += 1
    print(f"{'handle':8} {'direction':14} {'packets':>8} {'bytes':>10}")
    for (h, d), data in sorted(streams.items(), key=lambda kv: -len(kv[1])):
        print(f"0x{h:04x}   {d:14} {counts[(h, d)]:>8} {len(data):>10}")
        tag = "tx" if d == "phone->watch" else "rx"
        with open(os.path.join(out, f"handle_{h:04x}_{tag}.bin"), "wb") as fb:
            fb.write(data)
    print(f"\nWrote {out}/att.csv and per-handle .bin files")

if __name__ == "__main__":
    main()
