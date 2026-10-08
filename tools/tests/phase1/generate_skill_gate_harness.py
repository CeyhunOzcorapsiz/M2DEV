"""Compile production UseSkill, CanUseSkill, cooldown and Arts preflight with fake engine services."""
from pathlib import Path
import re
import sys
ROOT = Path(__file__).resolve().parents[3]
skill = (ROOT/'m2dev-server-src/src/game/char_skill.cpp').read_text(encoding='utf-8')
arts = (ROOT/'m2dev-server-src/src/game/alternative_arts.cpp').read_text(encoding='utf-8')
def block(src, marker):
    start=src.index(marker); end=src.index('{',start)+1; depth=1
    while depth:
        depth += (src[end]=='{')-(src[end]=='}'); end+=1
    return src[start:end]
methods=[block(skill,'bool CHARACTER::UseSkill('),block(skill,'bool CHARACTER::CanUseSkill('),
         block(skill,'bool TSkillUseInfo::UseSkill('),block(skill,'bool TSkillUseInfo::HitOnce('),
         block(skill,'bool CHARACTER::CheckSkillHitCount(')]
art_methods=[block(arts,'bool CAlternativeArtsManager::'+n+'(') for n in ('IsArtSkill','ValidateSkillUse','GetFlickerLanding')]
names=set(re.findall(r'\b(?:SKILL_[A-Z0-9_]+|AFF_[A-Z0-9_]+|AFFECT_[A-Z0-9_]+)\b','\n'.join(methods)))
names.discard('SKILL_GRAND_MASTER')
flags={'SKILL_FLAG_USE_HP_AS_COST':1,'SKILL_FLAG_SELFONLY':2,'SKILL_FLAG_ATTACK':4,'SKILL_FLAG_TOGGLE':8}
constants={name:flags.get(name,10000+i) for i,name in enumerate(sorted(names))}
constants.update({'SKILL_TYPE_HORSE':5,'SKILL_GROUP_MAX_NUM':2,'SKILL_COMBO':122})
defines='\n'.join(f'constexpr int {n}={v};' for n,v in constants.items())
prefix=r'''
#include <cstdint>
#include <cmath>
#include <limits>
#include <map>
#include <cstdlib>
#include <iostream>
using DWORD=uint32_t; using VID=uint32_t; using BYTE=uint8_t;
#define IS_SET(v,f) ((v)&(f))
#define LC_TEXT(v) (v)
#define M_PI 3.14159265358979323846
constexpr int JOB_MAX_NUM=4,JOB_WARRIOR=0,JOB_ASSASSIN=1,JOB_SURA=2,JOB_SHAMAN=3;
constexpr int BATTLE_NONE=0,SKILL_GRAND_MASTER=3,ITEM_ROD=1,ITEM_PICK=2,WEAR_WEAPON=0;
constexpr int POINT_HP=1,POINT_SP=2,CHAT_TYPE_INFO=1,CHAT_TYPE_COMMAND=2,CHAT_TYPE_NOTICE=3;
bool test_server=false,g_bSkillDisable=false; uint32_t now=1000;
uint32_t get_dword_time(){return now;}
void sys_log(int,const char*,...){} template<class T> T* get_pointer(T* p){return p;}
namespace quest { struct CQuestManager { static CQuestManager& instance(){static CQuestManager q;return q;} int GetEventFlag(const char*){return 0;} }; }
template<class T> void event_cancel(T* p){*p=nullptr;}
struct Poly { double value=0; void SetVar(const char*,double){} double Eval(){return value;} };
struct CSkillProto {
    DWORD dwVnum=0,dwType=1,dwFlag=4,dwAffectFlag=0,dwTargetRange=500;
    int bMaxLevel=40,lMaxHit=1; const char* szName="fixture";
    Poly kSplashAroundDamageAdjustPoly,kCooldownPoly{5},kSPCostPoly{10},kGrandMasterAddSPCostPoly{10};
    void SetPointVar(const char*,double){} void SetSPCostVar(const char*,double){}
    bool IsChargeSkill(){return false;}
};
struct CSkillManager { CSkillProto proto; bool present=true;
    static CSkillManager& instance(){static CSkillManager m;return m;}
    CSkillProto* Get(DWORD id){proto.dwVnum=id;return present?&proto:nullptr;}
};
struct TSkillUseInfo {
    bool isGrandMaster=false,bUsed=false; DWORD dwNextSkillUsableTime=0,dwVID=0;
    int iRange=0,iMaxHitCount=0,iHitCount=0,iSplashCount=0;
    std::map<int,int> TargetVIDMap;
    bool UseSkill(bool,DWORD,DWORD,int,int,int=0); bool HitOnce(DWORD);
    void SetMainTargetVID(DWORD v){dwVID=v;}
};
struct Item { int type=0; int GetType(){return type;} };
struct CHARACTER {
    int job=1,group=1,sp=100,hp=100,level=1,map=1,x=0,y=0,computes=0;
    bool riding=false,observer=false,movable=true,poly=false,dead=false,attackable=true,sectree=true;
    bool m_bDisableCooltime=false; BYTE m_bComboIndex=0; void* m_pkTimedEvent=nullptr;
    DWORD m_dwLastSkillTime=0; Item weapon; bool has_weapon=false;
    std::map<int,TSkillUseInfo> m_SkillUseInfo;
    bool UseSkill(DWORD,CHARACTER*,bool=false); bool CanUseSkill(DWORD)const;
    bool CheckSkillHitCount(BYTE,VID);
    bool IsPC()const{return true;} int GetJob()const{return job;} int GetSkillGroup()const{return group;}
    bool IsObserverMode(){return observer;} bool CanMove(){return movable&&!dead;}
    bool IsPolymorphed(){return poly;} bool CanUseHorseSkill(){return false;} bool IsRiding()const{return riding;}
    int GetMountVnum()const{return 0;} int GetSkillLevel(DWORD){return level;} int GetHorseLevel(){return 1;}
    int GetSkillMasterType(DWORD){return 0;} int GetSkillPower(DWORD){return 100;}
    Item* GetWear(int){return has_weapon?&weapon:nullptr;} bool IsAffectFlag(int){return false;}
    bool RemoveAffect(int){return false;} void ComputeSkill(DWORD,CHARACTER*){++computes;}
    const char* GetName(){return "fixture";} template<class...T> void ChatPacket(T...){}
    int GetSP(){return sp;} int GetMaxSP(){return 100;} int GetHP(){return hp;} int GetMaxHP(){return 100;}
    void PointChange(int p,int delta){(p==POINT_HP?hp:sp)+=delta;}
    int ComputeCooltime(int t){return t;} void ResetChainLightningIndex(){} void AddChainLightningExcept(CHARACTER*){}
    void UpdateLastCombatTime(){} void EnterCombat(){}
    DWORD GetPlayerID(){return 1;} DWORD GetVID(){return 2;}
    int GetMapIndex(){return map;} void* GetSectree(){return sectree?this:nullptr;}
    int GetX(){return x;} int GetY(){return y;} float GetRotation(){return 0;}
};
using LPCHARACTER=CHARACTER*;
bool battle_is_attackable(CHARACTER* ch,CHARACTER* v){return ch->attackable&&v->attackable&&!v->dead;}
struct SECTREE_MANAGER { bool movable=true; static SECTREE_MANAGER& instance(){static SECTREE_MANAGER m;return m;} bool IsMovablePosition(int,int,int){return movable;} };
struct CAlternativeArtsManager {
    std::map<DWORD,int> m_player_states{{1,1}}; int charges=6,effects=0; bool cyclone=false;
    static CAlternativeArtsManager& instance(){static CAlternativeArtsManager m;return m;}
    bool IsArtSkill(LPCHARACTER,uint32_t)const; bool ValidateSkillUse(LPCHARACTER,uint32_t,LPCHARACTER,uint32_t);
    bool GetFlickerLanding(LPCHARACTER,LPCHARACTER,int&,int&)const;
    int GetFlickerCharges(LPCHARACTER){return charges;} bool IsCycloneActive(LPCHARACTER){return cyclone;}
    void SetCycloneActive(LPCHARACTER,bool value){cyclone=value;}
    bool OnSkillUse(LPCHARACTER ch,DWORD id,LPCHARACTER){if(!IsArtSkill(ch,id))return false;++effects;if(id==2)cyclone=true;return id==2||id==32||id==33;}
};
void Require(bool ok){if(!ok){std::cerr<<"production skill gate regression failed\n";std::exit(1);}}
'''
suffix=r'''
int main(){
    auto& manager=CAlternativeArtsManager::instance(); auto& skills=CSkillManager::instance();
    CHARACTER ch,victim; victim.x=300;
    auto rejected=[&](){auto effects=manager.effects;auto sp=ch.sp,hp=ch.hp;Require(!ch.UseSkill(32,&victim));Require(manager.effects==effects&&ch.sp==sp&&ch.hp==hp);};
    ch.group=2;rejected();ch.group=1;
    ch.level=0;rejected();ch.level=1;
    ch.poly=true;rejected();ch.poly=false;
    ch.riding=true;rejected();ch.riding=false;
    ch.has_weapon=true;ch.weapon.type=ITEM_PICK;rejected();ch.has_weapon=false;
    ch.observer=true;rejected();ch.observer=false;
    ch.sp=0;rejected();ch.sp=100;
    skills.present=false;rejected();skills.present=true;
    skills.proto.kSPCostPoly.value=-10;rejected();skills.proto.kSPCostPoly.value=10;
    skills.proto.kCooldownPoly.value=-1;rejected();skills.proto.kCooldownPoly.value=5;
    for(double bad : {std::numeric_limits<double>::quiet_NaN(), std::numeric_limits<double>::infinity(), 1e20}) {
        skills.proto.kSPCostPoly.value=bad;rejected();skills.proto.kSPCostPoly.value=10;
        skills.proto.kCooldownPoly.value=bad;rejected();skills.proto.kCooldownPoly.value=5;
    }
#ifdef ENABLE_ALTERNATIVE_ARTS
    manager.charges=0;rejected();manager.charges=6;
    Require(!ch.UseSkill(32,nullptr));Require(!ch.UseSkill(32,&ch));
    victim.sectree=false;rejected();victim.sectree=true;
    victim.map=2;rejected();victim.map=1;
    victim.dead=true;rejected();victim.dead=false;
    victim.x=2001;rejected();victim.x=300;
    victim.attackable=false;rejected();victim.attackable=true;
    SECTREE_MANAGER::instance().movable=false;rejected();SECTREE_MANAGER::instance().movable=true;
    manager.m_player_states.clear();rejected();manager.m_player_states[1]=1;
#endif
    Require(ch.UseSkill(32,&victim));Require(ch.sp==90);
    auto effects=manager.effects;rejected();Require(manager.effects==effects);
    now+=5000;Require(ch.UseSkill(32,&victim));Require(ch.sp==80);
    CHARACTER hpCaster;skills.proto.dwFlag=SKILL_FLAG_ATTACK|SKILL_FLAG_USE_HP_AS_COST;
    Require(hpCaster.UseSkill(32,&victim));Require(hpCaster.hp==90&&hpCaster.sp==100);
    Require(!hpCaster.UseSkill(32,&victim));Require(hpCaster.hp==90);
    skills.proto.dwFlag=SKILL_FLAG_ATTACK;
#ifdef ENABLE_ALTERNATIVE_ARTS
    Require(manager.effects==3);
    Require(!ch.CheckSkillHitCount(32,victim.GetVID()));Require(!ch.m_SkillUseInfo[32].HitOnce(32));
    Require(!hpCaster.CheckSkillHitCount(32,99));
    for(auto entry : {std::pair<int,int>{0,18},{2,61},{3,93},{3,106}}) {
        CHARACTER caster;caster.job=entry.first;caster.group=(entry.second==18||entry.second==106)?2:1;
        victim.x=550;Require(!caster.UseSkill(entry.second,&victim));Require(caster.sp==100);
        victim.x=300;Require(caster.UseSkill(entry.second,&victim));Require(caster.sp==90);Require(caster.m_SkillUseInfo[entry.second].iHitCount==1);
        Require(!caster.UseSkill(entry.second,&victim));Require(caster.sp==90);
    }
    CHARACTER warrior;warrior.job=0;
    Require(warrior.UseSkill(2,nullptr));Require(manager.cyclone&&warrior.sp==90);
    Require(!warrior.CheckSkillHitCount(2,victim.GetVID()));
    warrior.sp=0;Require(warrior.UseSkill(2,nullptr));Require(!manager.cyclone&&warrior.sp==0);
#else
    Require(manager.effects==0);Require(ch.CheckSkillHitCount(32,victim.GetVID()));Require(ch.m_SkillUseInfo[32].HitOnce(32));
#endif
    std::cout<<"actual UseSkill gates, SP/HP payment, cooldown, group and Arts preflight passed\n";
}
'''
Path(sys.argv[1]).write_text(prefix+defines+'\n'+'\n'.join(art_methods+methods)+suffix,encoding='utf-8')
