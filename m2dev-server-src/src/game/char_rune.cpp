#include "stdafx.h"
#ifdef ENABLE_RUNE_CIRCLE
#include "char.h"
#include "desc.h"
#include "item.h"
#include "item_manager.h"
#include "shop.h"
#include "log.h"
#include "questmanager.h"
#include "rune_engine.h"
#include "common/rune_packets.h"
#include "common/emblem_rules.h"
static_assert(Rune::CircleWearOffset==SealVault::SlotCount,"Rune cells follow the seal slots");
static_assert(SealVault::WearCells==SealVault::SlotCount+Rune::WearSlots,"Rune wear cells counted in the seal vault");

// Rün Tozu that can be spent: carried in the inventory, not traded, locked or on sale.
static bool SpendableDust(const CHARACTER* ch,LPITEM item){
    return item && item->GetVnum()==Rune::DustVnum && !item->IsExchanging() && !item->isLocked() &&
        !(ch->GetMyShop() && ch->GetMyShop()->IsSellingItem(item->GetID()));
}
static uint32_t CountDust(const CHARACTER* ch){
    uint32_t n=0;
    for(int i=0;i<INVENTORY_MAX_NUM;++i){LPITEM item=ch->GetInventoryItem(i);if(SpendableDust(ch,item))n+=item->GetCount();}
    return n;
}
// Removes exactly count dust or nothing at all.
static bool SpendDust(CHARACTER* ch,uint32_t count){
    if(!count || CountDust(ch)<count)return false;
    for(int i=0;i<INVENTORY_MAX_NUM && count;++i){
        LPITEM item=ch->GetInventoryItem(i);
        if(!SpendableDust(ch,item))continue;
        const uint32_t take=std::min<uint32_t>(count,item->GetCount());
        count-=take;
        item->SetCount(item->GetCount()-take);
    }
    return true;
}

bool CHARACTER::OwnsRune(DWORD vnum) const{
    for(int cell=0;cell<DRAGON_SOUL_INVENTORY_MAX_NUM;++cell){
        LPITEM item=GetItem(TItemPos(DRAGON_SOUL_INVENTORY,cell));
        if(item && item->GetVnum()==vnum)return true;
    }
    for(uint8_t i=0;i<Rune::WearSlots;++i){
        LPITEM item=GetWear(BYTE(WEAR_MAX_NUM+Rune::CircleWearOffset+i));
        if(item && item->GetVnum()==vnum)return true;
    }
    for(int i=0;i<INVENTORY_MAX_NUM;++i){
        LPITEM item=GetInventoryItem(i);
        if(item && item->GetVnum()==vnum)return true;
    }
    return false;
}

