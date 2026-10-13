"""Compile production grid, quickslot and exchange placement with fake sessions/items."""
from pathlib import Path
import re
import sys
root = Path(__file__).resolve().parents[3]
def scope(source, signature):
    start=source.index(signature); begin=source.index('{',start)
    masked=re.sub(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"', lambda m:' '*len(m[0]),source)
    depth=0
    for end in range(begin,len(source)):
        if masked[end]=='{': depth+=1
        if masked[end]=='}':
            depth-=1
            if not depth: return source[start:end+1]
    raise ValueError(signature)
prefix=r'''
#include <algorithm>
#include <cstdlib>
#include <cstdio>
#include <cstring>
#include <ctime>
#include <vector>
#include <memory>
using BYTE=uint8_t;
'''.replace('using BYTE=uint8_t;','#include <cstdint>\nusing BYTE=uint8_t;\nusing WORD=uint16_t;\nusing DWORD=uint32_t;\nusing LONG=int32_t;\nusing INT=int32_t;')+r'''
#include "common/tables.h"
#include "libgame/grid.h"
#define CHECK(v) do { if (!(v)) { fprintf(stderr,"line %d: %s\n",__LINE__,#v); std::abort(); } } while(false)
#define sys_err(...) ((void)0)
#define thecore_memcpy std::memcpy
struct Item { BYTE size=1; uint16_t cell=0; bool soul=false; BYTE GetSize() const{return size;}
uint16_t GetCell()const{return cell;} bool IsDragonSoul()const{return soul;} int GetValue(int)const{return 7;} };
using LPITEM=Item*;
struct Desc { template<class T> void Packet(T*,size_t){} };
struct packet_quickslot_add {uint16_t header,length; BYTE pos; TQuickslot slot;};
struct packet_quickslot_del {uint16_t header,length; BYTE pos;};
struct CBeltInventoryHelper { static bool IsAvailableCell(unsigned cell,int){return cell<16;} };
struct CHARACTER {
 struct { inventory_layout::GridCell bItemGrid[INVENTORY_AND_EQUIP_SLOT_MAX]{};
 WORD wDSItemGrid[DRAGON_SOUL_INVENTORY_MAX_NUM]{}; } m_pointsInstant;
 Item* items[INVENTORY_AND_EQUIP_SLOT_MAX]{}; Item belt; bool hasBelt=true;
 TQuickslot m_quickslot[QUICKSLOT_MAX_NUM]{};
 LPITEM GetWear(BYTE) const{return hasBelt?const_cast<Item*>(&belt):nullptr;}
 LPITEM GetInventoryItem(int cell) {return items[cell];}
 bool DragonSoul_IsQualified(){return true;}
 void CopyDragonSoulItemGrid(std::vector<WORD>& grid){grid.resize(DRAGON_SOUL_INVENTORY_MAX_NUM);}
 Desc* GetDesc(){return nullptr;}
 bool IsEmptyItemGrid(TItemPos,BYTE,int=-1) const;
 int GetEmptyInventory(BYTE) const;
 bool SetQuickslot(BYTE,TQuickslot&); bool DelQuickslot(BYTE);
 void SyncQuickslot(BYTE,uint16_t,uint16_t);
 void ChainQuickslotItem(LPITEM,BYTE,uint16_t);
};
using LPCHARACTER=CHARACTER*;
struct DSManager {static DSManager& instance(){static DSManager v;return v;} WORD GetBasePosition(LPITEM){return 0;}};
constexpr int EXCHANGE_ITEM_MAX_NUM=12;
struct CExchange {CHARACTER* owner; CExchange* company; LPITEM m_apItems[EXCHANGE_ITEM_MAX_NUM]{};
 CHARACTER* GetOwner(){return owner;} CExchange* GetCompany(){return company;} bool CheckSpace();};
'''
grid=(root/'m2dev-server-src/src/libgame/grid.cpp').read_text(encoding='utf-8')
item=(root/'m2dev-server-src/src/game/char_item.cpp').read_text(encoding='utf-8')
quick=(root/'m2dev-server-src/src/game/char_quickslot.cpp').read_text(encoding='utf-8')
exchange=(root/'m2dev-server-src/src/game/exchange.cpp').read_text(encoding='utf-8')
code=prefix+grid[grid.index('CGrid::CGrid('):]
for src, functions in ((item,('bool CHARACTER::IsEmptyItemGrid(', 'int CHARACTER::GetEmptyInventory(')),
                       (quick,('bool CHARACTER::SetQuickslot(', 'bool CHARACTER::DelQuickslot(',
                               'void CHARACTER::SyncQuickslot(', 'void CHARACTER::ChainQuickslotItem(')),
                       (exchange,('bool CExchange::CheckSpace(',))):
    code+='\n'.join(scope(src,signature) for signature in functions)
manager=(root/'m2dev-server-src/src/db/ClientManager.cpp').read_text(encoding='utf-8')
a=manager.index('case GD::SETUP:');b=manager.index('case GD::GUILD_CREATE:',a)
code+=r'''
struct Peer { bool closed=false; void Close(){closed=true;} };
struct Manager { unsigned accepted=0; void QUERY_SETUP(Peer*,uint32_t,const char*){++accepted;}
void Process(Peer* peer,uint32_t dwLength,const char* data){uint32_t dwHandle=0; switch(GD::SETUP){
'''+manager[a:b]+r''' }} };
'''
code+=r'''
int main(){
 Manager manager; Peer peer; TPacketGDSetup setup{}; setup.inventoryPages=inventory_layout::PageCount;
 manager.Process(&peer,sizeof(setup),reinterpret_cast<const char*>(&setup)); CHECK(!peer.closed && manager.accepted==1);
 peer={}; manager.accepted=0; setup.inventoryPages=inventory_layout::PageCount==4?2:4;
 manager.Process(&peer,sizeof(setup),reinterpret_cast<const char*>(&setup)); CHECK(peer.closed && !manager.accepted);
 peer={}; setup.inventoryPages=inventory_layout::PageCount;
 manager.Process(&peer,sizeof(setup)-1,""); CHECK(peer.closed && !manager.accepted);
 peer={}; setup.dwLoginCount=1;
 manager.Process(&peer,sizeof(setup),reinterpret_cast<const char*>(&setup)); CHECK(peer.closed && !manager.accepted);
 std::vector<char> message(sizeof(setup)+sizeof(TPacketLoginOnSetup)); memcpy(message.data(),&setup,sizeof(setup));
 peer={}; manager.Process(&peer,message.size(),message.data()); CHECK(!peer.closed && manager.accepted==1);
 peer={}; manager.accepted=0; manager.Process(&peer,sizeof(setup)+1,message.data()); CHECK(peer.closed && !manager.accepted);
 CHARACTER ch;
 CHECK(sizeof(TQuickslot)==1+sizeof(inventory_layout::GridCell));
 for(uint16_t cell=0;cell<INVENTORY_MAX_NUM;++cell) {
   CHECK(ch.IsEmptyItemGrid(TItemPos(INVENTORY,cell),1));
   const bool fit=cell%45<35;
   CHECK(ch.IsEmptyItemGrid(TItemPos(INVENTORY,cell),3)==fit);
 }
 CHECK(!ch.IsEmptyItemGrid(TItemPos(INVENTORY,65535),1));
 CHECK(!ch.IsEmptyItemGrid(TItemPos(INVENTORY,0),0));
 CHECK(!ch.IsEmptyItemGrid(TItemPos(INVENTORY,0),255));
 const uint16_t last=BELT_INVENTORY_SLOT_END-1;
 CHECK(ch.IsEmptyItemGrid(TItemPos(INVENTORY,last),1));
 ch.m_pointsInstant.bItemGrid[last]=last+1;
 CHECK(!ch.IsEmptyItemGrid(TItemPos(INVENTORY,last),1));
 CHECK(ch.IsEmptyItemGrid(TItemPos(INVENTORY,last),1,last));
 CHECK(!ch.IsEmptyItemGrid(TItemPos(INVENTORY,static_cast<uint16_t>(last+1)),1));
 TQuickslot slot{QUICKSLOT_TYPE_ITEM,last};
 CHECK(ch.SetQuickslot(0,slot)); CHECK(ch.m_quickslot[0].pos==last);
 TQuickslot invalid{QUICKSLOT_TYPE_ITEM,static_cast<inventory_layout::GridCell>(inventory_layout::QuickslotDelete)}; CHECK(!ch.SetQuickslot(1,invalid));
 invalid.pos=INVENTORY_MAX_NUM; CHECK(!ch.SetQuickslot(1,invalid));
 invalid.type=QUICKSLOT_TYPE_SKILL; invalid.pos=static_cast<inventory_layout::GridCell>(inventory_layout::QuickslotDelete); CHECK(!ch.SetQuickslot(1,invalid));
 ch.SyncQuickslot(QUICKSLOT_TYPE_ITEM,last,0); CHECK(ch.m_quickslot[0].pos==0);
 ch.SyncQuickslot(QUICKSLOT_TYPE_ITEM,0,inventory_layout::QuickslotDelete); CHECK(ch.m_quickslot[0].type==0);
 ch.m_pointsInstant.wDSItemGrid[8]=9;
 CHECK(!ch.IsEmptyItemGrid(TItemPos(DRAGON_SOUL_INVENTORY,0),2));
 CHARACTER victim; CExchange first{&ch},second{&victim}; first.company=&second; second.company=&first;
 Item one; std::vector<Item> contents(INVENTORY_MAX_NUM);
 for(unsigned i=0;i<INVENTORY_MAX_NUM;++i) victim.items[i]=&contents[i];
 first.m_apItems[0]=&one; CHECK(!first.CheckSpace());
 victim.items[INVENTORY_MAX_NUM-1]=nullptr; CHECK(first.CheckSpace());
 Item tall; tall.size=3; first.m_apItems[0]=&tall; CHECK(!first.CheckSpace());
 for(unsigned i=INVENTORY_MAX_NUM-15;i<INVENTORY_MAX_NUM;++i)victim.items[i]=nullptr;
 CHECK(first.CheckSpace());
 // Two separated empty cells across a page boundary cannot fit one tall item.
 for(unsigned i=0;i<INVENTORY_MAX_NUM;++i)victim.items[i]=&contents[i];
 victim.items[40]=nullptr;victim.items[45]=nullptr; tall.size=2; CHECK(!first.CheckSpace());
 // No shared scratch state between independent trades.
 victim.items[0]=nullptr; victim.items[5]=nullptr; CHECK(first.CheckSpace());
 puts("Production inventory placement/quickslots/exchange passed");
}
'''
Path(sys.argv[1],'inventory_tests.cpp').write_text(code,encoding='utf-8')
