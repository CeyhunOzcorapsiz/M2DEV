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
#endif
