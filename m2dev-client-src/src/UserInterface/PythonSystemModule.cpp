#include "StdAfx.h"
#include "PythonSystem.h"

PyObject * systemGetWidth(PyObject* poSelf, PyObject* poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().GetWidth());
}

PyObject * systemGetHeight(PyObject* poSelf, PyObject* poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().GetHeight());
}

PyObject * systemSetInterfaceHandler(PyObject* poSelf, PyObject* poArgs)
{
	PyObject* poHandler;
	if (!PyTuple_GetObject(poArgs, 0, &poHandler))
		return Py_BuildException();

	CPythonSystem::Instance().SetInterfaceHandler(poHandler);
	return Py_BuildNone();
}

PyObject * systemDestroyInterfaceHandler(PyObject* poSelf, PyObject* poArgs)
{
	CPythonSystem::Instance().DestroyInterfaceHandler();
	return Py_BuildNone();
}

PyObject * systemReserveResource(PyObject* poSelf, PyObject* poArgs)
{
	std::set<std::string> ResourceSet;
	CResourceManager::Instance().PushBackgroundLoadingSet(ResourceSet);
	return Py_BuildNone();
}

PyObject * systemisInterfaceConfig(PyObject* poSelf, PyObject* poArgs)
{
	int isInterfaceConfig = CPythonSystem::Instance().isInterfaceConfig();
	return Py_BuildValue("i", isInterfaceConfig);
}

PyObject * systemSaveWindowStatus(PyObject* poSelf, PyObject* poArgs)
{
	int iIndex;
	if (!PyTuple_GetInteger(poArgs, 0, &iIndex))
		return Py_BuildException();

	int iVisible;
	if (!PyTuple_GetInteger(poArgs, 1, &iVisible))
		return Py_BuildException();

	int iMinimized;
	if (!PyTuple_GetInteger(poArgs, 2, &iMinimized))
		return Py_BuildException();

	int ix;
	if (!PyTuple_GetInteger(poArgs, 3, &ix))
		return Py_BuildException();

	int iy;
	if (!PyTuple_GetInteger(poArgs, 4, &iy))
		return Py_BuildException();

	int iHeight;
	if (!PyTuple_GetInteger(poArgs, 5, &iHeight))
		return Py_BuildException();

	CPythonSystem::Instance().SaveWindowStatus(iIndex, iVisible, iMinimized, ix, iy, iHeight);
	return Py_BuildNone();
}

PyObject * systemGetWindowStatus(PyObject* poSelf, PyObject* poArgs)
{
	int iIndex;
	if (!PyTuple_GetInteger(poArgs, 0, &iIndex))
		return Py_BuildException();

	const CPythonSystem::TWindowStatus & c_rWindowStatus = CPythonSystem::Instance().GetWindowStatusReference(iIndex);
	return Py_BuildValue("iiiii", c_rWindowStatus.isVisible,
								  c_rWindowStatus.isMinimized,
								  c_rWindowStatus.ixPosition,
								  c_rWindowStatus.iyPosition,
								  c_rWindowStatus.iHeight);
}

PyObject * systemGetConfig(PyObject * poSelf, PyObject * poArgs)
{
	CPythonSystem::TConfig *tmp = CPythonSystem::Instance().GetConfig();

	int iRes = CPythonSystem::Instance().GetResolutionIndex(tmp->width, tmp->height, tmp->bpp);
	int iFrequency = CPythonSystem::Instance().GetFrequencyIndex(iRes, tmp->frequency);

	return Py_BuildValue("iiiiiiii",  iRes,
									  iFrequency,
									  tmp->is_software_cursor,
									  tmp->is_object_culling,
									  tmp->music_volume,
									  tmp->voice_volume,
									  tmp->gamma,
									  tmp->iDistance);
}

PyObject * systemSetSaveID(PyObject * poSelf, PyObject * poArgs)
{
	int iValue;
	if (!PyTuple_GetInteger(poArgs, 0, &iValue))
		return Py_BuildException();

	char * szSaveID;
	if (!PyTuple_GetString(poArgs, 1, &szSaveID))
		return Py_BuildException();

	CPythonSystem::Instance().SetSaveID(iValue, szSaveID);
	return Py_BuildNone();
}

