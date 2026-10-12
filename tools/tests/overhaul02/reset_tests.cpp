#include "EterLib/WindowResize.h"
#include <cassert>
#include <cstdlib>
#include <initializer_list>
#define CHECK(value) do { if (!(value)) std::abort(); } while (false)

struct Parameters
{
    bool Windowed = true;
    uint32_t BackBufferWidth = 800, BackBufferHeight = 600, BackBufferCount = 2;
    uint32_t format = 21, swap = 1;
};

int main()
{
    using namespace window_resize;
    for (Size invalid : {Size{0,600}, Size{800,0}, Size{16385,600}, Size{800,16385}})
    {
        Parameters committed;
        CHECK(Apply(committed, invalid, [](Parameters&) { std::abort(); return false; }) == Result::Rejected);
    }
    Parameters committed;
    CHECK(Apply(committed, {800,600}, [](Parameters&) { std::abort(); return false; }) == Result::Applied);
    CHECK(Apply(committed, {1200,900}, [](Parameters& input) {
        CHECK(input.BackBufferWidth == 1200 && input.BackBufferHeight == 900);
        input.BackBufferWidth = input.BackBufferHeight = input.BackBufferCount = 0;
        input.format = 0; // Simulate the documented ResetEx input mutation.
        return true;
    }) == Result::Applied);
    CHECK(committed.BackBufferWidth == 1200 && committed.BackBufferHeight == 900 &&
        committed.BackBufferCount == 2 && committed.format == 21);
    for (bool rollbackSuccess : {false,true})
    {
        int calls = 0;
        CHECK(Apply(committed, {1400,1000}, [&](Parameters& input) {
            ++calls;
            if (calls == 1) {
                CHECK(input.BackBufferWidth == 1400); input = {}; return false;
            }
            CHECK(input.BackBufferWidth == 1200 && input.BackBufferHeight == 900 &&
                input.BackBufferCount == 2 && input.format == 21);
            input = {}; return rollbackSuccess;
        }) == (rollbackSuccess ? Result::RolledBack : Result::Fatal));
        CHECK(calls == 2 && committed.BackBufferWidth == 1200 && committed.BackBufferHeight == 900);
    }
    committed.Windowed = false;
    CHECK(Apply(committed, {1000,700}, [](Parameters&) { std::abort(); return false; }) == Result::Rejected);
    Pending pending;
    for (uint32_t i=1;i<=1000;++i) pending.Queue({800+i,600+i});
    pending.Queue({0,0});
    Size size;
    CHECK(pending.Take(size) && size.width == 1800 && size.height == 1600);
    CHECK(!pending.Take(size));
}
