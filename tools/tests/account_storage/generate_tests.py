"""Compile actual game transfer/save code with the existing fake transport fixture."""
from pathlib import Path
import runpy
import sys
root=Path(__file__).resolve().parents[3]
fixture=runpy.run_path(str(root/'tools/tests/material_storage/generate_tests.py'))['code']
runpy.run_path(str(root/'tools/tests/material_storage/generate_cache_tests.py'))
fixture=fixture[:fixture.index('int main(){')]
fixture=fixture.replace('#include "common/material_storage_rules.h"','#include "common/account_storage_rules.h"')
fixture=fixture.replace('void SetSkipSave(bool b)', 'uint32_t GetAntiFlag(){return proto.dwAntiFlags;}uint8_t GetSize(){return proto.bSize;}void SetSockets(const int32_t* p){memcpy(sockets,p,sizeof(sockets));}void SetForceAttribute(unsigned i,uint8_t type,int16_t value){attributes[i].bType=type;attributes[i].sValue=value;}void SetSkipSave(bool b)')
fixture=fixture.replace('MaterialStorage::Result reply{};', 'AccountStorage::Result accountReply{};MaterialStorage::Result reply{};')
fixture=fixture.replace('CHECK(size==sizeof(reply));memcpy(&reply,p,size);','if(size==sizeof(accountReply))memcpy(&accountReply,p,size);else{CHECK(size==sizeof(reply));memcpy(&reply,p,size);}')
fixture=fixture.replace('MaterialStorage::DBRequest request{};unsigned packets=0;', 'AccountStorage::DBRequest accountRequest{};MaterialStorage::DBRequest request{};unsigned packets=0;')
fixture=fixture.replace('CHECK(header==GD::MATERIAL_STORAGE && handle==7 && size==sizeof(request));memcpy(&request,p,size);', 'CHECK(handle==7);if(header==AccountStorage::GDHeader){CHECK(size==sizeof(accountRequest));memcpy(&accountRequest,p,size);}else{CHECK(header==GD::MATERIAL_STORAGE&&size==sizeof(request));memcpy(&request,p,size);}')
header=(root/'m2dev-server-src/src/game/char.h').read_text(encoding='utf-8')
members=header[header.index('        bool IsStoragePending()const'):header.index('        bool IsMaterialPending()const')]
fixture=fixture.replace('bool IsStoragePending()const{return IsMaterialPending();}',members)
fixture=fixture.replace('bool CanHandleItem(){return !IsMaterialPending();}', 'bool CanHandleItem(){return !IsStoragePending();}')
fixture=fixture.replace('pos.cell<inventory_layout::Capacity && !bag[pos.cell] && (!IsMaterialPending() || m_materialRequest.cell!=pos.cell)', 'pos.cell<inventory_layout::Capacity && !bag[pos.cell] && !AccountCellReserved(pos.cell,1) && (!IsMaterialPending() || m_materialRequest.cell!=pos.cell)')
fixture+='\n#ifndef IS_SET\n#define IS_SET(flag,bit) (((flag)&(bit))!=0)\n#endif\n'
source=(root/'m2dev-server-src/src/game/char_account_storage.cpp').read_text(encoding='utf-8')
fixture+=source[source.index('namespace {'):source.rfind('#endif')]
fixture+=r'''
AccountStorage::DBResult ReceiptAccount(const AccountStorage::DBRequest& r,uint8_t status){AccountStorage::DBResult out{};out.player=r.player;auto& d=out.data;d.sequence=r.sequence;d.action=r.action;d.status=status;d.cell=r.cell;d.item.id=r.item;d.item.vnum=r.vnum;d.item.amount=r.amount;d.item.size=r.size;return out;}
int main(){
 auto& manager=ITEM_MANAGER::instance();manager.proto.dwVnum=100;manager.proto.bType=ITEM_ARMOR;manager.proto.bSize=3;manager.proto.aLimits[0].bType=LIMIT_LEVEL;
 CHECK(AccountStorage::Eligible(manager.proto));auto restricted=manager.proto;restricted.dwAntiFlags=ITEM_ANTIFLAG_SAFEBOX;CHECK(!AccountStorage::Eligible(restricted));restricted=manager.proto;restricted.aLimits[1].bType=LIMIT_REAL_TIME;CHECK(!AccountStorage::Eligible(restricted));restricted=manager.proto;restricted.bType=ITEM_UNIQUE;CHECK(!AccountStorage::Eligible(restricted));
 CHARACTER ch;auto* item=new Item;item->owner=&ch;item->cell=5;item->proto=manager.proto;item->sockets[0]=-1;item->attributes[0].bType=7;item->attributes[0].sValue=-123;ch.bag[5]=item;manager.items[17]=item;
 AccountStorage::Request request{};request.sequence=1;request.action=AccountStorage::Deposit;request.cell=5;ch.AccountRequest(request);
 CHECK(events==std::vector<int>({1,2,3})&&ch.IsStoragePending()&&!ch.CanHandleItem()&&!ch.bag[5]&&!item->GetOwner());
 CHECK(ch.AccountCellReserved(0,2)&&ch.AccountCellReserved(15,1)&&!ch.AccountCellReserved(6,3));manager.SaveSingleItem(item);CHECK(!db.destroys);
 auto saved=db.accountRequest;ch.AccountResult(ReceiptAccount(saved,AccountStorage::Denied));CHECK(!ch.IsStoragePending()&&ch.bag[5]==item&&!item->skip&&!item->exchanging&&item->sockets[0]==-1&&item->attributes[0].sValue==-123);
 request.sequence=2;ch.AccountRequest(request);saved=db.accountRequest;ch.AccountResult(ReceiptAccount(saved,AccountStorage::Ok));CHECK(!manager.Find(17)&&ch.sync==1&&!ch.IsStoragePending());
 AccountStorage::Row row{};row.id=17;row.vnum=100;row.amount=10;row.size=3;row.sockets[0]=-1;row.attrs[0].type=7;row.attrs[0].value=-123;ch.m_accountRows[17]=row;
 request={};request.sequence=3;request.action=AccountStorage::Withdraw;request.item=17;ch.AccountRequest(request);saved=db.accountRequest;CHECK(ch.IsStoragePending()&&!manager.Find(17));
 auto receipt=ReceiptAccount(saved,AccountStorage::Ok);receipt.data.item=row;ch.AccountResult(receipt);auto* delivered=manager.Find(17);CHECK(delivered&&delivered->owner==&ch&&!delivered->skip&&delivered->sockets[0]==-1&&delivered->attributes[0].sValue==-123&&ch.m_accountRows.empty());
 auto count=manager.items.size();ch.AccountResult(receipt);CHECK(manager.items.size()==count); // duplicate receipt cannot deliver twice
 request={};request.sequence=4;request.action=AccountStorage::Withdraw;request.item=18;ch.AccountRequest(request);CHECK(!ch.IsStoragePending()); // ID absent from server list
 ch.m_accountRows[18]=row;ch.m_accountRows[18].id=18;request.sequence=5;ch.AccountRequest(request);saved=db.accountRequest;ch.AccountResult(ReceiptAccount(saved,AccountStorage::Unknown));CHECK(ch.desc.phase==PHASE_CLOSE&&!manager.Find(18));
 request={};request.sequence=1;request.action=AccountStorage::Deposit;request.cell=UINT16_MAX;CHECK(!AccountStorage::Valid(request));
 puts("Production account escrow/save, multi-cell reservation, full-property receipt, duplicate/unknown and eligibility tests passed");
}
'''
Path(sys.argv[1],'account_game_tests.cpp').write_text(fixture,encoding='utf-8')
db=(root/'m2dev-server-src/src/db/ClientManagerAccountStorage.cpp').read_text(encoding='utf-8')
parser=db[db.index('bool Unsigned('):db.index('AccountStorage::DBResult Reply')]
row_test=r'''
#include <cstdio>
#include <cstdlib>
#include <cerrno>
#include <string>
#include <array>
#include "common/account_storage.h"
using MYSQL_ROW=char**;
#define CHECK(v) do{if(!(v)){fprintf(stderr,"line %d: %s\n",__LINE__,#v);std::abort();}}while(false)
'''+parser+r'''
int main(){
 std::array<std::string,22> values;for(auto& s:values)s="0";
 values[0]="123";values[1]="100";values[2]="1";values[3]="170";values[4]="2";values[5]="4294967295";values[8]="7";values[9]="-32768";
 char* fields[22];for(unsigned i=0;i<22;++i)fields[i]=values[i].data();AccountStorage::Row row{};
 CHECK(Parse(fields,row)&&AccountStorage::ValidRow(row)&&row.sockets[0]==-1&&row.attrs[0].value==INT16_MIN&&row.attrs[0].type==7);
 values[9]="-32769";fields[9]=values[9].data();CHECK(!Parse(fields,row));
 values[9]="0";fields[9]=values[9].data();values[5]="4294967296";fields[5]=values[5].data();CHECK(!Parse(fields,row));
 fields[5]=nullptr;CHECK(!Parse(fields,row));
 AccountStorage::Request request{};request.sequence=1;CHECK(sizeof(request)==19&&AccountStorage::Valid(request));request.cell=65535;request.action=AccountStorage::Deposit;CHECK(!AccountStorage::Valid(request));
 puts("Production account row parser: signed attributes, uint32 sockets, null/overflow and packet bounds passed");
}
'''
Path(sys.argv[1],'account_row_tests.cpp').write_text(row_test,encoding='utf-8')
