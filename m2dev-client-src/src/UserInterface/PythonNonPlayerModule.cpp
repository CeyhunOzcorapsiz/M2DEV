#include "StdAfx.h"
#include "PythonNonPlayer.h"

#include "InstanceBase.h"
#include "PythonCharacterManager.h"

PyObject * nonplayerGetEventType(PyObject * poSelf, PyObject * poArgs)
{
	int iVirtualNumber;
	if (!PyTuple_GetInteger(poArgs, 0, &iVirtualNumber))
		return Py_BuildException();

	BYTE iType = CPythonNonPlayer::Instance().GetEventType(iVirtualNumber);

	return Py_BuildValue("i", iType);
}

PyObject * nonplayerGetEventTypeByVID(PyObject * poSelf, PyObject * poArgs)
{
	int iVirtualID;
	if (!PyTuple_GetInteger(poArgs, 0, &iVirtualID))
		return Py_BuildException();

	BYTE iType = CPythonNonPlayer::Instance().GetEventTypeByVID(iVirtualID);

	return Py_BuildValue("i", iType);
}

PyObject * nonplayerGetLevelByVID(PyObject * poSelf, PyObject * poArgs)
{
	int iVirtualID;
	if (!PyTuple_GetInteger(poArgs, 0, &iVirtualID))
		return Py_BuildException();

	CInstanceBase * pInstance = CPythonCharacterManager::Instance().GetInstancePtr(iVirtualID);

	if (!pInstance)
		return Py_BuildValue("i", -1);

	const CPythonNonPlayer::TMobTable * pMobTable = CPythonNonPlayer::Instance().GetTable(pInstance->GetVirtualNumber());

	if (!pMobTable)
		return Py_BuildValue("i", -1);

	float fAverageLevel = pMobTable->bLevel;//(float(pMobTable->abLevelRange[0]) + float(pMobTable->abLevelRange[1])) / 2.0f;
	fAverageLevel = floor(fAverageLevel + 0.5f);
	return Py_BuildValue("i", int(fAverageLevel));
}

PyObject * nonplayerGetGradeByVID(PyObject * poSelf, PyObject * poArgs)
{
	int iVirtualID;
	if (!PyTuple_GetInteger(poArgs, 0, &iVirtualID))
		return Py_BuildException();

	CInstanceBase * pInstance = CPythonCharacterManager::Instance().GetInstancePtr(iVirtualID);

	if (!pInstance)
		return Py_BuildValue("i", -1);

	const CPythonNonPlayer::TMobTable * pMobTable = CPythonNonPlayer::Instance().GetTable(pInstance->GetVirtualNumber());

	if (!pMobTable)
		return Py_BuildValue("i", -1);

	return Py_BuildValue("i", pMobTable->bRank);
}


PyObject * nonplayerGetMonsterName(PyObject * poSelf, PyObject * poArgs)
{
	int iVNum;
	if (!PyTuple_GetInteger(poArgs, 0, &iVNum))
		return Py_BuildException();

	CPythonNonPlayer& rkNonPlayer=CPythonNonPlayer::Instance();
	return Py_BuildValue("s", rkNonPlayer.GetMonsterName(iVNum));
}

PyObject * nonplayerGetVnumByVID(PyObject * poSelf, PyObject * poArgs)
{
	int iVirtualID;
	if (!PyTuple_GetInteger(poArgs, 0, &iVirtualID))
		return Py_BuildException();

	CInstanceBase * pInstance = CPythonCharacterManager::Instance().GetInstancePtr(iVirtualID);
	if (!pInstance)
		return Py_BuildValue("i", 0);

	return Py_BuildValue("i", (int)pInstance->GetVirtualNumber());
}

PyObject * nonplayerGetMobTable(PyObject * poSelf, PyObject * poArgs)
{
	int iVnum;
	if (!PyTuple_GetInteger(poArgs, 0, &iVnum))
		return Py_BuildException();

	const CPythonNonPlayer::TMobTable * pTable = CPythonNonPlayer::Instance().GetTable(iVnum);
	if (!pTable)
		return Py_BuildNone();

	PyObject* poResists = PyTuple_New(11);
	for (int i = 0; i < 11; ++i)
		PyTuple_SetItem(poResists, i, Py_BuildValue("i", (int)pTable->cResists[i]));

	PyObject* poEnchants = PyTuple_New(6);
	for (int i = 0; i < 6; ++i)
		PyTuple_SetItem(poEnchants, i, Py_BuildValue("i", (int)pTable->cEnchants[i]));

	return Py_BuildValue("{s:i,s:s,s:i,s:i,s:i,s:i,s:i,s:i,s:i,s:i,s:i,s:i,s:i,s:O,s:O,s:i}",
		"vnum", (int)pTable->dwVnum,
		"name", pTable->szLocaleName,
		"level", (int)pTable->bLevel,
		"rank", (int)pTable->bRank,
		"type", (int)pTable->bType,
		"battle_type", (int)pTable->bBattleType,
		"max_hp", (int)pTable->dwMaxHP,
		"exp", (int)pTable->dwExp,
		"gold_min", (int)pTable->dwGoldMin,
		"gold_max", (int)pTable->dwGoldMax,
		"def", (int)pTable->wDef,
		"race_flag", (int)pTable->dwRaceFlag,
		"immune_flag", (int)pTable->dwImmuneFlag,
		"resists", poResists,
		"enchants", poEnchants,
		"drop_vnum", (int)pTable->dwDropItemVnum
	);
}