PyObject * systemisSaveID(PyObject * poSelf, PyObject * poArgs)
{
	int value = CPythonSystem::Instance().IsSaveID();
	return Py_BuildValue("i", value);
}

PyObject * systemGetSaveID(PyObject * poSelf, PyObject * poArgs)
{
	const char * c_szSaveID = CPythonSystem::Instance().GetSaveID();
	return Py_BuildValue("s", c_szSaveID);
}

PyObject * systemGetMusicVolume(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("f", CPythonSystem::Instance().GetMusicVolume());
}

PyObject * systemGetSoundVolume(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("f", CPythonSystem::Instance().GetSoundVolume());
}

PyObject * systemSetMusicVolume(PyObject * poSelf, PyObject * poArgs)
{
	float fVolume;
	if (!PyTuple_GetFloat(poArgs, 0, &fVolume))
		return Py_BuildException();

	CPythonSystem::Instance().SetMusicVolume(fVolume);
	return Py_BuildNone();
}

PyObject * systemSetSoundVolume(PyObject * poSelf, PyObject * poArgs)
{
	float fVolume;
	if (!PyTuple_GetFloat(poArgs, 0, &fVolume))
		return Py_BuildException();

	CPythonSystem::Instance().SetSoundVolume(fVolume);
	return Py_BuildNone();
}

PyObject * systemIsSoftwareCursor(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().IsSoftwareCursor());
}

PyObject * systemSetViewChatFlag(PyObject * poSelf, PyObject * poArgs)
{
	int iFlag;
	if (!PyTuple_GetInteger(poArgs, 0, &iFlag))
		return Py_BuildException();

	CPythonSystem::Instance().SetViewChatFlag(iFlag);

	return Py_BuildNone();
}

PyObject * systemIsViewChat(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().IsViewChat());
}

PyObject * systemSetAlwaysShowNameFlag(PyObject * poSelf, PyObject * poArgs)
{
	int iFlag;
	if (!PyTuple_GetInteger(poArgs, 0, &iFlag))
		return Py_BuildException();

	CPythonSystem::Instance().SetAlwaysShowNameFlag(iFlag);

	return Py_BuildNone();
}

PyObject * systemSetShowDamageFlag(PyObject * poSelf, PyObject * poArgs)
{
	int iFlag;
	if (!PyTuple_GetInteger(poArgs, 0, &iFlag))
		return Py_BuildException();

	CPythonSystem::Instance().SetShowDamageFlag(iFlag);

	return Py_BuildNone();
}

PyObject * systemSetShowSalesTextFlag(PyObject * poSelf, PyObject * poArgs)
{
	int iFlag;
	if (!PyTuple_GetInteger(poArgs, 0, &iFlag))
		return Py_BuildException();

	CPythonSystem::Instance().SetShowSalesTextFlag(iFlag);

	return Py_BuildNone();
}

PyObject * systemIsAlwaysShowName(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().IsAlwaysShowName());
}

PyObject * systemIsShowDamage(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().IsShowDamage());
}

PyObject * systemIsShowSalesText(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().IsShowSalesText());
}

#ifdef ENABLE_PERFORMANCE_CROWD
PyObject * systemGetVisiblePlayerLimit(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().GetVisiblePlayerLimit());
}

PyObject * systemSetVisiblePlayerLimit(PyObject * poSelf, PyObject * poArgs)
{
	int iLimit;
	if (!PyTuple_GetInteger(poArgs, 0, &iLimit))
		return Py_BuildException();

	CPythonSystem::Instance().SetVisiblePlayerLimit(iLimit);
	return Py_BuildNone();
}

PyObject * systemIsHideShopTitles(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().IsHideShopTitles() ? 1 : 0);
}

PyObject * systemSetHideShopTitles(PyObject * poSelf, PyObject * poArgs)
{
	int iFlag;
	if (!PyTuple_GetInteger(poArgs, 0, &iFlag))
		return Py_BuildException();

	CPythonSystem::Instance().SetHideShopTitles(iFlag != 0);
	return Py_BuildNone();
}

