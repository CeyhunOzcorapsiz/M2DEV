#pragma once
#include <cstdint>
namespace inventory_layout {
constexpr uint16_t Columns=5,Rows=9,PageSize=Columns*Rows;
#ifdef ENABLE_INVENTORY_OVERHAUL
constexpr uint16_t PageCount=4;
using GridCell=uint16_t;
#else
constexpr uint16_t PageCount=2;
using GridCell=uint8_t;
#endif
constexpr uint16_t Capacity=PageSize*PageCount;
constexpr uint16_t QuickslotDelete=static_cast<GridCell>(-1);
constexpr bool Fits(uint16_t cell,uint8_t size) {
    return size && size<=Rows && cell<Capacity &&
        (cell%PageSize)/Columns+size<=Rows;
}
}