PyObject * nonplayerLoadNonPlayerData(PyObject * poSelf, PyObject * poArgs)
{
	char * szFileName;
	if(!PyTuple_GetString(poArgs, 0, &szFileName))
		return Py_BuildException();

	CPythonNonPlayer::Instance().LoadNonPlayerData(szFileName);
	return Py_BuildNone();
}

void initNonPlayer()
{
	static PyMethodDef s_methods[] =
	{
		{ "GetEventType",				nonplayerGetEventType,				METH_VARARGS },
		{ "GetEventTypeByVID",			nonplayerGetEventTypeByVID,			METH_VARARGS },
		{ "GetLevelByVID",				nonplayerGetLevelByVID,				METH_VARARGS },
		{ "GetGradeByVID",				nonplayerGetGradeByVID,				METH_VARARGS },
		{ "GetMonsterName",				nonplayerGetMonsterName,			METH_VARARGS },
		{ "GetVnumByVID",				nonplayerGetVnumByVID,				METH_VARARGS },
		{ "GetMobTable",				nonplayerGetMobTable,				METH_VARARGS },

		{ "LoadNonPlayerData",			nonplayerLoadNonPlayerData,			METH_VARARGS },

		{ NULL,							NULL,								NULL		 },
	};

	PyObject * poModule = Py_InitModule("nonplayer", s_methods);

	PyModule_AddIntConstant(poModule, "ON_CLICK_EVENT_NONE",		CPythonNonPlayer::ON_CLICK_EVENT_NONE);
	PyModule_AddIntConstant(poModule, "ON_CLICK_EVENT_BATTLE",		CPythonNonPlayer::ON_CLICK_EVENT_BATTLE);
	PyModule_AddIntConstant(poModule, "ON_CLICK_EVENT_SHOP",		CPythonNonPlayer::ON_CLICK_EVENT_SHOP);
	PyModule_AddIntConstant(poModule, "ON_CLICK_EVENT_TALK",		CPythonNonPlayer::ON_CLICK_EVENT_TALK);
	PyModule_AddIntConstant(poModule, "ON_CLICK_EVENT_VEHICLE",		CPythonNonPlayer::ON_CLICK_EVENT_VEHICLE);

	PyModule_AddIntConstant(poModule, "PAWN", 0);
	PyModule_AddIntConstant(poModule, "S_PAWN", 1);
	PyModule_AddIntConstant(poModule, "KNIGHT", 2);
	PyModule_AddIntConstant(poModule, "S_KNIGHT", 3);
	PyModule_AddIntConstant(poModule, "BOSS", 4);
	PyModule_AddIntConstant(poModule, "KING", 5);

	PyModule_AddIntConstant(poModule, "RACE_FLAG_ANIMAL",			(1 << 0));
	PyModule_AddIntConstant(poModule, "RACE_FLAG_UNDEAD",			(1 << 1));
	PyModule_AddIntConstant(poModule, "RACE_FLAG_DEVIL",			(1 << 2));
	PyModule_AddIntConstant(poModule, "RACE_FLAG_HUMAN",			(1 << 3));
	PyModule_AddIntConstant(poModule, "RACE_FLAG_ORC",				(1 << 4));
	PyModule_AddIntConstant(poModule, "RACE_FLAG_MILGYO",			(1 << 5));
	PyModule_AddIntConstant(poModule, "RACE_FLAG_INSECT",			(1 << 6));
	PyModule_AddIntConstant(poModule, "RACE_FLAG_FIRE",				(1 << 7));
	PyModule_AddIntConstant(poModule, "RACE_FLAG_ICE",				(1 << 8));
	PyModule_AddIntConstant(poModule, "RACE_FLAG_DESERT",			(1 << 9));
	PyModule_AddIntConstant(poModule, "RACE_FLAG_TREE",				(1 << 10));
	PyModule_AddIntConstant(poModule, "RACE_FLAG_ATT_ELEC",			(1 << 11));
	PyModule_AddIntConstant(poModule, "RACE_FLAG_ATT_FIRE",			(1 << 12));
	PyModule_AddIntConstant(poModule, "RACE_FLAG_ATT_ICE",			(1 << 13));
	PyModule_AddIntConstant(poModule, "RACE_FLAG_ATT_WIND",			(1 << 14));
	PyModule_AddIntConstant(poModule, "RACE_FLAG_ATT_EARTH",		(1 << 15));
	PyModule_AddIntConstant(poModule, "RACE_FLAG_ATT_DARK",			(1 << 16));
}