PyObject * systemIsHideShopBodies(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().IsHideShopBodies() ? 1 : 0);
}

PyObject * systemSetHideShopBodies(PyObject * poSelf, PyObject * poArgs)
{
	int iFlag;
	if (!PyTuple_GetInteger(poArgs, 0, &iFlag))
		return Py_BuildException();

	CPythonSystem::Instance().SetHideShopBodies(iFlag != 0);
	return Py_BuildNone();
}

PyObject * systemGetPetVisibility(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().GetPetVisibility());
}

PyObject * systemSetPetVisibility(PyObject * poSelf, PyObject * poArgs)
{
	int iMode;
	if (!PyTuple_GetInteger(poArgs, 0, &iMode))
		return Py_BuildException();

	CPythonSystem::Instance().SetPetVisibility(iMode);
	return Py_BuildNone();
}

PyObject * systemGetEffectLOD(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().GetEffectLOD());
}

PyObject * systemSetEffectLOD(PyObject * poSelf, PyObject * poArgs)
{
	int iLOD;
	if (!PyTuple_GetInteger(poArgs, 0, &iLOD))
		return Py_BuildException();

	CPythonSystem::Instance().SetEffectLOD(iLOD);
	return Py_BuildNone();
}
#endif

#ifdef ENABLE_GRAPHICS_READABILITY
PyObject * systemGetDamageStyle(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().GetDamageStyle());
}

PyObject * systemSetDamageStyle(PyObject * poSelf, PyObject * poArgs)
{
	int iStyle;
	if (!PyTuple_GetInteger(poArgs, 0, &iStyle))
		return Py_BuildException();

	CPythonSystem::Instance().SetDamageStyle(iStyle);
	return Py_BuildNone();
}

PyObject * systemGetOtherEffectLevel(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().GetOtherEffectLevel());
}

PyObject * systemSetOtherEffectLevel(PyObject * poSelf, PyObject * poArgs)
{
	int iLevel;
	if (!PyTuple_GetInteger(poArgs, 0, &iLevel))
		return Py_BuildException();

	CPythonSystem::Instance().SetOtherEffectLevel(iLevel);
	return Py_BuildNone();
}
#endif

PyObject * systemSetConfig(PyObject * poSelf, PyObject * poArgs)
{
	int res_index;
	int width;
	int height;
	int bpp;
	int frequency_index;
	int frequency;
	int software_cursor;
	int shadow;
	int object_culling;
	int music_volume;
	int voice_volume;
	int gamma;
	int distance;

	if (!PyTuple_GetInteger(poArgs, 0, &res_index))
		return Py_BuildException();

	if (!PyTuple_GetInteger(poArgs, 1, &frequency_index))
		return Py_BuildException();

	if (!PyTuple_GetInteger(poArgs, 2, &software_cursor))
		return Py_BuildException();

	if (!PyTuple_GetInteger(poArgs, 3, &shadow))
		return Py_BuildException();

	if (!PyTuple_GetInteger(poArgs, 4, &object_culling))
		return Py_BuildException();

	if (!PyTuple_GetInteger(poArgs, 5, &music_volume))
		return Py_BuildException();

	if (!PyTuple_GetInteger(poArgs, 6, &voice_volume))
		return Py_BuildException();

	if (!PyTuple_GetInteger(poArgs, 7, &gamma))
		return Py_BuildException();

	if (!PyTuple_GetInteger(poArgs, 8, &distance))
		return Py_BuildException();

	if (!CPythonSystem::Instance().GetResolution(res_index, (DWORD *) &width, (DWORD *) &height, (DWORD *) &bpp))
		return Py_BuildNone();

	if (!CPythonSystem::Instance().GetFrequency(res_index,frequency_index, (DWORD *) &frequency))
		return Py_BuildNone();

	CPythonSystem::TConfig tmp;

	memcpy(&tmp, CPythonSystem::Instance().GetConfig(), sizeof(tmp));

	tmp.width				= width;
	tmp.height				= height;
	tmp.bpp					= bpp;
	tmp.frequency			= frequency;
	tmp.is_software_cursor	= software_cursor ? true : false;
	tmp.is_object_culling	= object_culling ? true : false;
	tmp.music_volume		= (char) music_volume;
	tmp.voice_volume		= (char) voice_volume;
	tmp.gamma				= gamma;
	tmp.iDistance			= distance;

	CPythonSystem::Instance().SetConfig(&tmp);
	return Py_BuildNone();
}

