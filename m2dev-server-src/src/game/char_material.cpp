#include "stdafx.h"
#ifdef ENABLE_MATERIAL_STORAGE
#include "char.h"
#include "desc.h"
#include "desc_client.h"
#include "item.h"
#include "item_manager.h"
#include "questmanager.h"
#include "utils.h"
#include "common/material_storage_rules.h"
#include <sodium.h>
namespace {
void SendMaterial(LPDESC desc,const MaterialStorage::Data& data) {
    if(desc){MaterialStorage::Result result{};result.data=data;desc->Packet(&result,sizeof(result));}
}
bool RawMaterial(LPITEM item) {
    if(!item || !MaterialStorage::Eligible(*item->GetProto()) || item->IsExchanging() ||
       !item->GetCount() || item->GetCount()>MaterialStorage::MaxStack)return false;
    for(unsigned i=0;i<ITEM_SOCKET_MAX_NUM;++i)if(item->GetSocket(i))return false;
    for(unsigned i=0;i<ITEM_ATTRIBUTE_MAX_NUM;++i)if(item->GetAttributeType(i) || item->GetAttributeValue(i))return false;
    return true;
}
}
void CHARACTER::MaterialRequest(const MaterialStorage::Request& request) {
    using namespace MaterialStorage;
    Data reply{};reply.sequence=request.sequence;reply.action=request.action;reply.status=Invalid;
    auto reject=[&](uint8_t status){reply.status=status;SendMaterial(GetDesc(),reply);};
    if(!GetDesc() || !IsPC() || !IsItemLoaded() || !Valid(request)){reject(Denied);return;}
    if(uint32_t(get_dword_time()-m_materialBurstStarted)>=2000){m_materialBurstStarted=get_dword_time();m_materialBurst=0;}
    if(m_materialBurst>=64)return;
    ++m_materialBurst;
    if(!db_clientdesc || db_clientdesc->GetPhase()!=PHASE_DBCLIENT){reject(DatabaseError);return;}
    if(request.sequence<=m_materialSequence){reject(Invalid);return;}
    m_materialSequence=request.sequence;
    if(IsStoragePending() || m_materialListSequence
#ifdef ENABLE_ACCOUNT_STORAGE
       || m_accountListSequence
#endif
    ){reject(Busy);return;}
    DBRequest transfer{};transfer.player=GetPlayerID();transfer.account=GetDesc()->GetAccountTable().id;
    transfer.sequence=request.sequence;transfer.action=request.action;transfer.cursor=request.cursor;
    if(request.action!=List) {
        if(IsDead() || IsStun() || !CanHandleItem() || !CanWarp() || GetExchange() || IsOpenSafebox() ||
           GetMyShop() || GetShopOwner() || quest::CQuestManager::instance().GetPCForce(GetPlayerID())->IsRunning()){reject(Busy);return;}
        if(GetLastAttackTime() && uint32_t(get_dword_time()-GetLastAttackTime())<10000){reject(Busy);return;}
        if(request.action==Deposit) {
            auto* item=GetInventoryItem(request.cell);
            if(!RawMaterial(item) || item->GetOwner()!=this || item->GetWindow()!=INVENTORY || item->GetCell()!=request.cell){reject(Denied);return;}
            transfer.cell=request.cell;transfer.item=item->GetID();transfer.vnum=item->GetOriginalVnum();transfer.amount=item->GetCount();
            // Persist the owned snapshot first, then hold a private escrow (never ground).
            ITEM_MANAGER::instance().SaveSingleItem(item);
            item->SetSkipSave(true);item->SetExchanging(true);
            m_materialRequest=transfer;m_materialStarted=get_dword_time();
            item->RemoveFromCharacter();
        } else {
            const auto* proto=ITEM_MANAGER::instance().GetTable(request.vnum);
            if(!proto || !Eligible(*proto)){reject(Denied);return;}
            const int cell=GetEmptyInventory(1);if(cell<0){reject(Full);return;}
            transfer.cell=cell;transfer.item=ITEM_MANAGER::instance().GetNewID();transfer.vnum=request.vnum;transfer.amount=request.amount;
            if(!transfer.item){reject(DatabaseError);return;}
            m_materialRequest=transfer;m_materialStarted=get_dword_time();
            // No item exists in memory until SQL confirms both debit and INSERT.
        }
        randombytes_buf(transfer.nonce,sizeof(transfer.nonce));m_materialRequest=transfer;
    }
    if(request.action==List){m_materialListSequence=request.sequence;m_materialListStarted=get_dword_time();}
    db_clientdesc->DBPacket(GD::MATERIAL_STORAGE,GetDesc()->GetHandle(),&transfer,sizeof(transfer));
}
void CHARACTER::DestroyMaterialEscrow() {
    if(IsMaterialPending() && m_materialRequest.action==MaterialStorage::Deposit) {
        if(auto* item=ITEM_MANAGER::instance().Find(m_materialRequest.item)) {
            if(!item->GetOwner()){item->SetSkipSave(true);M2_DESTROY_ITEM(item);}
        }
    }
    m_materialRequest={};
}
void CHARACTER::MaterialResult(const MaterialStorage::DBResult& result) {
    using namespace MaterialStorage;
    if(result.player!=GetPlayerID() || !Valid(result.data) || !GetDesc())return;
    const auto& data=result.data;
    if(data.action==List){if(m_materialListSequence==data.sequence)m_materialListSequence=0;SendMaterial(GetDesc(),data);return;}
    const auto pending=m_materialRequest;
    if(!IsMaterialPending() || data.sequence!=pending.sequence || data.action!=pending.action || data.cell!=pending.cell ||
       data.item!=pending.item || data.vnum!=pending.vnum || data.amount!=pending.amount)return;
    if(data.status==Unknown){DestroyMaterialEscrow();SendMaterial(GetDesc(),data);GetDesc()->SetPhase(PHASE_CLOSE);return;}
    // Receipt application is atomic on the game thread; reservation is now released.
    m_materialRequest={};
    if(pending.action==Deposit) {
        auto* item=ITEM_MANAGER::instance().Find(pending.item);
        if(!item || item->GetOwner() || item->GetCount()!=pending.amount || item->GetOriginalVnum()!=pending.vnum){GetDesc()->SetPhase(PHASE_CLOSE);return;}
        if(data.status==Ok) {
            SyncQuickslot(QUICKSLOT_TYPE_ITEM,pending.cell,inventory_layout::QuickslotDelete);
            item->SetSkipSave(true);M2_DESTROY_ITEM(item);
        } else {
            item->SetExchanging(false);
            if(!IsEmptyItemGrid(TItemPos(INVENTORY,pending.cell),1) || !item->AddToCharacter(this,TItemPos(INVENTORY,pending.cell))) {
                item->SetSkipSave(true);M2_DESTROY_ITEM(item);GetDesc()->SetPhase(PHASE_CLOSE);return;
            }
            item->SetSkipSave(false);
        }
    } else if(data.status==Ok) {
        auto* item=ITEM_MANAGER::instance().CreateItem(pending.vnum,pending.amount,pending.item,false);
        if(!item){GetDesc()->SetPhase(PHASE_CLOSE);return;}
        item->SetSkipSave(true);
        if(!IsEmptyItemGrid(TItemPos(INVENTORY,pending.cell),1) || !item->AddToCharacter(this,TItemPos(INVENTORY,pending.cell))) {
            M2_DESTROY_ITEM(item);GetDesc()->SetPhase(PHASE_CLOSE);return;
        }
        item->SetSkipSave(false);
    }
    SendMaterial(GetDesc(),data);
}
#endif
