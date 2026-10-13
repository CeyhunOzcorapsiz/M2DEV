#pragma once
#include "account_storage.h"
#include "material_storage_rules.h"
namespace AccountStorage {
inline bool Eligible(const TItemTable& p){
    if(!p.bSize || p.bSize>3 || p.dwVnumRange || (p.dwAntiFlags&(ITEM_ANTIFLAG_GIVE|ITEM_ANTIFLAG_SAFEBOX|ITEM_ANTIFLAG_SAVE)))return false;
    // Referenced/quest/pet/unique/timed identities stay in their original systems.
    switch(p.bType){case ITEM_WEAPON:case ITEM_ARMOR:case ITEM_USE:case ITEM_AUTOUSE:case ITEM_MATERIAL:case ITEM_METIN:case ITEM_FISH:case ITEM_ROD:case ITEM_RESOURCE:case ITEM_SKILLBOOK:case ITEM_TREASURE_BOX:case ITEM_TREASURE_KEY:case ITEM_SKILLFORGET:case ITEM_GIFTBOX:case ITEM_PICK:case ITEM_BELT:break;default:return false;}
    for(const auto& limit:p.aLimits)if(limit.bType>LIMIT_CON)return false;
    return true;
}
inline TPlayerItem PlayerItem(const Row& r,uint32_t player,uint16_t cell){
    TPlayerItem item{};item.id=r.id;item.owner=player;item.window=INVENTORY;item.pos=cell;item.vnum=r.vnum;item.count=r.amount;
    for(unsigned i=0;i<3;++i)item.alSockets[i]=r.sockets[i];
    for(unsigned i=0;i<7;++i){item.aAttr[i].bType=r.attrs[i].type;item.aAttr[i].sValue=r.attrs[i].value;}return item;
}
}
