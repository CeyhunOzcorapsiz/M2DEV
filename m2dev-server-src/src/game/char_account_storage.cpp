#include "stdafx.h"
#ifdef ENABLE_ACCOUNT_STORAGE
#include "char.h"
#include "desc.h"
#include "desc_client.h"
#include "item.h"
#include "item_manager.h"
#include "questmanager.h"
#include "utils.h"
#include "common/account_storage_rules.h"
#include <sodium.h>
namespace {
void SendAccount(LPDESC desc,const AccountStorage::Data& data){if(desc){AccountStorage::Result result{};result.data=data;desc->Packet(&result,sizeof(result));}}
}
void CHARACTER::AccountRequest(const AccountStorage::Request& request){
    using namespace AccountStorage;
    Data reply{};reply.sequence=request.sequence;reply.action=request.action;
    auto reject=[&](uint8_t status){reply.status=status;SendAccount(GetDesc(),reply);};
    if(!GetDesc() || !IsPC() || !IsItemLoaded() || !Valid(request)){reject(Denied);return;}
    if(uint32_t(get_dword_time()-m_accountBurstStarted)>=2000){m_accountBurstStarted=get_dword_time();m_accountBurst=0;}
    if(m_accountBurst>=64)return;++m_accountBurst;
    if(!db_clientdesc || db_clientdesc->GetPhase()!=PHASE_DBCLIENT){reject(DatabaseError);return;}
    if(request.sequence<=m_accountSequence){reject(Invalid);return;}m_accountSequence=request.sequence;
    if(IsStoragePending() || m_accountListSequence || m_materialListSequence){reject(Busy);return;}
    DBRequest transfer{};transfer.player=GetPlayerID();transfer.account=GetDesc()->GetAccountTable().id;transfer.sequence=request.sequence;transfer.action=request.action;transfer.cursor=request.cursor;
    if(request.action!=List){
        if(IsDead() || IsStun() || !CanHandleItem() || !CanWarp() || GetExchange() || IsOpenSafebox() || GetMyShop() || GetShopOwner() || quest::CQuestManager::instance().GetPCForce(GetPlayerID())->IsRunning() || (GetLastAttackTime() && uint32_t(get_dword_time()-GetLastAttackTime())<10000)){reject(Busy);return;}
        if(request.action==Deposit){
            auto* item=GetInventoryItem(request.cell);
            if(!item || item->GetOwner()!=this || item->GetWindow()!=INVENTORY || item->GetCell()!=request.cell || item->IsExchanging() || !Eligible(*item->GetProto()) || IS_SET(item->GetAntiFlag(),ITEM_ANTIFLAG_GIVE|ITEM_ANTIFLAG_SAFEBOX) || !item->GetCount() || item->GetCount()>200){reject(Denied);return;}
            transfer.cell=request.cell;transfer.item=item->GetID();transfer.vnum=item->GetOriginalVnum();transfer.amount=item->GetCount();transfer.size=item->GetSize();
            ITEM_MANAGER::instance().SaveSingleItem(item);item->SetSkipSave(true);item->SetExchanging(true);
            m_accountRequest=transfer;m_accountStarted=get_dword_time();item->RemoveFromCharacter();
        }else{
            auto found=m_accountRows.find(request.item);if(found==m_accountRows.end()){reject(Invalid);return;}
            const auto& row=found->second;const auto* proto=ITEM_MANAGER::instance().GetTable(row.vnum);
            if(!proto || !Eligible(*proto) || proto->bSize!=row.size){reject(Denied);return;}
            const int cell=GetEmptyInventory(row.size);if(cell<0){reject(Full);return;}
            transfer.cell=cell;transfer.item=row.id;transfer.vnum=row.vnum;transfer.amount=row.amount;transfer.size=row.size;
            m_accountRequest=transfer;m_accountStarted=get_dword_time();
        }
        randombytes_buf(transfer.nonce,sizeof(transfer.nonce));m_accountRequest=transfer;
    }else{
        if(!request.cursor)m_accountRows.clear();m_accountListSequence=request.sequence;m_accountListStarted=get_dword_time();
    }
    db_clientdesc->DBPacket(AccountStorage::GDHeader,GetDesc()->GetHandle(),&transfer,sizeof(transfer));
}
void CHARACTER::DestroyAccountEscrow(){
    if(IsAccountPending() && m_accountRequest.action==AccountStorage::Deposit)if(auto* item=ITEM_MANAGER::instance().Find(m_accountRequest.item))if(!item->GetOwner()){item->SetSkipSave(true);M2_DESTROY_ITEM(item);}
    m_accountRequest={};
}
void CHARACTER::AccountResult(const AccountStorage::DBResult& result){
    using namespace AccountStorage;
    if(result.player!=GetPlayerID() || !Valid(result.data) || !GetDesc())return;
    const auto& data=result.data;
    if(data.action==List){
        if(m_accountListSequence!=data.sequence)return;m_accountListSequence=0;
        if(data.status==Ok)for(unsigned i=0;i<data.count;++i)m_accountRows[data.rows[i].id]=data.rows[i];
        if(m_accountRows.size()>Capacity){GetDesc()->SetPhase(PHASE_CLOSE);return;}SendAccount(GetDesc(),data);return;
    }
    const auto pending=m_accountRequest;
    if(!IsAccountPending() || data.sequence!=pending.sequence || data.action!=pending.action || data.cell!=pending.cell || data.item.id!=pending.item || data.item.vnum!=pending.vnum || data.item.amount!=pending.amount || data.item.size!=pending.size)return;
    if(data.status==Unknown){DestroyAccountEscrow();SendAccount(GetDesc(),data);GetDesc()->SetPhase(PHASE_CLOSE);return;}
    m_accountRequest={};
    if(pending.action==Deposit){
        auto* item=ITEM_MANAGER::instance().Find(pending.item);
        if(!item || item->GetOwner() || item->GetCount()!=pending.amount || item->GetOriginalVnum()!=pending.vnum){GetDesc()->SetPhase(PHASE_CLOSE);return;}
        if(data.status==Ok){SyncQuickslot(QUICKSLOT_TYPE_ITEM,pending.cell,inventory_layout::QuickslotDelete);item->SetSkipSave(true);M2_DESTROY_ITEM(item);}
        else{
            item->SetExchanging(false);
            if(!IsEmptyItemGrid(TItemPos(INVENTORY,pending.cell),pending.size) || !item->AddToCharacter(this,TItemPos(INVENTORY,pending.cell))){item->SetSkipSave(true);M2_DESTROY_ITEM(item);GetDesc()->SetPhase(PHASE_CLOSE);return;}item->SetSkipSave(false);
        }
    }else if(data.status==Ok){
        auto* item=ITEM_MANAGER::instance().CreateItem(pending.vnum,pending.amount,pending.item,false);
        if(!item){GetDesc()->SetPhase(PHASE_CLOSE);return;}item->SetSkipSave(true);
        int32_t sockets[3];for(unsigned i=0;i<3;++i)sockets[i]=data.item.sockets[i];item->SetSockets(sockets);
        for(unsigned i=0;i<7;++i)item->SetForceAttribute(i,data.item.attrs[i].type,data.item.attrs[i].value);
        if(!IsEmptyItemGrid(TItemPos(INVENTORY,pending.cell),pending.size) || !item->AddToCharacter(this,TItemPos(INVENTORY,pending.cell))){M2_DESTROY_ITEM(item);GetDesc()->SetPhase(PHASE_CLOSE);return;}item->SetSkipSave(false);m_accountRows.erase(pending.item);
    }
    SendAccount(GetDesc(),data);
}
#endif
