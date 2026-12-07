#!/usr/bin/env python3
"""Set PEF loader init/term vectors from exported XCOFF descriptors.

Retro68 MakePEF currently emits -1 for both vectors. The mDNS library needs
CFM to call mDNS_CFMInit/mDNS_CFMTerm on load/unload.
"""

import pathlib
import re
import struct
import subprocess
import sys


def descriptor_address(nm_output: str, name: str) -> int:
    matches = re.findall(rf"^([0-9a-fA-F]+) D {re.escape(name)}$", nm_output, re.M)
    if len(matches) != 1:
        raise ValueError(f"expected one exported descriptor for {name}, got {matches}")
    return int(matches[0], 16)


def main() -> None:
    xcoff = pathlib.Path(sys.argv[1])
    pef = pathlib.Path(sys.argv[2])
    nm = sys.argv[3]
    symbols = subprocess.check_output([nm, str(xcoff)], text=True)
    init_offset = descriptor_address(symbols, "mDNS_CFMInit")
    term_offset = descriptor_address(symbols, "mDNS_CFMTerm")

    data = bytearray(pef.read_bytes())
    if data[:12] != b"Joy!peffpwpc":
        raise ValueError("not a PowerPC PEF container")
    section_count = struct.unpack_from(">H", data, 32)[0]
    loader_offset = None
    data_length = None
    for section in range(section_count):
        base = 40 + section * 28
        kind = data[base + 24]
        if kind == 1:
            data_length = struct.unpack_from(">I", data, base + 8)[0]
            if section != 1:
                raise ValueError("expected data section at index 1")
        if kind == 4:
            loader_offset = struct.unpack_from(">I", data, base + 20)[0]
    if loader_offset is None or data_length is None:
        raise ValueError("missing PEF data or loader section")
    if init_offset >= data_length or term_offset >= data_length:
        raise ValueError("CFM hook descriptor lies outside PEF data section")
    if struct.unpack_from(">i", data, loader_offset + 8)[0] != -1:
        raise ValueError("PEF already has an initialization vector")
    if struct.unpack_from(">i", data, loader_offset + 16)[0] != -1:
        raise ValueError("PEF already has a termination vector")

    struct.pack_into(">iI", data, loader_offset + 8, 1, init_offset)
    struct.pack_into(">iI", data, loader_offset + 16, 1, term_offset)
    pef.write_bytes(data)
    print(f"CFM hooks: init=data+0x{init_offset:x}, term=data+0x{term_offset:x}")


if __name__ == "__main__":
    main()
