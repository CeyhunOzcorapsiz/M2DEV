// Unity Client Wire Protocol Alignment Regression Test
// Validates that all C++ network structs have identical byte sizes and layout
// as their C# counterparts defined in rokin2-unity/Assets/Scripts/Protocol/

#include <cstdio>
#include <cstddef>
#include <cstdint>
#include <cstdlib>

#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#else
#include "libthecore/typedef.h"
#endif

#include "common/packet_headers.h"
#include "common/tables.h"
#include "game/packet_structs.h"
#include "common/emblem_packets.h"
#include "common/seal_vault.h"

int main()
{
    // Authentication & Account
    static_assert(sizeof(TPacketGCKeyChallenge) == 72, "KeyChallenge wire mismatch");
    static_assert(sizeof(TPacketCGKeyResponse) == 68, "KeyResponse wire mismatch");
    static_assert(sizeof(TPacketGCKeyComplete) == 76, "KeyComplete wire mismatch");
    static_assert(sizeof(TPacketGCAuthSuccess) == 9, "AuthSuccess wire mismatch");
    static_assert(sizeof(TPacketCGClientVersion) == 70 && sizeof(TPacketGCPing) == 8);
    static_assert(sizeof(TPacketCGLogin2) == 39, "TPacketCGLogin2 wire size mismatch (expected 39)");
    static_assert(sizeof(TPacketCGLogin3) == 52, "TPacketCGLogin3 wire size mismatch (expected 52)");
    static_assert(sizeof(TPacketCGPlayerSelect) == 5, "TPacketCGPlayerSelect wire size mismatch (expected 5)");
    static_assert(sizeof(TPacketCGEnterGame) == 4, "TPacketCGEnterGame wire size mismatch (expected 4)");
    static_assert(sizeof(TSimplePlayer) == 104, "TSimplePlayer wire size mismatch (expected 104)");
    static_assert(sizeof(TPacketGCLoginSuccess) == 496, "TPacketGCLoginSuccess wire size mismatch (expected 496)");
    static_assert(sizeof(TPacketGCLoginFailure) == 13, "TPacketGCLoginFailure wire size mismatch (expected 13)");

    // Movement
    static_assert(sizeof(TPacketCGMove) == 19, "TPacketCGMove wire size mismatch (expected 19)");
    static_assert(sizeof(TPacketGCMove) == 27, "TPacketGCMove wire size mismatch (expected 27)");

    // Combat
    static_assert(sizeof(EmblemNet::State)==19 && EmblemNet::GCState==0x0371);
    static_assert(sizeof(EmblemNet::Input)==9 && EmblemNet::CGInput==0x0370);
    static_assert(sizeof(TPacketCGUseSkill)==12);
    static_assert(CG::TARGET == 0x0A01 && sizeof(TPacketCGTarget) == 8 && offsetof(TPacketCGTarget, dwVID) == 4);
    static_assert(sizeof(TPacketCGAttack) == 11, "TPacketCGAttack wire size mismatch (expected 11)");
    static_assert(sizeof(TPacketGCDamageInfo) == 13, "TPacketGCDamageInfo wire size mismatch (expected 13)");
    static_assert(sizeof(TPacketGCDead) == 8, "TPacketGCDead wire size mismatch (expected 8)");

    // Entity Lifecycle
    static_assert(sizeof(TPacketGCCharacterAdd) == 38, "TPacketGCCharacterAdd wire size mismatch (expected 38)");
    static_assert(sizeof(TPacketGCCharacterAdditionalInfo) == 97, "TPacketGCCharacterAdditionalInfo wire size mismatch (expected 97)");
    static_assert(sizeof(TPacketGCCharacterDelete) == 8, "TPacketGCCharacterDelete wire size mismatch (expected 8)");
    static_assert(sizeof(TPacketGCMainCharacter) == 118);
    static_assert(offsetof(TPacketGCMainCharacter, lx) == 104 && offsetof(TPacketGCMainCharacter, empire) == 116);
    static_assert(sizeof(TPacketGCSyncPositionElement) == 12 && sizeof(TPacketGCSyncPosition) == 4);
    static_assert(CHAR_TYPE_MONSTER == 0 && CHAR_TYPE_STONE == 2 && CHAR_TYPE_PC == 6 && CHAR_TYPE_HORSE == 8);

    // Items & Inventory
    static_assert(sizeof(TItemPos) == 3, "TItemPos wire size mismatch (expected 3)");
    static_assert(sizeof(TPlayerItemAttribute) == 3, "TPlayerItemAttribute wire size mismatch (expected 3)");
    static_assert(sizeof(TPacketGCItemSet) == 54, "TPacketGCItemSet wire size mismatch (expected 54)");
    static_assert(sizeof(TPacketGCItemDel) == 7, "TPacketGCItemDel wire size mismatch (expected 7)");
    static_assert(sizeof(TPacketGCItemGroundAdd) == 24 && offsetof(TPacketGCItemGroundAdd, dwVID) == 16);
    static_assert(sizeof(TPacketGCItemOwnership) == 73 && sizeof(TPacketGCItemGroundDel) == 8);
    static_assert(sizeof(TPacketCGItemPickup) == 8);

    // Modern Overhauls: Seal Vault
    static_assert(sizeof(SealVault::Request) == 12, "SealVault::Request wire size mismatch (expected 12)");
    static_assert(sizeof(SealVault::Result) == 11, "SealVault::Result wire size mismatch (expected 11)");

    // Modern Overhauls: Mailbox
    static_assert(sizeof(Mailbox::Request) == 17, "Mailbox::Request wire size mismatch (expected 17)");
    static_assert(sizeof(Mailbox::Row) == 51, "Mailbox::Row wire size mismatch (expected 51)");

    // Modern Overhauls: Dungeon Flow
    static_assert(sizeof(DungeonFlow::Hud) == 15, "DungeonFlow::Hud wire size mismatch (expected 15)");

    static_assert(sizeof(MaterialStorage::Request)==21);
    static_assert(offsetof(MaterialStorage::Request,vnum)==11 && offsetof(MaterialStorage::Request,amount)==15 && offsetof(MaterialStorage::Request,cursor)==17);
    static_assert(sizeof(AccountStorage::Request)==19);
    static_assert(offsetof(AccountStorage::Request,item)==11 && offsetof(AccountStorage::Request,cursor)==15);
    std::puts("unity_wire_tests: Production packet layouts match C# wire layout exactly.");
    return 0;
}
