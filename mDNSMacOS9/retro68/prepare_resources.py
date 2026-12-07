#!/usr/bin/env python3
"""Adapt one CodeWarrior-only Rez guard for Retro68 Rez."""

import pathlib
import sys

source = pathlib.Path(sys.argv[1]).read_text()
old = '#ifndef __TYPES.R__\n#include "Types.r"\n#endif'
if source.count(old) != 1:
    raise ValueError("unexpected Types.r guard in mDNSLibraryResources.r")
pathlib.Path(sys.argv[2]).write_text(source.replace(old, '#include "Types.r"'))
