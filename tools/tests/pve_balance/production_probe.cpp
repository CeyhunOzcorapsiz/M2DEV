#include "common/dungeon_flow.h"
#include "common/seal_drops.h"
#include "common/memories.h"
#include <cstdlib>
#include <iostream>
#include <climits>
static void require(bool value){if(!value){std::cerr<<"Production balance invariant failed\n";std::exit(1);}}
int main(){
    using namespace DungeonFlow;
    require(ScaleDamage(0,25000)==0 && ScaleDamage(-1,25000)==-1);
    require(ScaleDamage(INT_MAX,25000)==INT_MAX && ScaleDamage(1,1667)==1);
    for(unsigned i=1;i<=3;++i){
        require(MonsterDamageBps[i]>0 && MonsterTakenBps[i]>0);
        require(ScaleDamage(2000,MonsterDamageBps[i])==2000LL*MonsterDamageBps[i]/10000);
    }
    require(SealDrops::Classify(false,0,-16)==SealDrops::Ignore);
    require(SealDrops::Classify(false,0,-15)==SealDrops::Monster);
    require(SealDrops::Classify(false,0,30)==SealDrops::Monster);
    require(SealDrops::Classify(false,0,31)==SealDrops::Ignore);
    require(SealDrops::Classify(true,5,99)==SealDrops::Stone);
    for(unsigned job=0;job<4;++job)for(unsigned group=1;group<=2;++group){
        require(SealDrops::CanRollSeal(job,group));
        for(unsigned roll=0;roll<60;++roll){
            auto id=SealDrops::SealFor(job,group,roll,roll);
            require((id-SealDrops::SealBase)/40==job);
            require(((id-SealDrops::SealBase)%40)/20+1==group);
        }
    }
    for(unsigned memory=0;memory<Memory::Count;++memory){
        auto tiers=Memory::WithTier(0,memory,2);
        require(Memory::TierOf(tiers,memory)==2);
        require(Memory::WithTier(tiers,memory,1)==tiers);
    }
    std::cout<<"{\"damage\":[";
    for(unsigned i=0;i<4;++i)std::cout<<(i?",":"")<<MonsterDamageBps[i];
    std::cout<<"],\"taken\":[";
    for(unsigned i=0;i<4;++i)std::cout<<(i?",":"")<<MonsterTakenBps[i];
    std::cout<<"],\"drops\":[";
    for(unsigned i=0;i<5;++i){const auto& r=SealDrops::Table[i];if(i)std::cout<<",";
        std::cout<<"["<<r.dust<<","<<r.draft<<","<<r.seal<<","<<r.oath<<","<<r.heavyOath<<","<<r.ink<<","<<r.companion<<","<<r.inscription<<","<<unsigned(r.dustMin)<<","<<unsigned(r.dustMax)<<"]";}
    std::cout<<"]}";
}
