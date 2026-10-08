"""Compile production info query/parser/session gates with isolated adapters."""
from pathlib import Path
import sys
root = Path(__file__).resolve().parents[3]
def extract(source, signature):
    start = source.index(signature)
    end = source.index('{',start)+1
    depth = 1
    while depth:
        depth += (source[end]=='{') - (source[end]=='}')
        end += 1
    return source[start:end]
db = (root/'m2dev-server-src/src/db/OfflineShopSearch.cpp').read_text(encoding='utf-8')
game = (root/'m2dev-server-src/src/game/offline_shop.cpp').read_text(encoding='utf-8')
header = (root/'m2dev-server-src/src/common/offline_shop_info.h').as_posix()
prelude = '''#include <cstdlib>
#include <cstring>
#include <cerrno>
#include <memory>
#include <string>
#include <vector>
#include <cstdint>
'''+f'#include "{header}"\n'+'''
void check(bool ok) { if (!ok) std::abort(); }
void strlcpy(char* out, const char* in, size_t size) {
    if (!size) return; std::strncpy(out,in,size-1); out[size-1]=0;
}
struct Rows { unsigned fields=7; size_t next=0; std::vector<std::vector<const char*>> rows; };
using MYSQL_ROW = const char**;
unsigned mysql_num_fields(Rows* data) { return data->fields; }
MYSQL_ROW mysql_fetch_row(Rows* data) {
    return data->next<data->rows.size() ? data->rows[data->next++].data() : nullptr;
}
struct SQLResult { Rows* pSQLResult; };
struct SQLMsg { void* pvUserData; unsigned uiSQLErrno=0; SQLResult result;
    SQLResult* Get() { return &result; } };
struct CQueryInfo { void* pvData; };
struct CPeer {
    unsigned replies=0; uint32_t handle=0; OfflineShopInfo::DGResult result{};
    uint32_t GetHandle() { return 77; }
    void EncodeHeader(uint16_t header,uint32_t h,size_t size) {
        check(header==OfflineShopInfo::DGHeader && size==sizeof(result)); handle=h;
    }
    void Encode(const void* data,size_t size) { ++replies; std::memcpy(&result,data,size); }
};
constexpr unsigned QID_OFFLINE_SHOP_INFO=9;
struct CDBManager {
    std::string query; void* context=nullptr;
    static CDBManager& instance() { static CDBManager db; return db; }
    void ReturnQuery(const char* text,unsigned qid,uint32_t peer,void* c) {
        check(qid==QID_OFFLINE_SHOP_INFO && peer==77); query=text; context=c;
    }
};
unsigned freed=0;
namespace OfflineShopDB {
struct Context { uint32_t handle,player,sequence; ~Context(){++freed;} };
'''
production = '\n'.join(extract(db,s) for s in ('bool Number(', 'void MyInfo(', 'void InfoResult('))
game_adapter = '''
}
struct Character { uint32_t pid=42,m_offlineInfoSequence=10,m_offlineInfoTime=100;
    uint32_t GetPlayerID(){return pid;} } character;
struct Desc { unsigned packets=0; Character* GetCharacter(){return &character;}
    void Packet(const void*,size_t size){check(size==sizeof(OfflineShopInfo::GCResult));++packets;} } desc;
using LPDESC=Desc*; using LPCHARACTER=Character*;
struct DESC_MANAGER { static DESC_MANAGER& instance(){static DESC_MANAGER m;return m;}
    LPDESC FindByHandle(uint32_t h){return h==1 ? &desc:nullptr;} };
uint32_t now=100;
uint32_t get_dword_time(){return now;}
struct COfflineShopManager { void ReceiveInfoResult(uint32_t,const OfflineShopInfo::DGResult&); };
'''
tests = '''
int main() {
    CPeer peer;
    auto invoke=[&](Rows& rows,unsigned error=0,CPeer* target=&peer) {
        OfflineShopDB::MyInfo(&peer,123,{42,10});
        auto& db=CDBManager::instance();
        check(db.query.find("WHERE s.owner_id=42")!=std::string::npos);
        check(db.query.find("LEFT JOIN")!=std::string::npos && db.query.find("LIMIT 257")!=std::string::npos);
        CQueryInfo info{db.context}; SQLMsg message{&info,error,{&rows}};
        const auto before=freed;
        OfflineShopDB::InfoResult(target,&message); check(freed==before+1);
        db.context=nullptr;
    };
    Rows empty; invoke(empty); check(peer.result.snapshot.count==0 && peer.result.snapshot.status==0);
    Rows ledger; ledger.rows={{"Pazar_Ad","1099511627776","20",nullptr,nullptr,nullptr,nullptr}};
    invoke(ledger); check(peer.result.snapshot.earnedGold==1099511627776LL && !peer.result.snapshot.hasShop && peer.result.snapshot.remaining==0);
    Rows item; item.rows={{"Pazar_Ad","25","4294967296","1","11299","3","2000000000"}};
    invoke(item); check(peer.handle==123 && peer.result.player==42 && peer.result.sequence==10);
    check(OfflineShopInfo::Valid(peer.result.snapshot) && peer.result.snapshot.remaining==4294967296ULL);
    auto success=peer.result;
    Rows malformed; malformed.rows={{"bad","-1","0","1","11299","3","100"}};
    invoke(malformed); check(peer.result.snapshot.status==1 && peer.result.snapshot.count==0);
    Rows overflow; overflow.rows.assign(257,item.rows[0]); invoke(overflow);
    check(peer.result.snapshot.status==1 && peer.result.snapshot.count==0);
    Rows fields; fields.fields=6; invoke(fields); check(peer.result.snapshot.status==1);
    Rows sqlError; invoke(sqlError,1); check(peer.result.snapshot.status==1);
    const auto replies=peer.replies;
    Rows lost; invoke(lost,0,nullptr); check(peer.replies==replies);
    COfflineShopManager manager;
    manager.ReceiveInfoResult(1,success); check(desc.packets==1);
    manager.ReceiveInfoResult(2,success); check(desc.packets==1);
    success.player=43; manager.ReceiveInfoResult(1,success); check(desc.packets==1);
    success.player=42; success.sequence=9; manager.ReceiveInfoResult(1,success); check(desc.packets==1);
    success.sequence=10; now=30101; manager.ReceiveInfoResult(1,success); check(desc.packets==1);
    character.m_offlineInfoTime=UINT32_MAX-5; now=10;
    manager.ReceiveInfoResult(1,success); check(desc.packets==2);
    success.snapshot.count=257; manager.ReceiveInfoResult(1,success); check(desc.packets==2);
}
'''
# Lambda defaults cannot reference a captured local; provide the target explicitly.
tests = tests.replace('unsigned error=0,CPeer* target=&peer','unsigned error,CPeer* target')
for name in ('empty','ledger','item','malformed','overflow','fields'):
    tests=tests.replace(f'invoke({name});',f'invoke({name},0,&peer);')
tests=tests.replace('invoke(sqlError,1);','invoke(sqlError,1,&peer);')
Path(sys.argv[1]).write_text(prelude+production+game_adapter+
    extract(game,'void COfflineShopManager::ReceiveInfoResult(')+tests,encoding='utf-8')
