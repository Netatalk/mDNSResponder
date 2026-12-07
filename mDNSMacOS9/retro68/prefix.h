#ifndef MDNS_RETRO68_PREFIX_H
#define MDNS_RETRO68_PREFIX_H

/* CodeWarrior's target prefix defines these for the release CFM library. */
#include <stdlib.h>
#include <OpenTransport.h>
#include <OpenTptInternet.h>

/* The MPW OT protocol header declares Unix placeholder types that conflict
   with newlib's sys/types.h. Keep OT's 32-bit layout under private names. */
#define uid_t OT_uid_t
#define gid_t OT_gid_t
#define dev_t OT_dev_t
#include <OpenTptClient.h>
#undef uid_t
#undef gid_t
#undef dev_t

#define MDNS_BUILDINGSHAREDLIBRARY 2
#define MDNS_DEBUGMSGS 0
#define MDNS_ONLYSYSTEMTASK 0
#define malloc(x) OTAllocMem(x)
#define free(x) OTFreeMem(x)

#endif
