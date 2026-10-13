#include "stdafx.h"
#ifdef ENABLE_INVENTORY_SORT
#include "char.h"
#include "desc.h"
#include "item.h"
#include "item_manager.h"
#include "log.h"
#include "questmanager.h"
#include "common/inventory_sort.h"
#include <unordered_map>
#include <unordered_set>
namespace {
bool SameStack(LPITEM a,LPITEM b){
    if(a->GetVnum()!=b->GetVnum() || !a->IsStackable() || IS_SET(a->GetAntiFlag(),ITEM_ANTIFLAG_STACK))return false;
    for(int i=0;i<ITEM_SOCKET_MAX_NUM;++i)if(a->GetSocket(i)!=b->GetSocket(i))return false;
    for(int i=0;i<ITEM_ATTRIBUTE_MAX_NUM;++i)
        if(a->GetAttributeType(i)!=b->GetAttributeType(i) || a->GetAttributeValue(i)!=b->GetAttributeValue(i))return false;
    return true;
}
}
void CHARACTER::SortInventory(const inventory_sort::Request& request){
    if(!IsPC() || !GetDesc() || !inventory_sort::Valid(request))return;
    if(m_sortSequence && request.sequence<=m_sortSequence)return;
    m_sortSequence=request.sequence;
    if(uint32_t(get_dword_time()-m_lastSort)<2000){ChatPacket(CHAT_TYPE_INFO,"Siralama icin biraz bekleyin.");return;}
    if(IsDead() || IsStun() || !CanHandleItem() || GetExchange() || IsOpenSafebox() || GetMyShop() || GetShopOwner() ||
       quest::CQuestManager::instance().GetPCForce(GetPlayerID())->IsRunning()){
        ChatPacket(CHAT_TYPE_INFO,"Su an envanter siralanamaz; acik pencereleri kapatip tekrar deneyin.");return;
    }
    m_lastSort=get_dword_time();
    // Anchors only: multi-cell items appear once, at their top cell.
    std::vector<LPITEM> items;
    for(uint16_t cell=0;cell<INVENTORY_MAX_NUM;++cell){
        LPITEM item=GetInventoryItem(cell);
        if(!item)continue;
        if(item->GetCell()!=cell || item->IsExchanging() || item->isLocked()){
            ChatPacket(CHAT_TYPE_INFO,"Kilitli veya islemdeki bir esya var; siralama yapilmadi.");return;
        }
        items.push_back(item);
    }
    // 1) Merge identical stacks (same vnum, sockets and bonuses) into the earliest cells.
    for(size_t i=0;i<items.size();++i){
        LPITEM target=items[i];
        if(!target || target->GetCount()>=ITEM_MAX_COUNT)continue;
        for(size_t j=i+1;j<items.size() && target->GetCount()<ITEM_MAX_COUNT;++j){
            LPITEM source=items[j];
            if(!source || !SameStack(target,source))continue;
            const DWORD move=MIN(DWORD(ITEM_MAX_COUNT)-target->GetCount(),source->GetCount());
            const DWORD left=source->GetCount()-move;
            target->SetCount(target->GetCount()+move);
            if(left)source->SetCount(left);
            else{source->SetCount(0);items[j]=nullptr;} // SetCount(0) removes, unlinks quickslots and destroys
        }
    }
    items.erase(std::remove(items.begin(),items.end(),nullptr),items.end());
    // 2) Plan the whole layout before touching anything; abort if it cannot hold every item.
    std::vector<inventory_sort::Entry> entries;entries.reserve(items.size());
    for(LPITEM item:items){
        inventory_sort::Entry e;e.id=item->GetID();e.cell=item->GetCell();e.size=item->GetSize();
        e.type=item->GetType();e.subtype=item->GetSubType();e.category=inventory_sort::Category(e.type);
        e.vnum=item->GetVnum();e.count=item->GetCount();entries.push_back(e);
    }
    std::vector<uint16_t> cells;
    if(!inventory_sort::Plan(entries,cells)){
        ChatPacket(CHAT_TYPE_INFO,"Esyalar siralanmis duzene sigmiyor; yiginlar birlestirildi, yerler degismedi.");return;
    }
    // 3) Detach all, then place all: no intermediate state can overlap or drop an item.
    std::unordered_map<uint16_t,uint16_t> moves;
    for(size_t i=0;i<items.size();++i)if(items[i]->GetCell()!=cells[i])moves[items[i]->GetCell()]=cells[i];
    if(moves.empty()){ChatPacket(CHAT_TYPE_INFO,"Envanter zaten sirali.");return;}
    std::vector<LPITEM> moved;
    for(size_t i=0;i<items.size();++i)if(items[i]->GetCell()!=cells[i]){items[i]->RemoveFromCharacter();moved.push_back(items[i]);}
    for(size_t i=0;i<items.size();++i)
        if(!items[i]->GetOwner())SetItem(TItemPos(INVENTORY,cells[i]),items[i]); // anchors kept in place still have an owner
    RemapItemQuickslots(moves);
    sys_log(0,"INVENTORY_SORT %s moved %u items",GetName(),unsigned(moved.size()));
    ChatPacket(CHAT_TYPE_INFO,"Envanter siralandi.");
}
#endif
