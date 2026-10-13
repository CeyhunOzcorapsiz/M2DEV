#include "stdafx.h"
#ifdef ENABLE_MATERIAL_STORAGE
#include "ClientManager.h"
#include "Cache.h"
#include "QID.h"
#include "Main.h"
#include "common/material_storage_rules.h"
#include "common/item_destroy_guard.h"
#include <memory>
#include <cerrno>
#include <cstdlib>
namespace {
bool Number(const char* s,uint64_t maximum,uint64_t& value) {
    if(!s || !*s || *s=='-')return false;
    char* end=nullptr;errno=0;value=std::strtoull(s,&end,10);return !errno && !*end && value<=maximum;
}
MaterialStorage::DBResult Reply(const MaterialStorage::DBRequest& r,uint8_t status) {
    MaterialStorage::DBResult result{};result.player=r.player;
    result.data.sequence=r.sequence;result.data.action=r.action;result.data.status=status;
    result.data.cell=r.cell;result.data.item=r.item;result.data.vnum=r.vnum;result.data.amount=r.amount;return result;
}
void Send(CPeer* peer,uint32_t handle,const MaterialStorage::DBResult& result) {
    if(peer){peer->EncodeHeader(MaterialStorage::DGHeader,handle,sizeof(result));peer->Encode(&result,sizeof(result));}
}
}
bool CClientManager::InitializeMaterialCatalog() {
    // Startup only. No user operation waits on the db core's main thread.
    auto clear=CDBManager::instance().DirectQuery("DELETE FROM material_storage_catalog");
    if(!clear || clear->uiSQLErrno)return false;
    std::string values;
    for(const auto& item:m_vec_itemTable)if(MaterialStorage::Eligible(item)) {
        if(!values.empty())values+=",";values+="("+std::to_string(item.dwVnum)+")";
    }
    if(values.empty())return true;
    auto insert=CDBManager::instance().DirectQuery(("INSERT INTO material_storage_catalog(vnum) VALUES"+values).c_str());
    return insert && !insert->uiSQLErrno;
}
void CClientManager::EraseMaterialItemCache(uint32_t id) {
    auto found=m_map_itemCache.find(id);if(found==m_map_itemCache.end())return;
    auto* cache=found->second;auto owner=m_map_pkItemCacheSetPtr.find(cache->Get()->owner);
    if(owner!=m_map_pkItemCacheSetPtr.end())owner->second->erase(cache);
    m_map_itemCache.erase(found);delete cache; // Deliberately no Flush/Delete SQL.
}
void CClientManager::QueryMaterial(CPeer* peer,uint32_t handle,const MaterialStorage::DBRequest& r) {
    using namespace MaterialStorage;
    auto reject=[&](uint8_t status){Send(peer,handle,Reply(r,status));};
    auto* login=GetLoginDataByAID(r.account);
    if(!r.player || !r.account || !r.sequence || r.action>Withdraw ||
       !login || !login->IsPlay() || login->GetLastPlayerID()!=r.player ||
       login->GetConnectedPeerHandle()!=peer->GetHandle() || !m_playerSaveSessions.Bound(r.player,peer->GetHandle(),handle)) {reject(Denied);return;}
    if(MaterialAccountBusy(r.account) || m_materialAccounts.size()>=256 || MaterialSaveBusy(r.player)){reject(Busy);return;}
    auto context=std::make_unique<MaterialQueryContext>();context->handle=handle;context->request=r;
    std::string query;
    if(r.action==List) {
        if(r.item || r.vnum || r.amount || r.cell){reject(Invalid);return;}
        if(m_materialReaders.count(r.account) || m_materialReaders.size()>=256){reject(Busy);return;}
        m_materialReaders.insert(r.account);
        query="SELECT vnum,amount FROM material_storage_balance WHERE account_id="+std::to_string(r.account)+
            " AND amount>0 AND vnum>"+std::to_string(r.cursor)+" ORDER BY vnum LIMIT 41";
    } else {
        const auto prototype=m_map_itemTableByVnum.find(r.vnum);
        const bool eligible=prototype!=m_map_itemTableByVnum.end() && Eligible(*prototype->second);
        uint8_t zero[16]{};
        if(!r.item || !r.vnum || !r.amount || r.amount>MaxStack || r.cell>=inventory_layout::Capacity || r.cursor ||
           !memcmp(r.nonce,zero,sizeof(zero)) || !eligible){reject(Denied);return;}
        if(r.action==Deposit) {
            auto* cache=GetItemCache(r.item);
            if(!cache || cache->Get()->owner!=r.player || cache->Get()->window!=INVENTORY || cache->Get()->pos!=r.cell ||
               cache->Get()->vnum!=r.vnum || cache->Get()->count!=r.amount){reject(Busy);return;}
        }
        // Same SQL_PLAYER FIFO as the CALL: all earlier inventory changes reach DB first.
        if(auto* set=GetItemCacheSet(r.player))for(auto* item:*set)item->Flush();
        m_materialAccounts.insert(r.account);m_materialItems.insert(r.item);
        query="CALL m2dev_material_transfer("+std::to_string(r.account)+","+std::to_string(r.player)+",X'"+Hex(r.nonce,16)+"',"+
            std::to_string(r.action)+","+std::to_string(r.item)+","+std::to_string(r.vnum)+","+std::to_string(r.amount)+","+std::to_string(r.cell)+")";
    }
    CDBManager::instance().ReturnQuery(query.c_str(),QID_MATERIAL_STORAGE,peer->GetHandle(),context.release());
}
void CClientManager::ResultMaterial(CPeer* peer,SQLMsg* message) {
    using namespace MaterialStorage;
    auto* info=static_cast<CQueryInfo*>(message->pvUserData);
    std::unique_ptr<MaterialQueryContext> context(static_cast<MaterialQueryContext*>(info->pvData));
    const auto& r=context->request;auto result=Reply(r,Unknown);auto* sql=message->Get();
    bool valid=!message->uiSQLErrno && sql && sql->pSQLResult && mysql_num_fields(sql->pSQLResult)==2;
    if(valid && r.action==List) {
        result.data.status=Ok;MYSQL_ROW row;
        while((row=mysql_fetch_row(sql->pSQLResult))) {
            uint64_t vnum=0,amount=0;
            if(!Number(row[0],UINT32_MAX,vnum) || !Number(row[1],MaxBalance,amount) || !vnum || !amount ||
               vnum<=r.cursor || (result.data.count && vnum<=result.data.rows[result.data.count-1].vnum)){valid=false;break;}
            if(result.data.count==MaxRows){result.data.more=1;break;}
            result.data.rows[result.data.count++]={static_cast<uint32_t>(vnum),amount};
        }
        if(result.data.count)result.data.cursor=result.data.rows[result.data.count-1].vnum;
    } else if(valid) {
        auto row=mysql_fetch_row(sql->pSQLResult);uint64_t status=0,balance=0;
        valid=sql->uiNumRows==1 && row && Number(row[0],Unknown,status) && Number(row[1],MaxBalance,balance);
        if(valid){result.data.status=static_cast<uint8_t>(status);result.data.balance=balance;}
    }
    if(!valid){result=Reply(r,r.action==List?DatabaseError:Unknown);}
    if(r.action!=List) {
        if(result.data.status==Ok && r.action==Deposit)EraseMaterialItemCache(r.item);
        else if(result.data.status==Ok && r.action==Withdraw && GetItemCacheSet(r.player)) {
            TPlayerItem item{};item.id=r.item;item.owner=r.player;item.window=INVENTORY;item.pos=r.cell;item.vnum=r.vnum;item.count=r.amount;
            PutItemCache(&item,true);
        } else if(result.data.status==Unknown) {
            // Resolve exclusively from durable SQL after relog; no speculative refund/grant.
            if(r.action==Deposit)EraseMaterialItemCache(r.item);
            FlushItemCacheSet(r.player);
        }
        m_materialItems.erase(r.item);m_materialAccounts.erase(r.account);
    }
    if(r.action==List)m_materialReaders.erase(r.account);
    Send(peer,context->handle,result);
}
void CClientManager::ResultMaterialSave(CPeer* peer,SQLMsg* message) {
    auto* info=static_cast<CQueryInfo*>(message->pvUserData);
    std::unique_ptr<MaterialQueryContext> context(static_cast<MaterialQueryContext*>(info->pvData));
    auto& save=context->save;
    if(!message->uiSQLErrno && message->Get() && message->Get()->uiAffectedRows!=UINT32_MAX && !MaterialItemFenced(save.id) && !m_materialSaveDestroyed.count(save.id)) {
        if(ItemDestroyGuard::PlayerWindow(save.window) && (!peer || m_playerSaveSessions.Bound(context->request.player,peer->GetHandle(),context->handle)))PutItemCache(&save,true);
    } else if(message->uiSQLErrno && message->uiSQLErrno!=1644 && peer)peer->Close();
    auto decrement=[](auto& map,uint32_t id){auto it=map.find(id);if(it!=map.end() && --it->second==0)map.erase(it);};
    decrement(m_materialSaveOwners,context->request.player);
    decrement(m_materialSaveAccounts,context->request.account);
    decrement(m_materialSaveItems,save.id);
    if(!m_materialSaveItems.count(save.id)) {
        m_materialSaveDestroyed.erase(save.id);
        m_materialPendingSave.erase(save.id);
    }
}
#endif
