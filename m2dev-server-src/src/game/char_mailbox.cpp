#include "stdafx.h"
#ifdef ENABLE_MAILBOX
#include "char.h"
#include "desc.h"
#include "desc_client.h"
#include "item.h"
#include "item_manager.h"
#include "log.h"
#include "questmanager.h"
#include "utils.h"
#include "common/mailbox_rules.h"
#include <sodium.h>
namespace {
void SendMail(LPDESC desc,const Mailbox::Data& data){if(desc){Mailbox::Result result{};result.data=data;desc->Packet(&result,sizeof(result));}}
constexpr size_t MaxCachedRows=5000;
}
bool CHARACTER::MailItem(LPITEM item,uint8_t kind){
    using namespace Mailbox;
    if(!item || item->GetOwner() || item->IsDragonSoul() || !item->GetID() || !ValidKind(kind) || !IsPC() ||
       !item->GetProto() || !Mailable(*item->GetProto()))return false;
    if(!db_clientdesc || db_clientdesc->GetPhase()!=PHASE_DBCLIENT)return false;
    Send mail{};mail.player=GetPlayerID();mail.kind=kind;
    auto& row=mail.item;
    row.id=item->GetID();row.vnum=item->GetOriginalVnum();row.amount=item->GetCount();row.size=item->GetSize();row.kind=kind;
    for(unsigned i=0;i<3;++i)row.sockets[i]=item->GetSocket(i);
    for(unsigned i=0;i<7;++i){row.attrs[i].type=item->GetAttributeType(i);row.attrs[i].value=item->GetAttributeValue(i);}
    if(!Valid(mail))return false;
    db_clientdesc->DBPacket(GDSendHeader,0,&mail,sizeof(mail));
    LogManager::instance().ItemLog(this,item,"MAILBOX",item->GetName());
    // The db core owns the snapshot now; the in-memory copy must never save, destroy or drop.
    item->SetSkipSave(true);
    M2_DESTROY_ITEM(item);
    ChatPacket(CHAT_TYPE_INFO,"Cantan dolu oldugu icin esya Posta Kutuna gonderildi.");
    return true;
}
void CHARACTER::GiveItemOrMail(DWORD vnum,BYTE count,uint8_t kind){
    const auto* proto=ITEM_MANAGER::instance().GetTable(vnum);
    // No free cell: a stack merge could still leave a remainder for the ground, so mail the whole reward.
    if(proto && GetEmptyInventory(proto->bSize)==-1) {
        if(LPITEM item=ITEM_MANAGER::instance().CreateItem(vnum,count,0,true)) {
            if(!MailItem(item,kind))AutoGiveItem(item,true);
            return;
        }
    }
    AutoGiveItem(vnum,count);
}
void CHARACTER::MailboxRequest(const Mailbox::Request& request){
    using namespace Mailbox;
    Data reply{};reply.sequence=request.sequence;reply.action=request.action;
    auto reject=[&](uint8_t status){reply.status=status;SendMail(GetDesc(),reply);};
    if(!GetDesc() || !IsPC() || !IsItemLoaded() || !Valid(request)){reject(Denied);return;}
    if(uint32_t(get_dword_time()-m_mailBurstStarted)>=2000){m_mailBurstStarted=get_dword_time();m_mailBurst=0;}
    if(m_mailBurst>=64)return;
    ++m_mailBurst;
    if(!db_clientdesc || db_clientdesc->GetPhase()!=PHASE_DBCLIENT){reject(DatabaseError);return;}
    if(request.sequence<=m_mailSequence){reject(Invalid);return;}
    m_mailSequence=request.sequence;
    if(IsStoragePending() || m_mailListSequence){reject(Busy);return;}
    DBRequest transfer{};transfer.player=GetPlayerID();transfer.account=GetDesc()->GetAccountTable().id;
    transfer.sequence=request.sequence;transfer.action=request.action;transfer.cursor=request.cursor;
    if(request.action==Claim){
        if(IsDead() || IsStun() || !CanHandleItem() || !CanWarp() || GetExchange() || IsOpenSafebox() || GetMyShop() || GetShopOwner() ||
           quest::CQuestManager::instance().GetPCForce(GetPlayerID())->IsRunning() ||
           (GetLastAttackTime() && uint32_t(get_dword_time()-GetLastAttackTime())<10000)){reject(Busy);return;}
        const auto found=m_mailRows.find(request.mail);
        if(found==m_mailRows.end()){reject(Invalid);return;}
        const auto& row=found->second;
        const auto* proto=ITEM_MANAGER::instance().GetTable(row.vnum);
        if(!proto || proto->bSize!=row.size){reject(Denied);return;}
        const int cell=GetEmptyInventory(row.size);
        if(cell<0){reject(Full);return;}
        transfer.cell=uint16_t(cell);transfer.mail=row.id;transfer.vnum=row.vnum;transfer.amount=row.amount;transfer.size=row.size;
        randombytes_buf(transfer.nonce,sizeof(transfer.nonce));
        // From here until the DB receipt every client packet is frozen and the target cells are reserved.
        m_mailRequest=transfer;m_mailStarted=get_dword_time();
    }else{
        if(!request.cursor)m_mailRows.clear();
        m_mailListSequence=request.sequence;m_mailListStarted=get_dword_time();
    }
    db_clientdesc->DBPacket(GDHeader,GetDesc()->GetHandle(),&transfer,sizeof(transfer));
}
void CHARACTER::MailboxResult(const Mailbox::DBResult& result){
    using namespace Mailbox;
    if(result.player!=GetPlayerID() || !Valid(result.data) || !GetDesc())return;
    const auto& data=result.data;
    if(data.action==List){
        if(m_mailListSequence!=data.sequence)return;
        m_mailListSequence=0;
        if(data.status==Ok)for(unsigned i=0;i<data.count;++i)m_mailRows[data.rows[i].id]=data.rows[i];
        if(m_mailRows.size()>MaxCachedRows){GetDesc()->SetPhase(PHASE_CLOSE);return;}
        SendMail(GetDesc(),data);return;
    }
    const auto pending=m_mailRequest;
    if(!IsMailPending() || data.sequence!=pending.sequence || data.action!=pending.action || data.cell!=pending.cell ||
       data.item.id!=pending.mail || data.item.vnum!=pending.vnum || data.item.amount!=pending.amount || data.item.size!=pending.size)return;
    m_mailRequest={};
    // Unknown outcome: the durable SQL receipt decides on relog; never guess a delivery here.
    if(data.status==Unknown){SendMail(GetDesc(),data);GetDesc()->SetPhase(PHASE_CLOSE);return;}
    if(data.status==Ok){
        auto* item=ITEM_MANAGER::instance().CreateItem(pending.vnum,pending.amount,pending.mail,false);
        if(!item){GetDesc()->SetPhase(PHASE_CLOSE);return;}
        item->SetSkipSave(true);
        int32_t sockets[3];for(unsigned i=0;i<3;++i)sockets[i]=data.item.sockets[i];item->SetSockets(sockets);
        for(unsigned i=0;i<7;++i)item->SetForceAttribute(i,data.item.attrs[i].type,data.item.attrs[i].value);
        if(!IsEmptyItemGrid(TItemPos(INVENTORY,pending.cell),pending.size) || !item->AddToCharacter(this,TItemPos(INVENTORY,pending.cell))){
            M2_DESTROY_ITEM(item);GetDesc()->SetPhase(PHASE_CLOSE);return;
        }
        item->SetSkipSave(false);
        m_mailRows.erase(pending.mail);
        LogManager::instance().ItemLog(this,item,"MAILBOX_CLAIM",item->GetName());
    }else if(data.status==Missing)m_mailRows.erase(pending.mail);
    SendMail(GetDesc(),data);
}
#endif
