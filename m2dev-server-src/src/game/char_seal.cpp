#include "stdafx.h"
#ifdef ENABLE_SEAL_VAULT
#include "char.h"
#include "desc.h"
#include "item.h"
#include "item_manager.h"
#include "log.h"
#include "questmanager.h"
#include "common/seal_vault.h"
#include "common/starter_rewards.h"
#ifdef ENABLE_EMBLEM_V2
#include "emblem_engine.h"
#endif
#include <algorithm>
#include <string>
#include <vector>
namespace {
void RefreshEmblems(LPCHARACTER ch){
#ifdef ENABLE_EMBLEM_V2
    CEmblemEngine::instance().Refresh(ch);
#else
    (void)ch;
#endif
}
SealVault::Seal Describe(LPITEM item){
    SealVault::Seal s;
    if(!item || !item->IsSeal())return s;
    s.vnum=item->GetVnum();s.category=item->GetSubType();
    s.v0=item->GetValue(0);s.v1=item->GetValue(1);s.v2=item->GetValue(2);s.v3=item->GetValue(3);
    return s;
}
}
int CHARACTER::GetEmptySealVaultCell() const{
    for(int cell=0;cell<DRAGON_SOUL_INVENTORY_MAX_NUM;++cell)
        if(IsEmptyItemGrid(TItemPos(DRAGON_SOUL_INVENTORY,cell),1))return cell;
    return -1;
}
void CHARACTER::SealVaultRequest(const SealVault::Request& request){
    using namespace SealVault;
    if(!IsPC() || !GetDesc() || !Valid(request))return;
    if(request.sequence<=m_sealSequence)return;
    m_sealSequence=request.sequence;
    Result reply{};reply.sequence=request.sequence;reply.action=request.action;reply.slot=request.slot;
    auto send=[&](uint8_t status){reply.status=status;GetDesc()->Packet(&reply,sizeof(reply));};
    // Seals change out of combat only and never during a trade, shop, storage or pending transfer.
    if(IsDead() || IsStun() || !CanHandleItem() || GetExchange() || IsOpenSafebox() || GetMyShop() || GetShopOwner() ||
       quest::CQuestManager::instance().GetPCForce(GetPlayerID())->IsRunning() ||
       (GetLastAttackTime() && uint32_t(get_dword_time()-GetLastAttackTime())<5000)){send(Busy);return;}
    const BYTE wear=WEAR_MAX_NUM+request.slot;
    Slots slots;
    for(uint8_t i=0;i<SlotCount;++i)slots[i]=Describe(GetWear(WEAR_MAX_NUM+i));
    LPITEM equipped=GetWear(wear);
    if(request.action==Unequip){
        if(!equipped){send(Invalid);return;}
        int cell=request.cell<DRAGON_SOUL_INVENTORY_MAX_NUM && IsEmptyItemGrid(TItemPos(DRAGON_SOUL_INVENTORY,request.cell),1)?request.cell:GetEmptySealVaultCell();
        if(cell<0){send(Full);return;}
        equipped->RemoveFromCharacter();
        equipped->AddToCharacter(this,TItemPos(DRAGON_SOUL_INVENTORY,cell));
        {RefreshEmblems(this);send(Ok);}return;
    }
    if(request.cell>=DRAGON_SOUL_INVENTORY_MAX_NUM){send(Invalid);return;}
    LPITEM item=GetItem(TItemPos(DRAGON_SOUL_INVENTORY,request.cell));
    if(!item || !item->IsSeal() || item->IsExchanging() || item->isLocked()){send(Invalid);return;}
    Slots candidate=slots;candidate[request.slot]=Describe(item);
    const Status status=Check(candidate,GetJob(),GetSkillGroup());
    if(status!=Ok){send(status);return;}
    // Swap: the previous seal takes the vault cell the new one leaves; nothing is ever dropped.
    item->RemoveFromCharacter();
    if(equipped){
        equipped->RemoveFromCharacter();
        equipped->AddToCharacter(this,TItemPos(DRAGON_SOUL_INVENTORY,request.cell));
    }
    // K21: oaths and companion roles bind to the character on first equip.
    if((item->GetSubType()==SEAL_OATH || item->GetSubType()==SEAL_COMPANION) && !item->GetSocket(1))item->SetSocket(1,1);
    if(!item->EquipTo(this,wear)){
        sys_err("SEAL_VAULT %s could not equip %u into slot %u; returning it",GetName(),item->GetID(),request.slot);
        AutoGiveItem(item,true);
        send(Invalid);return;
    }
    LogManager::instance().ItemLog(this,item,"SEAL_EQUIP",item->GetName());
    {RefreshEmblems(this);send(Ok);}
}
void CHARACTER::SealCraftRequest(const SealVault::CraftRequest& request){
    using namespace SealVault;
    if(!IsPC() || !GetDesc() || !Valid(request))return;
    if(request.sequence<=m_sealSequence)return;
    m_sealSequence=request.sequence;
    // Craft replies use action 10+CraftAction so the client never confuses them with equip/unequip.
    Result reply{};reply.sequence=request.sequence;reply.action=uint8_t(10+request.action);reply.slot=request.slot;
    auto send=[&](uint8_t status){reply.status=status;GetDesc()->Packet(&reply,sizeof(reply));};
    if(IsDead() || IsStun() || !CanHandleItem() || GetExchange() || IsOpenSafebox() || GetMyShop() || GetShopOwner() ||
       quest::CQuestManager::instance().GetPCForce(GetPlayerID())->IsRunning()){send(Busy);return;}
    LPITEM item=request.slot<SlotCount?GetWear(WEAR_MAX_NUM+request.slot):
        (request.cell<DRAGON_SOUL_INVENTORY_MAX_NUM?GetItem(TItemPos(DRAGON_SOUL_INVENTORY,request.cell)):nullptr);
    if(!item || !item->IsSeal() || item->IsExchanging() || item->isLocked()){send(Invalid);return;}
    const bool locked=item->GetSocket(2)!=0;
    switch(request.action){
        case Lock: case Unlock:
            item->SetSocket(2,request.action==Lock?1:0);
            {RefreshEmblems(this);send(Ok);}return;
        case Feed:{
            const int level=item->GetSocket(0);
            if(level<0 || level>=MaxFeed){send(MaxLevel);return;}
            const uint32_t dust=FeedDust[level];const uint32_t yang=FeedYang[level];
            if(CountSpecifyItem(DustVnum)<int(dust)){send(NoDust);return;}
            if(GetGold()<int64_t(yang)){send(NoYang);return;}
            // Deterministic upgrade: costs are checked first, then taken, then the level is written (K14).
            if(!RemoveSpecifyItem(DustVnum,dust)){send(NoDust);return;}
            PointChange(POINT_GOLD,-int(yang),true);
            item->SetSocket(0,level+1);
            if(item->GetSubType()==SEAL_SCHOOL && !item->GetSocket(1))item->SetSocket(1,1); // K21: fed school seals bind
#ifdef ENABLE_ACHIEVEMENTS
            AchievementNote(Achievement::SealFeeds,1);
#endif
#ifdef ENABLE_CONTRACTS
            ContractProgress(Contract::SealCraft,1);
#endif
            LogManager::instance().ItemLog(this,item,"SEAL_FEED",item->GetName());
            {RefreshEmblems(this);send(Ok);}return;
        }
        case Salvage:{
            // A free bound starter seal must never turn into transferable crafting dust.
            if(StarterRewards::IsBound(item->GetVnum())){send(Locked);return;}
            if(locked){send(Locked);return;}
            if(request.slot<SlotCount){send(Invalid);return;} // unequip first; equipped seals are never destroyed
            const uint32_t dust=SalvageDust(item->GetSubType(),item->GetValue(1),uint8_t(MINMAX(0,int(item->GetSocket(0)),int(MaxFeed))),item->GetSocket(1)!=0);
#ifdef ENABLE_CONTRACTS
            ContractProgress(Contract::SealCraft,1);
#endif
            LogManager::instance().ItemLog(this,item,"SEAL_SALVAGE",item->GetName());
            ITEM_MANAGER::instance().RemoveItem(item,"SEAL_SALVAGE");
            for(uint32_t left=dust;left;){
                const BYTE chunk=BYTE(MIN(left,uint32_t(ITEM_MAX_COUNT)));
#ifdef ENABLE_MAILBOX
                GiveItemOrMail(DustVnum,chunk,Mailbox::System);
#else
                AutoGiveItem(DustVnum,chunk);
#endif
                left-=chunk;
            }
            {RefreshEmblems(this);send(Ok);}return;
        }
    }
    send(Invalid);
}
// Dizilimler (K20 slice 4): 3 server-side loadouts of item IDs, persisted as quest flags
// "seal_loadout.<n>_<slot>" (int32 bit-cast of the uint32 item ID; 0 = empty slot).
void CHARACTER::SealLoadoutRequest(const SealVault::LoadoutRequest& request){
    using namespace SealVault;
    if(!IsPC() || !GetDesc() || !Valid(request))return;
    if(request.sequence<=m_sealSequence)return;
    m_sealSequence=request.sequence;
    Result reply{};reply.sequence=request.sequence;reply.action=uint8_t(20+request.action);reply.slot=request.index;
    auto send=[&](uint8_t status){reply.status=status;GetDesc()->Packet(&reply,sizeof(reply));};
    quest::PC* pc=quest::CQuestManager::instance().GetPCForce(GetPlayerID());
    if(!pc || IsDead() || IsStun() || !CanHandleItem() || GetExchange() || IsOpenSafebox() || GetMyShop() || GetShopOwner() || pc->IsRunning() ||
       (request.action==LoadoutApply && GetLastAttackTime() && uint32_t(get_dword_time()-GetLastAttackTime())<5000)){send(Busy);return;}
    auto flag=[&](uint8_t slot){return std::string("seal_loadout.")+char('0'+request.index)+"_"+std::to_string(slot);};
    if(request.action==LoadoutSave){
        for(uint8_t i=0;i<SlotCount;++i){
            LPITEM item=GetWear(WEAR_MAX_NUM+i);
            pc->SetFlag(flag(i),item?int32_t(item->GetID()):0);
        }
        {RefreshEmblems(this);send(Ok);}return;
    }
    // Apply: resolve every saved ID to a seal this character holds (equipped or in the vault).
    std::array<LPITEM,SlotCount> target{};Slots set;uint8_t missing=0;
    for(uint8_t i=0;i<SlotCount;++i){
        const uint32_t id=uint32_t(pc->GetFlag(flag(i)));
        if(!id)continue;
        LPITEM item=ITEM_MANAGER::instance().Find(id);
        bool equipped=false;
        for(uint8_t w=0;w<SlotCount && item;++w)equipped|=GetWear(WEAR_MAX_NUM+w)==item;
        const bool held=item && item->GetOwner()==this && item->IsSeal() && !item->IsExchanging() && !item->isLocked() &&
            (item->GetWindow()==DRAGON_SOUL_INVENTORY || equipped);
        // The same ID twice (edited flags) is treated as missing, never as two seals.
        if(!held || std::find(target.begin(),target.end(),item)!=target.end()){++missing;continue;}
        target[i]=item;set[i]=Describe(item);
    }
    const Status status=Check(set,GetJob(),GetSkillGroup());
    if(status!=Ok){send(status);return;}
    // Capacity: every equipped seal that is not part of the loadout goes back to the vault.
    std::vector<LPITEM> leaving;uint8_t entering=0;
    for(uint8_t i=0;i<SlotCount;++i){
        LPITEM now=GetWear(WEAR_MAX_NUM+i);
        if(now && std::find(target.begin(),target.end(),now)==target.end())leaving.push_back(now);
        if(target[i] && target[i]->GetWindow()==DRAGON_SOUL_INVENTORY)++entering;
    }
    unsigned empty=0;
    for(int cell=0;cell<DRAGON_SOUL_INVENTORY_MAX_NUM && empty<leaving.size();++cell)
        if(IsEmptyItemGrid(TItemPos(DRAGON_SOUL_INVENTORY,cell),1))++empty;
    if(empty+entering<leaving.size()){send(Full);return;}
    // Everything validated; the moves below run in one call with no packet in between.
    for(LPITEM item:target)if(item)item->RemoveFromCharacter();
    for(LPITEM item:leaving)item->RemoveFromCharacter();
    for(LPITEM item:leaving){
        const int cell=GetEmptySealVaultCell();
        if(cell<0 || !item->AddToCharacter(this,TItemPos(DRAGON_SOUL_INVENTORY,cell)))AutoGiveItem(item,true);
    }
    for(uint8_t i=0;i<SlotCount;++i){
        LPITEM item=target[i];
        if(!item)continue;
        if((item->GetSubType()==SEAL_OATH || item->GetSubType()==SEAL_COMPANION) && !item->GetSocket(1))item->SetSocket(1,1);
        if(!item->EquipTo(this,WEAR_MAX_NUM+i)){
            sys_err("SEAL_LOADOUT %s could not equip %u into slot %u; returning it",GetName(),item->GetID(),i);
            AutoGiveItem(item,true);
        }
    }
    LogManager::instance().CharLog(this,request.index,"SEAL_LOADOUT","apply");
    reply.slot=LoadoutReplySlot(request.index,missing);
    {RefreshEmblems(this);send(Ok);}
}
#endif