PyObject * systemApplyConfig(PyObject * poSelf, PyObject * poArgs)
{
	CPythonSystem::Instance().ApplyConfig();
	return Py_BuildNone();
}

PyObject * systemSaveConfig(PyObject * poSelf, PyObject * poArgs)
{
	int ret = CPythonSystem::Instance().SaveConfig();
	return Py_BuildValue("i", ret);
}

PyObject * systemGetResolutionCount(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().GetResolutionCount());
}

PyObject * systemGetFrequencyCount(PyObject * poSelf, PyObject * poArgs)
{
	int	index;

	if (!PyTuple_GetInteger(poArgs, 0, &index))
		return Py_BuildException();

	return Py_BuildValue("i", CPythonSystem::Instance().GetFrequencyCount(index));
}

PyObject * systemGetResolution(PyObject * poSelf, PyObject * poArgs)
{
	int	index;
	DWORD width = 0, height = 0, bpp = 0;

	if (!PyTuple_GetInteger(poArgs, 0, &index))
		return Py_BuildException();

	CPythonSystem::Instance().GetResolution(index, &width, &height, &bpp);
	return Py_BuildValue("iii", width, height, bpp);
}

PyObject * systemGetCurrentResolution(PyObject * poSelf, PyObject *poArgs)
{
	CPythonSystem::TConfig *tmp = CPythonSystem::Instance().GetConfig();
	return Py_BuildValue("iii", tmp->width, tmp->height, tmp->bpp);
}

PyObject * systemGetFrequency(PyObject * poSelf, PyObject * poArgs)
{
	int	index, frequency_index;
	DWORD frequency = 0;

	if (!PyTuple_GetInteger(poArgs, 0, &index))
		return Py_BuildException();

	if (!PyTuple_GetInteger(poArgs, 1, &frequency_index))
		return Py_BuildException();

	CPythonSystem::Instance().GetFrequency(index, frequency_index, &frequency);
	return Py_BuildValue("i", frequency);
}

PyObject * systemGetShadowLevel(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().GetShadowLevel());
}

PyObject * systemSetShadowLevel(PyObject * poSelf, PyObject * poArgs)
{
	int level;

	if (!PyTuple_GetInteger(poArgs, 0, &level))
		return Py_BuildException();

	if (level > 0)
		CPythonSystem::Instance().SetShadowLevel(level);

	return Py_BuildNone();
}

// MR-14: Fog update by Alaric
PyObject * systemGetFogLevel(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().GetFogLevel());
}

PyObject * systemSetFogLevel(PyObject * poSelf, PyObject * poArgs)
{
	int iLevel;
	if (!PyTuple_GetInteger(poArgs, 0, &iLevel))
		return Py_BuildException();

	CPythonSystem::Instance().SetFogLevel(iLevel);
	return Py_BuildNone();
}
// MR-14: -- END OF -- Fog update by Alaric

#ifdef ENABLE_MODERN_UI
PyObject* systemGetSoftwareTilingSetting(PyObject*, PyObject*)
{
    return PyLong_FromLong(CPythonSystem::Instance().GetConfig()->bSoftwareTiling);
}
PyObject* systemSetSoftwareTilingSetting(PyObject*, PyObject* args)
{
    int mode;
    if (!PyArg_ParseTuple(args, "i", &mode)) return nullptr;
    if (mode < 0 || mode > 2) return PyErr_Format(PyExc_ValueError, "Tiling setting must be 0, 1 or 2");
    CPythonSystem::Instance().GetConfig()->bSoftwareTiling = mode;
    Py_RETURN_NONE;
}
PyObject* systemGetCameraDistanceIndex(PyObject*, PyObject*)
{
    return PyLong_FromLong(CPythonSystem::Instance().GetConfig()->cameraDistanceIndex);
}
PyObject* systemSetCameraDistanceIndex(PyObject*, PyObject* args)
{
    int index;
    if (!PyArg_ParseTuple(args, "i", &index)) return nullptr;
    if (index < 0 || index > 1) return PyErr_Format(PyExc_ValueError, "Camera index must be 0 or 1");
    CPythonSystem::Instance().GetConfig()->cameraDistanceIndex = index;
    Py_RETURN_NONE;
}
#endif