// Rün Çemberi (K29): runes stay items in the seal vault window and wear in the cells after the
// seals. Every change goes through this packet and is validated against the whole circle.
void CHARACTER::RuneRequest(const Rune::Request& request){
    using namespace Rune;
    if(!IsPC() || !GetDesc() || !Valid(request))return;
    if(request.sequence<=m_runeSequence)return;
    m_runeSequence=request.sequence;
    Result reply{};reply.sequence=request.sequence;reply.action=request.action;reply.slot=request.slot;
    auto send=[&](uint8_t status){reply.status=status;GetDesc()->Packet(&reply,sizeof(reply));};
    // Same rule as seals: out of combat, never during a trade, shop, storage or a running quest.
    if(IsDead() || IsStun() || !CanHandleItem() || GetExchange() || IsOpenSafebox() || GetMyShop() || GetShopOwner() ||
       quest::CQuestManager::instance().GetPCForce(GetPlayerID())->IsRunning() ||
       (GetLastAttackTime() && uint32_t(get_dword_time()-GetLastAttackTime())<5000)){send(Busy);return;}
    if(request.action==DesignRune){
        // Workshop (K29): the chosen rune for a fixed amount of dust, never a roll.
        const Def* def=Find(request.cell);
        if(!def){send(Invalid);return;}
        const uint32_t cost=DesignCost[def->skillRune?1:0];
        if(CountDust(this)<cost){send(NoDust);return;}
        const int cell=GetEmptySealVaultCell();
        if(cell<0){send(Full);return;}
        LPITEM rune=ITEM_MANAGER::instance().CreateItem(VnumOf(def->id));
        if(!rune){send(Invalid);return;}
        if(!SpendDust(this,cost)){M2_DESTROY_ITEM(rune);send(NoDust);return;}
        if(!rune->AddToCharacter(this,TItemPos(DRAGON_SOUL_INVENTORY,cell)))AutoGiveItem(rune,true);
        LogManager::instance().ItemLog(this,rune,"RUNE_DESIGN",rune->GetName());
        send(Ok);return;
    }
    const bool circle=IsCircleSlot(request.slot);
    const uint8_t index=circle?request.slot:uint8_t(request.slot-SlotCount);
    const BYTE wear=BYTE(WEAR_MAX_NUM+(circle?CircleWearOffset:SkillWearOffset)+index);
    LPITEM equipped=GetWear(wear);
    if(request.action==FeedRune){
        // Dust becomes awakening xp of a worn circle rune; skill runes do not level.
        if(!circle){send(WrongKind);return;}
        const Def* def=equipped && equipped->IsSeal() && equipped->GetSubType()==SEAL_RUNE?FromVnum(equipped->GetVnum()):nullptr;
        if(!def || def->skillRune){send(Invalid);return;}
        CRuneEngine::instance().Refresh(this);              // live xp into the item first
        const uint32_t xp=uint32_t(std::clamp<long>(equipped->GetSocket(0),0,long(MaxXp)));
        if(xp>=MaxXp){send(Awakened);return;}
        const uint32_t spend=FeedDust(xp,std::min<uint32_t>(request.cell,CountDust(this)));
        if(!spend || !SpendDust(this,spend)){send(NoDust);return;}
        equipped->SetSocket(0,long(FedXp(xp,spend)));
        equipped->SetSocket(1,1);                           // K21: labour binds
        LogManager::instance().ItemLog(this,equipped,"RUNE_FEED",std::to_string(spend).c_str());
        CRuneEngine::instance().Refresh(this);
        send(Ok);return;
    }
    if(request.action==RemoveRune){
        if(!equipped){send(Invalid);return;}
        int cell=request.cell<DRAGON_SOUL_INVENTORY_MAX_NUM && IsEmptyItemGrid(TItemPos(DRAGON_SOUL_INVENTORY,request.cell),1)?request.cell:GetEmptySealVaultCell();
        if(cell<0){send(Full);return;}
        CRuneEngine::instance().Refresh(this);              // flush xp into the item before it leaves
        equipped->RemoveFromCharacter();
        equipped->AddToCharacter(this,TItemPos(DRAGON_SOUL_INVENTORY,cell));
        CRuneEngine::instance().Refresh(this);
        send(Ok);return;
    }
    if(request.cell>=DRAGON_SOUL_INVENTORY_MAX_NUM){send(Invalid);return;}
    LPITEM item=GetItem(TItemPos(DRAGON_SOUL_INVENTORY,request.cell));
    if(!item || item->IsExchanging() || item->isLocked()){send(Invalid);return;}
    const Def* def=item->IsSeal()?FromVnum(item->GetVnum()):nullptr;
    if(!def || (item->GetSubType()!=SEAL_RUNE && item->GetSubType()!=SEAL_SKILL_RUNE) ||
       def->skillRune!=(item->GetSubType()==SEAL_SKILL_RUNE)){send(NotRune);return;}
    if(def->skillRune==circle){send(WrongKind);return;}
    if(circle){
        Circle current;
        for(uint8_t i=0;i<SlotCount;++i){
            LPITEM worn=GetWear(WEAR_MAX_NUM+CircleWearOffset+i);
            const Def* d=worn?FromVnum(worn->GetVnum()):nullptr;
            current.slot[i].rune=d && !d->skillRune?d->id:0;
        }
        const Place place=CanPlace(current,index,def->id);
        if(place==Place::Duplicate){send(Duplicate);return;}
        if(place!=Place::Ok){send(Invalid);return;}
    }else{
        // A skill rune needs a skill in that slot of the character's subclass, and a rune once per character.
        const int job=GetJob(),group=GetSkillGroup();
        if(job<0 || job>3 || group<1 || group>2 || !Emblem::Skills[job][group-1].skills[index]){send(Invalid);return;}
        for(uint8_t i=0;i<SlotCount;++i){
            LPITEM worn=GetWear(WEAR_MAX_NUM+SkillWearOffset+i);
            if(i!=index && worn && worn->GetVnum()==item->GetVnum()){send(Duplicate);return;}
        }
    }
    CRuneEngine::instance().Refresh(this);
    // Swap: the previous rune takes the vault cell the new one leaves; nothing is ever dropped.
    item->RemoveFromCharacter();
    if(equipped){
        equipped->RemoveFromCharacter();
        equipped->AddToCharacter(this,TItemPos(DRAGON_SOUL_INVENTORY,request.cell));
    }
    if(!item->EquipTo(this,wear)){
        sys_err("RUNE %s could not equip %u into slot %u; returning it",GetName(),item->GetID(),request.slot);
        AutoGiveItem(item,true);
        send(Invalid);return;
    }
    LogManager::instance().ItemLog(this,item,"RUNE_EQUIP",item->GetName());
    CRuneEngine::instance().Refresh(this);
    send(Ok);
}
#endif
