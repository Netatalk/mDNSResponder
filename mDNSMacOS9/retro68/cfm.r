#include "CodeFragments.r"

/* Name used by mDNSLibraryLoader.c's GetSharedLibrary call. */
resource 'cfrg' (0) {
    {
        kPowerPCCFragArch, kIsCompleteCFrag, kNoVersionNum, kNoVersionNum,
        kDefaultStackSize, kNoAppSubFolder,
        kImportLibraryCFrag, kDataForkCFragLocator,
        kZeroOffset, kCFragGoesToEOF,
        "Darwin;mDNS"
    }
};
