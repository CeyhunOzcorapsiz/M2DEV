#include "stdafx.h"
#ifdef ENABLE_MAILBOX
#include "ClientManager.h"
#include "Cache.h"
#include "QID.h"
#include "common/mailbox_rules.h"
#include <memory>
#include <cerrno>
#include <cstdlib>
#include <ctime>
namespace {
// id,vnum,count,size,kind,created_at,socket0..2,(attrtype,attrvalue)x7
constexpr unsigned RowColumns=23;
bool Unsigned(const char* s,uint64_t max,uint64_t& out){if(!s||!*s||*s=='-')return false;char* end=nullptr;errno=0;out=strtoull(s,&end,10);return !errno && !*end && out<=max;}
bool Parse(MYSQL_ROW values,Mailbox::Row& out){
    uint64_t v[9]{};
    const uint64_t limits[9]={UINT32_MAX,UINT32_MAX,UINT8_MAX,UINT8_MAX,UINT8_MAX,UINT32_MAX,UINT32_MAX,UINT32_MAX,UINT32_MAX};
    for(unsigned i=0;i<9;++i)if(!Unsigned(values[i],limits[i],v[i]))return false;
    out.id=uint32_t(v[0]);out.vnum=uint32_t(v[1]);out.amount=uint32_t(v[2]);out.size=uint8_t(v[3]);out.kind=uint8_t(v[4]);out.created=uint32_t(v[5]);
    for(unsigned i=0;i<3;++i)out.sockets[i]=static_cast<int32_t>(static_cast<uint32_t>(v[6+i]));
    for(unsigned i=0;i<7;++i){
        const char* type=values[9+i*2];const char* value=values[10+i*2];
        if(!type||!*type||!value||!*value)return false;
        char* end=nullptr;errno=0;const long long t=strtoll(type,&end,10);if(errno||*end||t<0||t>UINT8_MAX)return false;
        end=nullptr;errno=0;const long long n=strtoll(value,&end,10);if(errno||*end||n<INT16_MIN||n>INT16_MAX)return false;
        out.attrs[i].type=uint8_t(t);out.attrs[i].value=int16_t(n);
    }
    return true;
}
Mailbox::DBResult Reply(const Mailbox::DBRequest& r,uint8_t status){
    Mailbox::DBResult out{};out.player=r.player;out.data.sequence=r.sequence;out.data.action=r.action;out.data.status=status;out.data.cell=r.cell;
    out.data.item.id=r.mail;out.data.item.vnum=r.vnum;out.data.item.amount=r.amount;out.data.item.size=r.size;return out;
}
void SendResult(CPeer* peer,uint32_t handle,const Mailbox::DBResult& r){if(peer){peer->EncodeHeader(Mailbox::DGHeader,handle,sizeof(r));peer->Encode(&r,sizeof(r));}}
std::string Snapshot(const Mailbox::Row& r){
    std::string text="id="+std::to_string(r.id)+" vnum="+std::to_string(r.vnum)+" count="+std::to_string(r.amount);
    for(unsigned i=0;i<3;++i)text+=" s"+std::to_string(i)+"="+std::to_string(r.sockets[i]);
    for(unsigned i=0;i<7;++i)text+=" a"+std::to_string(i)+"="+std::to_string(r.attrs[i].type)+":"+std::to_string(r.attrs[i].value);
    return text;
}
}
void CClientManager::SendMailbox(CPeer*,const Mailbox::Send& mail){
    if(!Mailbox::Valid(mail)){sys_err("MAILBOX_SEND rejected invalid packet");return;}
    const auto proto=m_map_itemTableByVnum.find(mail.item.vnum);
    if(proto==m_map_itemTableByVnum.end() || proto->second->bSize!=mail.item.size || !Mailbox::Mailable(*proto->second)){
        sys_err("MAILBOX_SEND unknown vnum/size; item NOT delivered: %s",Snapshot(mail.item).c_str());return;
    }
    const auto& r=mail.item;
    std::string values=std::to_string(r.id)+",p.id,'INVENTORY',0,"+std::to_string(r.amount)+","+std::to_string(r.vnum);
    for(unsigned i=0;i<3;++i)values+=","+std::to_string(static_cast<uint32_t>(r.sockets[i]));
    for(unsigned i=0;i<7;++i)values+=","+std::to_string(r.attrs[i].type)+","+std::to_string(r.attrs[i].value);
    values+=","+std::to_string(mail.kind)+","+std::to_string(static_cast<uint32_t>(time(nullptr)));
    std::string recipient;
    if(mail.player)recipient="p.id="+std::to_string(mail.player);
    else{
        char escaped[Mailbox::NameBytes*2+1]{};
        CDBManager::instance().EscapeString(escaped,mail.name,strnlen(mail.name,sizeof(mail.name)));
        recipient="p.name='"+std::string(escaped)+"'";
    }
    // Recipient must exist; the item ID must not be live or already mailed (triggers + PK enforce it too).
    const std::string query="INSERT INTO mailbox_message(id,owner_id,`window`,pos,`count`,vnum,socket0,socket1,socket2,"
        "attrtype0,attrvalue0,attrtype1,attrvalue1,attrtype2,attrvalue2,attrtype3,attrvalue3,attrtype4,attrvalue4,attrtype5,attrvalue5,attrtype6,attrvalue6,kind,created_at) "
        "SELECT "+values+" FROM player p WHERE "+recipient+" AND NOT EXISTS(SELECT 1 FROM item WHERE id="+std::to_string(r.id)+") LIMIT 1";
    auto context=std::make_unique<MailboxSendContext>();context->mail=mail;
    CDBManager::instance().ReturnQuery(query.c_str(),QID_MAILBOX_SEND,0,context.release());
}
void CClientManager::ResultMailboxSend(SQLMsg* message){
    auto* info=static_cast<CQueryInfo*>(message->pvUserData);
    std::unique_ptr<MailboxSendContext> context(static_cast<MailboxSendContext*>(info->pvData));
    const auto& mail=context->mail;
    if(message->uiSQLErrno || !message->Get() || message->Get()->uiAffectedRows!=1)
        sys_err("MAILBOX_SEND FAILED (errno %u) recipient pid=%u name=%s kind=%u; restore manually: %s",message->uiSQLErrno,mail.player,mail.name,mail.kind,Snapshot(mail.item).c_str());
    else sys_log(0,"MAILBOX_SEND pid=%u name=%s kind=%u %s",mail.player,mail.name,mail.kind,Snapshot(mail.item).c_str());
}
void CClientManager::QueryMailbox(CPeer* peer,uint32_t handle,const Mailbox::DBRequest& r){
    using namespace Mailbox;auto reject=[&](uint8_t status){SendResult(peer,handle,Reply(r,status));};
    auto* login=GetLoginDataByAID(r.account);
    if(!r.player || !r.account || !r.sequence || r.action>Claim || !login || !login->IsPlay() || login->GetLastPlayerID()!=r.player ||
       login->GetConnectedPeerHandle()!=peer->GetHandle() || !m_playerSaveSessions.Bound(r.player,peer->GetHandle(),handle)){reject(Denied);return;}
    if(MaterialAccountBusy(r.account) || MaterialSaveBusy(r.player) || m_materialAccounts.size()>=256){reject(Busy);return;}
    auto context=std::make_unique<MailboxQueryContext>();context->handle=handle;context->request=r;std::string query;
    if(r.action==List){
        if(r.mail||r.vnum||r.amount||r.size||r.cell){reject(Invalid);return;}
        if(m_mailboxReaders.count(r.player)||m_mailboxReaders.size()>=256){reject(Busy);return;}
        m_mailboxReaders.insert(r.player);
        query="SELECT m.id,m.vnum,m.`count`,p.size,m.kind,m.created_at,m.socket0,m.socket1,m.socket2,"
              "m.attrtype0,m.attrvalue0,m.attrtype1,m.attrvalue1,m.attrtype2,m.attrvalue2,m.attrtype3,m.attrvalue3,"
              "m.attrtype4,m.attrvalue4,m.attrtype5,m.attrvalue5,m.attrtype6,m.attrvalue6 "
              "FROM mailbox_message m JOIN item_proto p ON p.vnum=m.vnum AND p.size BETWEEN 1 AND 3 WHERE m.owner_id="+std::to_string(r.player)+
              " AND m.id>"+std::to_string(r.cursor)+" ORDER BY m.id LIMIT "+std::to_string(MaxRows+1);
    }else{
        auto proto=m_map_itemTableByVnum.find(r.vnum);uint8_t zero[16]{};
        if(!r.mail||!r.vnum||!r.amount||r.amount>200||!r.size||r.size>3||r.cursor||r.cell>=inventory_layout::Capacity||
           r.cell/inventory_layout::PageSize!=(r.cell+(r.size-1)*inventory_layout::Columns)/inventory_layout::PageSize||
           !memcmp(r.nonce,zero,16)||proto==m_map_itemTableByVnum.end()||proto->second->bSize!=r.size){reject(Denied);return;}
        // Same SQL_PLAYER FIFO as the CALL: the free-cell check sees every earlier inventory change.
        if(auto* set=GetItemCacheSet(r.player))for(auto* item:*set)item->Flush();
        m_materialAccounts.insert(r.account);m_materialItems.insert(r.mail);
        query="CALL m2dev_mail_claim("+std::to_string(r.account)+","+std::to_string(r.player)+",X'"+MaterialStorage::Hex(r.nonce,16)+"',"+
              std::to_string(r.mail)+","+std::to_string(r.size)+","+std::to_string(r.cell)+")";
    }
    CDBManager::instance().ReturnQuery(query.c_str(),QID_MAILBOX,peer->GetHandle(),context.release());
}
void CClientManager::ResultMailbox(CPeer* peer,SQLMsg* message){
    using namespace Mailbox;auto* info=static_cast<CQueryInfo*>(message->pvUserData);
    std::unique_ptr<MailboxQueryContext> context(static_cast<MailboxQueryContext*>(info->pvData));const auto& r=context->request;
    auto result=Reply(r,Unknown);auto* sql=message->Get();bool valid=!message->uiSQLErrno&&sql&&sql->pSQLResult;
    if(valid&&r.action==List){
        valid=mysql_num_fields(sql->pSQLResult)==RowColumns;result.data.status=Ok;MYSQL_ROW row;
        while(valid&&(row=mysql_fetch_row(sql->pSQLResult))){
            Row parsed{};
            if(!Parse(row,parsed)||parsed.id<=r.cursor||(result.data.count&&parsed.id<=result.data.rows[result.data.count-1].id)){valid=false;break;}
            if(!ValidRow(parsed)){valid=false;break;}
            if(result.data.count==MaxRows){result.data.more=1;break;}
            result.data.rows[result.data.count++]=parsed;
        }
        if(result.data.count)result.data.cursor=result.data.rows[result.data.count-1].id;
        if(result.data.more && result.data.count!=MaxRows)valid=false;
    }else if(valid){
        valid=mysql_num_fields(sql->pSQLResult)==RowColumns+1&&sql->uiNumRows==1;
        if(valid){
            auto row=mysql_fetch_row(sql->pSQLResult);uint64_t status=0;
            valid=row&&Unsigned(row[0],Unknown,status);
            if(valid&&status==Ok)valid=Parse(row+1,result.data.item)&&ValidRow(result.data.item)&&result.data.item.id==r.mail&&
                result.data.item.vnum==r.vnum&&result.data.item.amount==r.amount&&result.data.item.size==r.size;
            if(valid)result.data.status=uint8_t(status);
        }
    }
    if(!valid)result=Reply(r,r.action==List?DatabaseError:Unknown);
    if(r.action==Claim){
        if(result.data.status==Ok&&GetItemCacheSet(r.player)){
            TPlayerItem item{};const auto& row=result.data.item;
            item.id=row.id;item.owner=r.player;item.window=INVENTORY;item.pos=r.cell;item.vnum=row.vnum;item.count=row.amount;
            for(unsigned i=0;i<3;++i)item.alSockets[i]=row.sockets[i];
            for(unsigned i=0;i<7;++i){item.aAttr[i].bType=row.attrs[i].type;item.aAttr[i].sValue=row.attrs[i].value;}
            PutItemCache(&item,true);
        }else if(result.data.status==Unknown)FlushItemCacheSet(r.player); // resolve from durable SQL on relog
        m_materialItems.erase(r.mail);m_materialAccounts.erase(r.account);
    }else m_mailboxReaders.erase(r.player);
    SendResult(peer,context->handle,result);
}
#endif
