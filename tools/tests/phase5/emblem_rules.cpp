#include <cstdlib>
#include "../../../m2dev-server-src/src/game/emblem_build_rules.h"
#include "../../../m2dev-server-src/src/game/emblem_catalog_generated.h"
void check(bool ok) { if (!ok) std::abort(); }
int main()
{
#ifdef ENABLE_EMBLEM_V2
    using namespace emblem;
    BuildRules rules;
    check(rules.Validate(0,1,{}).error == Error::InvalidCatalog);
    std::vector<Definition> catalog(CatalogDefinitions.begin(), CatalogDefinitions.end());
    check(rules.ReplaceCatalog(catalog));
    auto result = rules.Validate(0,1,{51001,51002,51003,51004,51005,51006});
    check(result.error == Error::None && result.coreId == 51001 && result.resonance3 == 1 && result.resonance6 == 1);
    result = rules.Validate(0,1,{51001,51002,51003,51008,51009,51010});
    check(result.error == Error::None && result.resonance3 == 3 && result.resonance6 == 0);
    result = rules.Validate(0,1,{51001,51002,51003,51007,51008,51009});
    check(result.error == Error::MultipleCores && result.offendingSlot == 3 && result.coreId == 0 && result.resonance3 == 0);
    check(rules.Validate(0,1,{51001,51001}).error == Error::DuplicateSeal);
    check(rules.Validate(0,1,{51013}).error == Error::WrongClass);
    check(rules.Validate(1,1,{51001}).error == Error::WrongClass);
    check(rules.Validate(0,0,{}).error == Error::WrongClass);
    check(rules.Validate(0,1,{0xffffffffu}).error == Error::UnknownSeal);
    check(rules.Validate(0,1,{}).error == Error::None);
    for (unsigned count = 0; count <= 6; ++count)
    {
        std::array<uint32_t,6> slots{};
        for (unsigned i = 0; i < count; ++i) slots[i] = 51001+i;
        result = rules.Validate(0,1,slots);
        check(result.resonance3 == (count >= 3 ? 1 : 0));
        check(result.resonance6 == (count == 6 ? 1 : 0));
    }
    auto broken = catalog; broken[1].id = broken[0].id;
    check(!rules.ReplaceCatalog(broken));
    broken = catalog; broken[1].role = Role::Core;
    check(!rules.ReplaceCatalog(broken));
    broken = catalog; broken[1].skillGroup = 2;
    check(!rules.ReplaceCatalog(broken));
    broken = catalog; broken.pop_back();
    check(!rules.ReplaceCatalog(broken));
    broken = catalog; broken[0].school = 16;
    check(!rules.ReplaceCatalog(broken));
    broken = catalog; broken[0].role = static_cast<Role>(255);
    check(!rules.ReplaceCatalog(broken));
    check(!rules.ReplaceCatalog({}));
    check(rules.Validate(0,1,{51001}).error == Error::None); // Invalid reload preserved old catalog.
#endif
}