#ifdef ENABLE_UI_SCALE
PyObject* systemGetUIScale(PyObject*, PyObject*) {
    return PyLong_FromLong(CPythonSystem::Instance().GetConfig()->uiScalePercent);
}
PyObject* systemSetUIScale(PyObject*, PyObject* args) {
    int value;
    if (!PyArg_ParseTuple(args, "i", &value)) return nullptr;
    if (value != 100 && value != 125 && value != 150)
        return PyErr_Format(PyExc_ValueError, "UI scale must be 100, 125 or 150");
    CPythonSystem::Instance().GetConfig()->uiScalePercent = value;
    Py_RETURN_NONE;
}
#endif
#ifdef ENABLE_AUTO_RECONNECT
PyObject* systemGetAutoReconnect(PyObject*, PyObject*) {
    return PyBool_FromLong(CPythonSystem::Instance().GetConfig()->autoReconnect);
}
PyObject* systemSetAutoReconnect(PyObject*, PyObject* args) {
    int value;
    if (!PyArg_ParseTuple(args, "i", &value)) return nullptr;
    if (value != 0 && value != 1) return PyErr_Format(PyExc_ValueError, "Expected 0 or 1");
    CPythonSystem::Instance().GetConfig()->autoReconnect = value != 0;
    Py_RETURN_NONE;
}
#endif

#ifdef ENABLE_GRAPHICS_POSTPROCESS
PyObject * systemIsPostProcess(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().IsPostProcess() ? 1 : 0);
}

PyObject * systemSetPostProcess(PyObject * poSelf, PyObject * poArgs)
{
	int iFlag;
	if (!PyTuple_GetInteger(poArgs, 0, &iFlag))
		return Py_BuildException();

	CPythonSystem::Instance().SetPostProcess(iFlag == 1);
	return Py_BuildNone();
}

PyObject * systemIsFXAA(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().IsFXAA() ? 1 : 0);
}

PyObject * systemSetFXAA(PyObject * poSelf, PyObject * poArgs)
{
	int iFlag;
	if (!PyTuple_GetInteger(poArgs, 0, &iFlag))
		return Py_BuildException();

	CPythonSystem::Instance().SetFXAA(iFlag == 1);
	return Py_BuildNone();
}

PyObject * systemIsBloom(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().IsBloom() ? 1 : 0);
}

PyObject * systemSetBloom(PyObject * poSelf, PyObject * poArgs)
{
	int iFlag;
	if (!PyTuple_GetInteger(poArgs, 0, &iFlag))
		return Py_BuildException();

	CPythonSystem::Instance().SetBloom(iFlag == 1);
	return Py_BuildNone();
}

PyObject * systemGetColorPreset(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().GetColorPreset());
}

PyObject * systemSetColorPreset(PyObject * poSelf, PyObject * poArgs)
{
	int iPreset;
	if (!PyTuple_GetInteger(poArgs, 0, &iPreset))
		return Py_BuildException();

	CPythonSystem::Instance().SetColorPreset(iPreset);
	return Py_BuildNone();
}

PyObject * systemGetAtmosphereMode(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("i", CPythonSystem::Instance().GetAtmosphereMode());
}

PyObject * systemSetAtmosphereMode(PyObject * poSelf, PyObject * poArgs)
{
	int iMode;
	if (!PyTuple_GetInteger(poArgs, 0, &iMode))
		return Py_BuildException();

	CPythonSystem::Instance().SetAtmosphereMode(iMode);
	return Py_BuildNone();
}
#endif

