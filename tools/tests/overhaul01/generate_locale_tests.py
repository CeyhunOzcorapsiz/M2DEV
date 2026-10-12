"""Compile production locale callbacks/config and real creation coordinates."""
from pathlib import Path
import re, sys

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(sys.argv[1])


def function(text, signature):
    start = text.index(signature)
    brace = text.index('{', start)
    masked = re.sub(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"',
                    lambda m: ' ' * len(m[0]), text)
    depth = 0
    for end in range(brace, len(text)):
        if masked[end] == '{': depth += 1
        if masked[end] == '}':
            depth -= 1
            if not depth: return text[start:end+1]
    raise RuntimeError('Unclosed production function')


server = (ROOT / 'm2dev-server-src/src/game/locale_service.cpp').read_text(encoding='utf-8')
source = r'''
#include <string>
#include <set>
#include <cstring>
#include <cstdio>
#include <cctype>
using namespace std;
string g_stServiceName, g_stLocale, g_stServiceBasePath, g_stServiceMapPath,
       g_stQuestDir, g_stLocaleFilename;
set<string> g_setQuestObjectDir;
int g_iUseLocale=0, PK_PROTECT_LEVEL=30;
int (*check_name)(const char*)=nullptr;
int (*is_twobyte)(const char*)=nullptr;
bool banned=false;
int check_name_independent(const char*) { return !banned; }
int is_twobyte_euckr(const char*) { return 0; }
template<class... T> void sys_err(T...) {}
#define TRUE 1
NAME
INIT
int main(int argc, char** argv) {
    if (argc!=2) return 1;
    string name=argv[1];
    bool supported=name=="english" || name=="turkey";
    if (LocaleService_Init(name)!=supported) return 2;
    if (!supported) return !g_stServiceName.empty();
    if (g_stServiceBasePath!="locale/"+name ||
        g_stServiceMapPath!=g_stServiceBasePath+"/map" ||
        g_stQuestDir!=g_stServiceBasePath+"/quest" ||
        g_stLocaleFilename!=g_stServiceBasePath+"/locale_string.txt" ||
        g_setQuestObjectDir!=set<string>{g_stQuestDir+"/object"} ||
        g_stLocale!=(name=="turkey" ? "latin5" : "latin1") ||
        !g_iUseLocale || PK_PROTECT_LEVEL!=15 ||
        check_name!=check_name_alphabet || is_twobyte!=is_twobyte_euckr) return 3;
    if (!check_name("Ceyhun12") || check_name("") || check_name("a") ||
        check_name("bad name") || check_name("../tr") || check_name(nullptr)) return 4;
    banned=true;
    if (check_name("Ceyhun12")) return 5;
    auto path=g_stServiceBasePath;
    if (LocaleService_Init("english") || g_stServiceBasePath!=path) return 6;
}
'''.replace('NAME', function(server, 'int check_name_alphabet(')).replace('INIT', function(server, 'bool LocaleService_Init('))
(OUT/'server_locale.cpp').write_text(source, encoding='utf-8')

