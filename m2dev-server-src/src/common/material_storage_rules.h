#pragma once
#include "tables.h"
#include "item_length.h"
#include "material_storage.h"
namespace MaterialStorage {
inline bool Eligible(const TItemTable& p) {
    if((p.bType!=ITEM_MATERIAL && p.bType!=ITEM_RESOURCE) || p.bSize!=1 || p.dwVnumRange ||
       !(p.dwFlags&ITEM_FLAG_STACKABLE) || (p.dwAntiFlags&(ITEM_ANTIFLAG_GIVE|ITEM_ANTIFLAG_SAFEBOX)))return false;
    for(const auto& limit:p.aLimits)if(limit.bType)return false;
    return true;
}
inline std::string ItemUpsert(const TPlayerItem& p) {
    std::string columns="id,owner_id,window,pos,count,vnum",values=std::to_string(p.id)+","+std::to_string(p.owner)+","+std::to_string(p.window)+","+std::to_string(p.pos)+","+std::to_string(p.count)+","+std::to_string(p.vnum);
    std::string update="owner_id=VALUES(owner_id),window=VALUES(window),pos=VALUES(pos),count=VALUES(count),vnum=VALUES(vnum)";
    for(unsigned i=0;i<ITEM_SOCKET_MAX_NUM;++i){const auto name="socket"+std::to_string(i);columns+=","+name;values+=","+std::to_string(static_cast<uint32_t>(p.alSockets[i]));update+=","+name+"=VALUES("+name+")";}
    for(unsigned i=0;i<ITEM_ATTRIBUTE_MAX_NUM;++i){for(unsigned v=0;v<2;++v){const auto name=std::string(v?"attrvalue":"attrtype")+std::to_string(i);columns+=","+name;values+=","+std::to_string(v?p.aAttr[i].sValue:p.aAttr[i].bType);update+=","+name+"=VALUES("+name+")";}}
    // Preserve DB-only socket3..5; REPLACE would discard those fields before validation.
    return "INSERT INTO item ("+columns+") VALUES("+values+") ON DUPLICATE KEY UPDATE "+update;
}
}