void initsystem()
{
	static PyMethodDef s_methods[] =
	{
#ifdef ENABLE_UI_SCALE
        {"GetUIScale", systemGetUIScale, METH_VARARGS},
        {"SetUIScale", systemSetUIScale, METH_VARARGS},
#endif
#ifdef ENABLE_AUTO_RECONNECT
        {"GetAutoReconnect", systemGetAutoReconnect, METH_VARARGS},
        {"SetAutoReconnect", systemSetAutoReconnect, METH_VARARGS},
#endif
#ifdef ENABLE_MODERN_UI
        { "GetSoftwareTilingSetting", systemGetSoftwareTilingSetting, METH_VARARGS },
        { "SetSoftwareTilingSetting", systemSetSoftwareTilingSetting, METH_VARARGS },
        { "GetCameraDistanceIndex", systemGetCameraDistanceIndex, METH_VARARGS },
        { "SetCameraDistanceIndex", systemSetCameraDistanceIndex, METH_VARARGS },
#endif
		// MR-14: Fog update by Alaric
		{ "GetFogLevel",				systemGetFogLevel,				METH_VARARGS },
		{ "SetFogLevel",				systemSetFogLevel,				METH_VARARGS },
		// MR-14: -- END OF -- Fog update by Alaric
#ifdef ENABLE_GRAPHICS_POSTPROCESS
		{ "IsPostProcess",				systemIsPostProcess,			METH_VARARGS },
		{ "SetPostProcess",				systemSetPostProcess,			METH_VARARGS },
		{ "IsFXAA",						systemIsFXAA,					METH_VARARGS },
		{ "SetFXAA",					systemSetFXAA,					METH_VARARGS },
		{ "IsBloom",					systemIsBloom,					METH_VARARGS },
		{ "SetBloom",					systemSetBloom,					METH_VARARGS },
		{ "GetColorPreset",				systemGetColorPreset,			METH_VARARGS },
		{ "SetColorPreset",				systemSetColorPreset,			METH_VARARGS },
		{ "GetAtmosphereMode",			systemGetAtmosphereMode,		METH_VARARGS },
		{ "SetAtmosphereMode",			systemSetAtmosphereMode,		METH_VARARGS },
#endif

		{ "GetWidth",					systemGetWidth,					METH_VARARGS },
		{ "GetHeight",					systemGetHeight,				METH_VARARGS },

		{ "SetInterfaceHandler",		systemSetInterfaceHandler,		METH_VARARGS },
		{ "DestroyInterfaceHandler",	systemDestroyInterfaceHandler,	METH_VARARGS },
		{ "ReserveResource",			systemReserveResource,			METH_VARARGS },

		{ "isInterfaceConfig",			systemisInterfaceConfig,		METH_VARARGS },
		{ "SaveWindowStatus",			systemSaveWindowStatus,			METH_VARARGS },
		{ "GetWindowStatus",			systemGetWindowStatus,			METH_VARARGS },

		{ "GetResolutionCount",			systemGetResolutionCount,		METH_VARARGS },
		{ "GetFrequencyCount",			systemGetFrequencyCount,		METH_VARARGS },

		{ "GetCurrentResolution",		systemGetCurrentResolution,		METH_VARARGS },

		{ "GetResolution",				systemGetResolution,			METH_VARARGS },
		{ "GetFrequency",				systemGetFrequency,				METH_VARARGS },

		{ "ApplyConfig",				systemApplyConfig,				METH_VARARGS },
		{ "SetConfig",					systemSetConfig,				METH_VARARGS },
		{ "SaveConfig",					systemSaveConfig,				METH_VARARGS },
		{ "GetConfig",					systemGetConfig,				METH_VARARGS },

		{ "SetSaveID",					systemSetSaveID,				METH_VARARGS },
		{ "isSaveID",					systemisSaveID,					METH_VARARGS },
		{ "GetSaveID",					systemGetSaveID,				METH_VARARGS },

		{ "GetMusicVolume",				systemGetMusicVolume,			METH_VARARGS },
		{ "GetSoundVolume",				systemGetSoundVolume,			METH_VARARGS },

		{ "SetMusicVolume",				systemSetMusicVolume,			METH_VARARGS },
		{ "SetSoundVolume",				systemSetSoundVolume,			METH_VARARGS },
		{ "IsSoftwareCursor",			systemIsSoftwareCursor,			METH_VARARGS },

		{ "SetViewChatFlag",			systemSetViewChatFlag,			METH_VARARGS },
		{ "IsViewChat",					systemIsViewChat,				METH_VARARGS },

		{ "SetAlwaysShowNameFlag",		systemSetAlwaysShowNameFlag,	METH_VARARGS },
		{ "IsAlwaysShowName",			systemIsAlwaysShowName,			METH_VARARGS },

		{ "SetShowDamageFlag",			systemSetShowDamageFlag,		METH_VARARGS },
		{ "IsShowDamage",				systemIsShowDamage,				METH_VARARGS },

		{ "SetShowSalesTextFlag",		systemSetShowSalesTextFlag,		METH_VARARGS },
		{ "IsShowSalesText",			systemIsShowSalesText,			METH_VARARGS },

		{ "GetShadowLevel",				systemGetShadowLevel,			METH_VARARGS },
		{ "SetShadowLevel",				systemSetShadowLevel,			METH_VARARGS },
#ifdef ENABLE_PERFORMANCE_CROWD
		{ "GetVisiblePlayerLimit",		systemGetVisiblePlayerLimit,	METH_VARARGS },
		{ "SetVisiblePlayerLimit",		systemSetVisiblePlayerLimit,	METH_VARARGS },
		{ "IsHideShopTitles",			systemIsHideShopTitles,			METH_VARARGS },
		{ "SetHideShopTitles",			systemSetHideShopTitles,		METH_VARARGS },
		{ "IsHideShopBodies",			systemIsHideShopBodies,			METH_VARARGS },
		{ "SetHideShopBodies",			systemSetHideShopBodies,		METH_VARARGS },
		{ "GetPetVisibility",			systemGetPetVisibility,			METH_VARARGS },
		{ "SetPetVisibility",			systemSetPetVisibility,			METH_VARARGS },
		{ "GetEffectLOD",				systemGetEffectLOD,				METH_VARARGS },
		{ "SetEffectLOD",				systemSetEffectLOD,				METH_VARARGS },
#endif
#ifdef ENABLE_GRAPHICS_READABILITY
		{ "GetDamageStyle",				systemGetDamageStyle,			METH_VARARGS },
		{ "SetDamageStyle",				systemSetDamageStyle,			METH_VARARGS },
		{ "GetOtherEffectLevel",		systemGetOtherEffectLevel,		METH_VARARGS },
		{ "SetOtherEffectLevel",		systemSetOtherEffectLevel,		METH_VARARGS },
#endif

		{ NULL,							NULL,							NULL }
	};

	PyObject * poModule = Py_InitModule("systemSetting", s_methods);

	PyModule_AddIntConstant(poModule, "WINDOW_STATUS",		CPythonSystem::WINDOW_STATUS);
	PyModule_AddIntConstant(poModule, "WINDOW_INVENTORY",	CPythonSystem::WINDOW_INVENTORY);
	PyModule_AddIntConstant(poModule, "WINDOW_ABILITY",		CPythonSystem::WINDOW_ABILITY);
	PyModule_AddIntConstant(poModule, "WINDOW_SOCIETY",		CPythonSystem::WINDOW_SOCIETY);
	PyModule_AddIntConstant(poModule, "WINDOW_JOURNAL",		CPythonSystem::WINDOW_JOURNAL);
	PyModule_AddIntConstant(poModule, "WINDOW_COMMAND",		CPythonSystem::WINDOW_COMMAND);

	PyModule_AddIntConstant(poModule, "WINDOW_QUICK",		CPythonSystem::WINDOW_QUICK);
	PyModule_AddIntConstant(poModule, "WINDOW_GAUGE",		CPythonSystem::WINDOW_GAUGE);
	PyModule_AddIntConstant(poModule, "WINDOW_MINIMAP",		CPythonSystem::WINDOW_MINIMAP);
	PyModule_AddIntConstant(poModule, "WINDOW_CHAT",		CPythonSystem::WINDOW_CHAT);
}