client = (ROOT/'m2dev-client-src/src/UserInterface/Locale.cpp').read_text(encoding='utf-8')
source = r'''
#include <cstdio>
#include <cstring>
#include <string>
char MULTI_LOCALE_NAME[256], MULTI_LOCALE_PATH[256];
LOAD
int main() {
    for (const char* value : {"en", "tr", "de", "../tr", "TR", "", "tr/../../ae"}) {
        auto fp=fopen("locale-fixture.cfg","wt");
        if (!fp) return 1;
        fprintf(fp,"%s\n",value); fclose(fp);
        LoadConfig("locale-fixture.cfg");
        std::string expected=strcmp(value,"tr")==0 ? "tr" : "en";
        if (MULTI_LOCALE_NAME!=expected || MULTI_LOCALE_PATH!="locale/"+expected) return 2;
    }
    remove("locale-fixture.cfg");
    LoadConfig("missing-locale-fixture.cfg");
    if (strcmp(MULTI_LOCALE_NAME,"en")) return 3;
}
'''.replace('LOAD', function(client, 'void LoadConfig('))
(OUT/'client_locale.cpp').write_text(source, encoding='utf-8')
header=(ROOT/'m2dev-server-src/src/game/start_position.h').as_posix()
source=r'''
#include <string>
#include <cstdint>
using BYTE=uint8_t; using DWORD=uint32_t;
#define LC_TEXT(x) x
#include "HEADER"
char g_nation_name[4][32]{};
DWORD g_start_position[4][2]{}, arena_return_position[4][2]{};
DWORD g_create_position[4][2]={{0,0},{100,200},{300,400},{500,600}};
DWORD g_create_position_canada[4][2]={{0,0},{1,2},{3,4},{5,6}};
long g_start_map[4]{};
int main() {
    for (unsigned empire=0;empire<256;++empire) {
        auto x=empire>=1 && empire<=3 ? g_create_position[empire][0] : 0;
        auto y=empire>=1 && empire<=3 ? g_create_position[empire][1] : 0;
        if (CREATE_START_X(empire)!=x || CREATE_START_Y(empire)!=y) return 1;
    }
}
'''.replace('HEADER',header)
(OUT/'start_positions.cpp').write_text(source,encoding='utf-8')

# Exercise production mixed boolean expressions over all input combinations.
# These checks detect operator loss even when the altered expression compiles.
battle=(ROOT/'m2dev-server-src/src/game/char_battle.cpp').read_text(encoding='utf-8')
damage=function(battle,'void CHARACTER::SendDamagePacket(')
condition=damage[damage.index('if (')+4:damage.index('\n\t{',damage.index('if ('))].strip()
if not condition.endswith(')'): raise RuntimeError('Unexpected damage guard')
condition=condition[:-1]
condition=condition.replace('pAttacker->IsPC()','attackerPC').replace('pAttacker->GetTarget() == this','targetMatch').replace('IsPC()','victimPC')
item=(ROOT/'m2dev-server-src/src/game/char_item.cpp').read_text(encoding='utf-8')
match=re.search(r'if \(([^\n]*canUnequip[^\n]*canEquip[^\n]*)\)',item)
if not match: raise RuntimeError('Missing production equipment guard')
equipment=match[1]
source=r'''
#include <cstdio>
bool damage(bool victimPC,bool attackerPC,bool targetMatch) { return DAMAGE; }
bool reject(bool canUnequip,bool canEquip) { return EQUIPMENT; }
int main() {
    for (bool victim : {false,true}) for (bool attacker : {false,true})
        for (bool target : {false,true})
            if (damage(victim,attacker,target)!=(victim || (attacker && target))) return 1;
    for (bool unequip : {false,true}) for (bool equip : {false,true})
        if (reject(unequip,equip)!=(!unequip || !equip)) return 2;
}
'''.replace('#include <cstdio>','#include <cstdio>\n#include <initializer_list>').replace('DAMAGE',condition).replace('EQUIPMENT',equipment)
(OUT/'boolean_paths.cpp').write_text(source,encoding='utf-8')

equip=function(item,'bool CHARACTER::CanEquipNow(')
gate=equip[equip.index('{')+1:equip.index('const TItemTable*')]
source=r'''
#include <cstdint>
#define LC_TEXT(x) x
constexpr int CHAT_TYPE_INFO=1;
template<class... T> void ChatPacket(T...) {}
struct Item { uint32_t vnum; uint32_t GetVnum() const { return vnum; } };
bool allowed(const Item* item) { GATE return true; }
int main() {
    for (uint32_t vnum=71060;vnum<71085;++vnum) {
        Item item{vnum};
        if (allowed(&item)!=(vnum<71069 || vnum>71074)) return 1;
        if (item.vnum!=vnum) return 2;
    }
}
'''.replace('GATE',gate)
(OUT/'retired_items.cpp').write_text(source,encoding='utf-8')
