cmake_minimum_required(VERSION 3.13)
project(mDNSMacOS9Retro68 C)

if(NOT CMAKE_SYSTEM_NAME STREQUAL "RetroPPC")
    message(FATAL_ERROR "Use Retro68's classic PowerPC toolchain file")
endif()

get_filename_component(_retro68_bin "${CMAKE_C_COMPILER}" DIRECTORY)
get_filename_component(_retro68_root "${_retro68_bin}" DIRECTORY)
set(RETRO68_UNIVERSAL_ROOT "${_retro68_root}/universal" CACHE PATH
    "Prepared Apple Universal Interfaces")
if(NOT EXISTS "${_retro68_root}/powerpc-apple-macos/include/OpenTransport.h")
    message(FATAL_ERROR
        "Switch Retro68's PowerPC target to Universal Interfaces and rebuild "
        "libretrocrt before building this CFM library")
endif()
foreach(_required
        CIncludes/OpenTransport.h
        CIncludes/OpenTptInternet.h
        CIncludes/OpenTptClient.h
        CIncludes/CodeFragments.h
        libppc/libInterfaceLib.a
        libppc/libOpenTransportLib.a
        libppc/libOpenTptInternetLib.a
        libppc/libOpenTransportExtnPPC.a
        libppc/libTextCommon.a
        libppc/libUnicodeConverter.a)
    if(NOT EXISTS "${RETRO68_UNIVERSAL_ROOT}/${_required}")
        message(FATAL_ERROR "Missing ${RETRO68_UNIVERSAL_ROOT}/${_required}")
    endif()
endforeach()

set(_root "${CMAKE_CURRENT_SOURCE_DIR}/../..")
add_library(MDNSMacOS9 SHARED
    "${_root}/mDNSCore/mDNS.c"
    "${_root}/mDNSCore/DNSCommon.c"
    "${_root}/mDNSCore/uDNS.c"
    "${_root}/mDNSCore/DNSDigest.c"
    "${_root}/mDNSShared/dnssd_clientlib.c"
    "${_root}/mDNSShared/dnssd_clientshim.c"
    "${_root}/mDNSMacOS9/mDNSMacOS9.c"
    "${_root}/mDNSMacOS9/mDNSLibrary.c"
    retro68_cfm_runtime.c)

target_include_directories(MDNSMacOS9 BEFORE PRIVATE
    "${RETRO68_UNIVERSAL_ROOT}/CIncludes"
    "${_root}/mDNSCore"
    "${_root}/mDNSShared"
    "${_root}/mDNSMacOS9")
target_compile_options(MDNSMacOS9 PRIVATE
    -include "${CMAKE_CURRENT_SOURCE_DIR}/prefix.h"
    -Wno-unknown-pragmas)
target_link_libraries(MDNSMacOS9 PRIVATE
    "${RETRO68_UNIVERSAL_ROOT}/libppc/libOpenTransportExtnPPC.a"
    "${RETRO68_UNIVERSAL_ROOT}/libppc/libOpenTptInternetLib.a"
    "${RETRO68_UNIVERSAL_ROOT}/libppc/libOpenTransportLib.a"
    "${RETRO68_UNIVERSAL_ROOT}/libppc/libTextCommon.a"
    "${RETRO68_UNIVERSAL_ROOT}/libppc/libUnicodeConverter.a"
    "${RETRO68_UNIVERSAL_ROOT}/libppc/libInterfaceLib.a")
set_target_properties(MDNSMacOS9 PROPERTIES
    LINK_FLAGS "-Wl,-bexpfull -Wl,-emDNS_CFMInit")

add_custom_command(
    OUTPUT MDNSMacOS9.pef
    COMMAND "${MAKE_PEF}" "$<TARGET_FILE:MDNSMacOS9>" -o MDNSMacOS9.pef
    COMMAND python3 "${CMAKE_CURRENT_SOURCE_DIR}/set_cfm_hooks.py"
            "$<TARGET_FILE:MDNSMacOS9>" MDNSMacOS9.pef
            "${CMAKE_NM}"
    DEPENDS MDNSMacOS9 "${CMAKE_CURRENT_SOURCE_DIR}/set_cfm_hooks.py")

add_custom_command(
    OUTPUT MDNSLibraryResources.retro68.r
    COMMAND python3 "${CMAKE_CURRENT_SOURCE_DIR}/prepare_resources.py"
            "${_root}/mDNSMacOS9/mDNSLibraryResources.r"
            MDNSLibraryResources.retro68.r
    DEPENDS "${_root}/mDNSMacOS9/mDNSLibraryResources.r"
            "${CMAKE_CURRENT_SOURCE_DIR}/prepare_resources.py")

add_custom_command(
    OUTPUT MDNSMacOS9.bin
    COMMAND "${REZ}"
            "${CMAKE_CURRENT_SOURCE_DIR}/cfm.r"
            MDNSLibraryResources.retro68.r
            -I"${REZ_INCLUDE_PATH}"
            -o MDNSMacOS9.bin
            --cc MDNSMacOS9.dsk --cc MDNSMacOS9
            -t shlb -c mDNS --data MDNSMacOS9.pef
    DEPENDS MDNSMacOS9.pef
            "${CMAKE_CURRENT_SOURCE_DIR}/cfm.r"
            MDNSLibraryResources.retro68.r)
add_custom_target(MDNSMacOS9_PACKAGE ALL DEPENDS MDNSMacOS9.bin)
