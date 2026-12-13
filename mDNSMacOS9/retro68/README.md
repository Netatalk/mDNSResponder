# Retro68 build for Mac OS 9

This directory builds the Mac OS 9 CFM shared library from the mDNSResponder
source tree with Retro68's classic PowerPC toolchain. It corresponds to the
`CFM Library for Extensions Folder` target in the original CodeWarrior 8
project. The CodeWarrior project and its source files remain in the repository.

## Requirements

- A Retro68 classic PowerPC toolchain with `MakePEF`, `Rez`, and `MakeImport`.
- Apple Universal Interfaces 3.x, including the Open Transport headers and
  PowerPC import libraries.
- CMake 3.13 or later, Ninja, and Python 3.

Prepare the Universal Interfaces headers and import libraries for Retro68. By
default, this build expects them in the toolchain's `universal` directory,
under `CIncludes` and `libppc`. Set `RETRO68_UNIVERSAL_ROOT` at CMake configure
time if they are installed elsewhere. Apple headers and libraries are not
included in this repository.

Configure the Retro68 PowerPC target to use Universal Interfaces, then rebuild
and install its `libretrocrt` against those headers. Follow the Retro68
toolchain's interface switching instructions for your installation. CMake
checks for the Open Transport headers in the PowerPC target and for the
required headers and import libraries in the Universal Interfaces directory.

## Build

From the root of an mDNSResponder checkout, configure the project with
Retro68's classic PowerPC CMake toolchain file and build it:

```sh
cmake -S mDNSMacOS9/retro68 -B build/mdns-retro68 -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE="$RETRO68_TOOLCHAIN/powerpc-apple-macos/cmake/retroppc.toolchain.cmake"
cmake --build build/mdns-retro68
```

Set `RETRO68_TOOLCHAIN` to your Retro68 toolchain installation before running
these commands. If the Universal Interfaces files are outside the toolchain's
`universal` directory, add
`-DRETRO68_UNIVERSAL_ROOT=<universal-interfaces-directory>` to the configure
command.

The build produces `MDNSMacOS9.bin` (MacBinary), `MDNSMacOS9.dsk` (HFS disk
image), `MDNSMacOS9.pef`, and an intermediate XCOFF shared library in the build
directory. The PEF has a `cfrg` resource named `Darwin;mDNS` and the original
version, icon, owner, and `sysz` resources. It exports DNS-SD entry points,
including `DNSServiceBrowse` and `DNSServiceResolve`.

## Implementation and status

`prefix.h` replaces the CodeWarrior target prefix and preserves Open
Transport's 32-bit placeholder Unix types under private names to avoid newlib
type collisions. `retro68_cfm_runtime.c` supplies the CodeWarrior C-only runtime
hooks. `set_cfm_hooks.py` fills in the PEF init and term vectors left unset by
`MakePEF`, using `mDNS_CFMInit` and `mDNS_CFMTerm`. `prepare_resources.py` adapts
a CodeWarrior Rez guard without modifying the original resource source.

The library has been built with Retro68 and successfully integrated into a
Mac OS 9 client application. This target produces the CFM shared library; it
does not build `mDNSLibraryLoader.c`, the boot-time `INIT` that registers and
loads it, or the `Searcher` example, which uses CodeWarrior-specific `SIOUX.h`.
The linker currently exports all symbols (`-bexpfull`).

Client callbacks run at Open Transport notifier time, so avoid QuickDraw and
ordinary Memory Manager calls in them; see `mDNSMacOS9/README.txt`.

## Changes to Apple's source

Each changed file records the change at the top of its `$Log` change history.

- `mDNSCore/mDNS.c`, `mDNSCore/DNSCommon.h`: the cache timing macros
  `TicksTTL()`, `RRExpireTime()`, and `MaxUnansweredQueries` moved from
  `mDNS.c` to `DNSCommon.h`, so that clients built against the core can use
  them instead of copying them. The compiled library is unchanged.
