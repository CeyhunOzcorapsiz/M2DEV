#include "stdafx.h"
#ifdef ENABLE_SEAL_VAULT
#include "char.h"
#include "desc.h"
#include "item.h"
#include "item_manager.h"
#include "log.h"
#include "questmanager.h"
#include "common/seal_vault.h"
namespace {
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
        send(Ok);return;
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
    send(Ok);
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
            send(Ok);return;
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
            LogManager::instance().ItemLog(this,item,"SEAL_FEED",item->GetName());
            send(Ok);return;
        }
        case Salvage:{
            if(locked){send(Locked);return;}
            if(request.slot<SlotCount){send(Invalid);return;} // unequip first; equipped seals are never destroyed
            const uint32_t dust=SalvageDust(item->GetSubType(),item->GetValue(1),uint8_t(MINMAX(0,int(item->GetSocket(0)),int(MaxFeed))),item->GetSocket(1)!=0);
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
            send(Ok);return;
        }
    }
    send(Invalid);
}
#endif
