#include "stdafx.h"
#ifdef ENABLE_ACCOUNT_STORAGE
#include "ClientManager.h"
#include "Cache.h"
#include "QID.h"
#include "common/account_storage_rules.h"
#include <memory>
#include <cerrno>
#include <cstdlib>
namespace {
const char* Columns="id,vnum,count,slot,size,socket0,socket1,socket2,attrtype0,attrvalue0,attrtype1,attrvalue1,attrtype2,attrvalue2,attrtype3,attrvalue3,attrtype4,attrvalue4,attrtype5,attrvalue5,attrtype6,attrvalue6";
bool Unsigned(const char* s,uint64_t max,uint64_t& out){if(!s||!*s||*s=='-')return false;char* end=nullptr;errno=0;out=strtoull(s,&end,10);return !errno && !*end && out<=max;}
bool Parse(MYSQL_ROW values,AccountStorage::Row& out){
    uint64_t v[22]{};
    for(unsigned i=0;i<22;++i){
        if(i>=9 && i%2){if(!values[i]||!*values[i])return false;char* end=nullptr;errno=0;auto n=strtoll(values[i],&end,10);if(errno || *end || n<INT16_MIN || n>INT16_MAX)return false;out.attrs[(i-9)/2].value=static_cast<int16_t>(n);}
        else{uint64_t max=i==3?UINT16_MAX:i==4||(i>=8)?UINT8_MAX:UINT32_MAX;if(!Unsigned(values[i],max,v[i]))return false;}
    }
    out.id=v[0];out.vnum=v[1];out.amount=v[2];out.slot=v[3];out.size=v[4];
    for(unsigned i=0;i<3;++i)out.sockets[i]=static_cast<int32_t>(static_cast<uint32_t>(v[5+i]));
    for(unsigned i=0;i<7;++i)out.attrs[i].type=v[8+i*2];return true;
}
AccountStorage::DBResult Reply(const AccountStorage::DBRequest& r,uint8_t status){AccountStorage::DBResult out{};out.player=r.player;out.data.sequence=r.sequence;out.data.action=r.action;out.data.status=status;out.data.cell=r.cell;out.data.item.id=r.item;out.data.item.vnum=r.vnum;out.data.item.amount=r.amount;out.data.item.size=r.size;return out;}
void Send(CPeer* peer,uint32_t handle,const AccountStorage::DBResult& r){if(peer){peer->EncodeHeader(AccountStorage::DGHeader,handle,sizeof(r));peer->Encode(&r,sizeof(r));}}
}
bool CClientManager::InitializeAccountCatalog(){
    auto clear=CDBManager::instance().DirectQuery("DELETE FROM account_storage_catalog");if(!clear||clear->uiSQLErrno)return false;
    std::string values;for(const auto& item:m_vec_itemTable)if(AccountStorage::Eligible(item)){if(!values.empty())values+=",";values+="("+std::to_string(item.dwVnum)+","+std::to_string(item.bSize)+")";}
    if(values.empty())return true;auto insert=CDBManager::instance().DirectQuery(("INSERT INTO account_storage_catalog(vnum,size) VALUES"+values).c_str());return insert&&!insert->uiSQLErrno;
}
void CClientManager::QueryAccount(CPeer* peer,uint32_t handle,const AccountStorage::DBRequest& r){
    using namespace AccountStorage;auto reject=[&](uint8_t status){Send(peer,handle,Reply(r,status));};auto* login=GetLoginDataByAID(r.account);
    if(!r.player || !r.account || !r.sequence || r.action>Withdraw || !login || !login->IsPlay() || login->GetLastPlayerID()!=r.player || login->GetConnectedPeerHandle()!=peer->GetHandle() || !m_playerSaveSessions.Bound(r.player,peer->GetHandle(),handle)){reject(Denied);return;}
    if(MaterialAccountBusy(r.account) || MaterialSaveBusy(r.player) || m_materialAccounts.size()>=256){reject(Busy);return;}
    auto context=std::make_unique<AccountQueryContext>();context->handle=handle;context->request=r;std::string query;
    if(r.action==List){
        if(r.item||r.vnum||r.amount||r.size||r.cell){reject(Invalid);return;}
        if(m_accountReaders.count(r.account)||m_accountReaders.size()>=256){reject(Busy);return;}m_accountReaders.insert(r.account);
        query=std::string("SELECT ")+Columns+" FROM account_storage_item WHERE account_id="+std::to_string(r.account)+" AND id>"+std::to_string(r.cursor)+" ORDER BY id LIMIT 41";
    }else{
        auto proto=m_map_itemTableByVnum.find(r.vnum);uint8_t zero[16]{};
        if(!r.item||!r.vnum||!r.amount||r.amount>200||!r.size||r.size>3||r.cursor||r.cell>=inventory_layout::Capacity||r.cell/45!=(r.cell+(r.size-1)*5)/45||!memcmp(r.nonce,zero,16)||proto==m_map_itemTableByVnum.end()||!Eligible(*proto->second)||proto->second->bSize!=r.size){reject(Denied);return;}
        if(r.action==Deposit){auto* cache=GetItemCache(r.item);if(!cache||cache->Get()->owner!=r.player||cache->Get()->window!=INVENTORY||cache->Get()->pos!=r.cell||cache->Get()->vnum!=r.vnum||cache->Get()->count!=r.amount){reject(Busy);return;}}
        if(auto* set=GetItemCacheSet(r.player))for(auto* item:*set)item->Flush();
        m_materialAccounts.insert(r.account);m_materialItems.insert(r.item);
        query="CALL m2dev_account_transfer("+std::to_string(r.account)+","+std::to_string(r.player)+",X'"+MaterialStorage::Hex(r.nonce,16)+"',"+std::to_string(r.action)+","+std::to_string(r.item)+","+std::to_string(r.vnum)+","+std::to_string(r.amount)+","+std::to_string(r.size)+","+std::to_string(r.cell)+")";
    }
    CDBManager::instance().ReturnQuery(query.c_str(),QID_ACCOUNT_STORAGE,peer->GetHandle(),context.release());
}
void CClientManager::ResultAccount(CPeer* peer,SQLMsg* message){
    using namespace AccountStorage;auto* info=static_cast<CQueryInfo*>(message->pvUserData);std::unique_ptr<AccountQueryContext> context(static_cast<AccountQueryContext*>(info->pvData));const auto& r=context->request;
    auto result=Reply(r,Unknown);auto* sql=message->Get();bool valid=!message->uiSQLErrno&&sql&&sql->pSQLResult;
    if(valid&&r.action==List){
        valid=mysql_num_fields(sql->pSQLResult)==22;result.data.status=Ok;MYSQL_ROW row;
        while(valid&&(row=mysql_fetch_row(sql->pSQLResult))){Row parsed{};if(!Parse(row,parsed)||!ValidRow(parsed)||parsed.id<=r.cursor||(result.data.count&&parsed.id<=result.data.rows[result.data.count-1].id)){valid=false;break;}
            if(result.data.count==MaxRows){result.data.more=1;break;}result.data.rows[result.data.count++]=parsed;}
        if(result.data.count)result.data.cursor=result.data.rows[result.data.count-1].id;
    }else if(valid){
        valid=mysql_num_fields(sql->pSQLResult)==23&&sql->uiNumRows==1;
        if(valid){auto row=mysql_fetch_row(sql->pSQLResult);uint64_t status=0;valid=row&&Unsigned(row[0],Unknown,status);if(valid&&status==Ok)valid=Parse(row+1,result.data.item)&&ValidRow(result.data.item)&&result.data.item.id==r.item&&result.data.item.vnum==r.vnum&&result.data.item.amount==r.amount&&result.data.item.size==r.size;if(valid)result.data.status=status;}
    }
    if(!valid)result=Reply(r,r.action==List?DatabaseError:Unknown);
    if(r.action!=List){
        if(result.data.status==Ok&&r.action==Deposit)EraseMaterialItemCache(r.item);
        else if(result.data.status==Ok&&r.action==Withdraw&&GetItemCacheSet(r.player)){auto item=PlayerItem(result.data.item,r.player,r.cell);PutItemCache(&item,true);}
        else if(result.data.status==Unknown){EraseMaterialItemCache(r.item);FlushItemCacheSet(r.player);}
        m_materialItems.erase(r.item);m_materialAccounts.erase(r.account);
    }else m_accountReaders.erase(r.account);
    Send(peer,context->handle,result);
}
#endif
