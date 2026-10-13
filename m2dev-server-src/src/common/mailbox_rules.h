#pragma once
#include "tables.h"
#include "item_length.h"
#include "mailbox.h"
namespace Mailbox {
// Timer-bound identities (real-time/wear limits, unique expiry) keep their original path:
// a claim recreates the item and must not restart or skew their clocks.
inline bool Mailable(const TItemTable& p){
    if(!p.bSize || p.bSize>3 || p.bType==ITEM_UNIQUE || p.bType==ITEM_DS || p.bType==ITEM_SPECIAL_DS)return false;
    for(const auto& limit:p.aLimits)if(limit.bType>LIMIT_CON)return false;
    return true;
}
}
