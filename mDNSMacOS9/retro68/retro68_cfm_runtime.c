#include <CodeFragments.h>

/* CodeWarrior supplies these hooks. This C-only target has no constructors;
   Retro68's CFM initialization still needs a Mac OS 9 runtime check. */
pascal OSErr __initialize(const CFragInitBlock *block)
{
    (void)block;
    return noErr;
}

pascal void __terminate(void)
{
}
