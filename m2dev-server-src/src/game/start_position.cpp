#include "stdafx.h"
#include "start_position.h"
#include "common/world_hub.h"


char g_nation_name[4][32] =
{
	"",
	"신수국",
	"천조국",
	"진노국",
};

//	LC_TEXT("신수국")
//	LC_TEXT("천조국")
//	LC_TEXT("진노국")

long g_start_map[4] =
{
	0,	// reserved
	WorldHub::MapIndex,	// K32: every kingdom starts in Yeşim Kapı
	WorldHub::MapIndex,
	WorldHub::MapIndex
};

DWORD g_start_position[4][2] =
{
	{ 0, 0 },	// reserved
	{ WorldHub::StartX, WorldHub::StartY },	// K32: one city for every kingdom
	{ WorldHub::StartX, WorldHub::StartY },
	{ WorldHub::StartX, WorldHub::StartY }
};


DWORD arena_return_position[4][2] =
{
	{ 0, 0 },	// reserved
	{ WorldHub::StartX, WorldHub::StartY },	// K32: one city for every kingdom
	{ WorldHub::StartX, WorldHub::StartY },
	{ WorldHub::StartX, WorldHub::StartY }
};


DWORD g_create_position[4][2] =
{
	{ 0, 0 },	// reserved
	{ WorldHub::StartX, WorldHub::StartY },	// K32: one city for every kingdom
	{ WorldHub::StartX, WorldHub::StartY },
	{ WorldHub::StartX, WorldHub::StartY }
};

DWORD g_create_position_canada[4][2] =
{
	{ 0, 0 },	// reserved
	{ WorldHub::StartX, WorldHub::StartY },	// K32: one city for every kingdom
	{ WorldHub::StartX, WorldHub::StartY },
	{ WorldHub::StartX, WorldHub::StartY }
};

