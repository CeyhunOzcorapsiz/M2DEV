#include "StdAfx.h"
#include "PythonSystem.h"
#include "PythonApplication.h"
#ifdef ENABLE_MODERN_UI
#include <io.h>
#endif
#ifdef ENABLE_GRAPHICS_READABILITY
#include "GameLib/ActorInstance.h"
#endif

#define DEFAULT_VALUE_ALWAYS_SHOW_NAME		true

void CPythonSystem::SetInterfaceHandler(PyObject * poHandler)
{
// NOTE : 레퍼런스 카운트는 바꾸지 않는다. 레퍼런스가 남아 있어 Python에서 완전히 지워지지 않기 때문.
//        대신에 __del__때 Destroy를 호출해 Handler를 NULL로 셋팅한다. - [levites]
//	if (m_poInterfaceHandler)
//		Py_DECREF(m_poInterfaceHandler);

	m_poInterfaceHandler = poHandler;

//	if (m_poInterfaceHandler)
//		Py_INCREF(m_poInterfaceHandler);
}

void CPythonSystem::DestroyInterfaceHandler()
{
	m_poInterfaceHandler = NULL;
}

void CPythonSystem::SaveWindowStatus(int iIndex, int iVisible, int iMinimized, int ix, int iy, int iHeight)
{
	m_WindowStatus[iIndex].isVisible	= iVisible;
	m_WindowStatus[iIndex].isMinimized	= iMinimized;
	m_WindowStatus[iIndex].ixPosition	= ix;
	m_WindowStatus[iIndex].iyPosition	= iy;
	m_WindowStatus[iIndex].iHeight		= iHeight;
}

void CPythonSystem::GetDisplaySettings()
{
	memset(m_ResolutionList, 0, sizeof(TResolution) * RESOLUTION_MAX_NUM);
	m_ResolutionCount = 0;

	LPDIRECT3D9EX lpD3D = CPythonGraphic::Instance().GetD3D();

	D3DADAPTER_IDENTIFIER9 d3dAdapterIdentifier;
	D3DDISPLAYMODE d3ddmDesktop;

	lpD3D->GetAdapterIdentifier(0, 0, &d3dAdapterIdentifier);
	lpD3D->GetAdapterDisplayMode(0, &d3ddmDesktop);

	// 이 어뎁터가 가지고 있는 디스플래이 모드갯수를 나열한다..
	DWORD dwNumAdapterModes = lpD3D->GetAdapterModeCount(0, d3ddmDesktop.Format);

	for (UINT iMode = 0; iMode < dwNumAdapterModes; iMode++)
	{
		D3DDISPLAYMODE DisplayMode;
		lpD3D->EnumAdapterModes(0, d3ddmDesktop.Format, iMode, &DisplayMode);
		DWORD bpp = 0;

		// 800 600 이상만 걸러낸다.
		if (DisplayMode.Width < 800 || DisplayMode.Height < 600)
			continue;

		// 일단 16bbp 와 32bbp만 취급하자.
		// 16bbp만 처리하게끔 했음 - [levites]
		if (DisplayMode.Format == D3DFMT_R5G6B5)
			bpp = 16;
		else if (DisplayMode.Format == D3DFMT_X8R8G8B8)
			bpp = 32;
		else
			continue;

		int check_res = false;

		for (int i = 0; !check_res && i < m_ResolutionCount; ++i)
		{
			if (m_ResolutionList[i].bpp != bpp ||
				m_ResolutionList[i].width != DisplayMode.Width ||
				m_ResolutionList[i].height != DisplayMode.Height)
				continue;

			int check_fre = false;

			// 프리퀀시만 다르므로 프리퀀시만 셋팅해준다.
			for (int j = 0; j < m_ResolutionList[i].frequency_count; ++j)
			{
				if (m_ResolutionList[i].frequency[j] == DisplayMode.RefreshRate)
				{
					check_fre = true;
					break;
				}
			}

			if (!check_fre)
				if (m_ResolutionList[i].frequency_count < FREQUENCY_MAX_NUM)
					m_ResolutionList[i].frequency[m_ResolutionList[i].frequency_count++] = DisplayMode.RefreshRate;

			check_res = true;
		}

		if (!check_res)
		{
			// 새로운 거니까 추가해주자.
			if (m_ResolutionCount < RESOLUTION_MAX_NUM)
			{
				m_ResolutionList[m_ResolutionCount].width			= DisplayMode.Width;
				m_ResolutionList[m_ResolutionCount].height			= DisplayMode.Height;
				m_ResolutionList[m_ResolutionCount].bpp				= bpp;
				m_ResolutionList[m_ResolutionCount].frequency[0]	= DisplayMode.RefreshRate;
				m_ResolutionList[m_ResolutionCount].frequency_count	= 1;

				++m_ResolutionCount;
			}
		}
	}
}

int	CPythonSystem::GetResolutionCount()
{
	return m_ResolutionCount;
}

int CPythonSystem::GetFrequencyCount(int index)
{
	if (index >= m_ResolutionCount)
		return 0;

    return m_ResolutionList[index].frequency_count;
}

bool CPythonSystem::GetResolution(int index, OUT DWORD *width, OUT DWORD *height, OUT DWORD *bpp)
{
	if (index >= m_ResolutionCount)
		return false;

	*width = m_ResolutionList[index].width;
	*height = m_ResolutionList[index].height;
	*bpp = m_ResolutionList[index].bpp;
	return true;
}

bool CPythonSystem::GetFrequency(int index, int freq_index, OUT DWORD *frequncy)
{
	if (index >= m_ResolutionCount)
		return false;

	if (freq_index >= m_ResolutionList[index].frequency_count)
		return false;

	*frequncy = m_ResolutionList[index].frequency[freq_index];
	return true;
}

int	CPythonSystem::GetResolutionIndex(DWORD width, DWORD height, DWORD bit)
{
	DWORD re_width, re_height, re_bit;
	int i = 0;

	while (GetResolution(i, &re_width, &re_height, &re_bit))
	{
		if (re_width == width)
			if (re_height == height)
				if (re_bit == bit)
					return i;
		i++;
	}

	return 0;
}

int	CPythonSystem::GetFrequencyIndex(int res_index, DWORD frequency)
{
	DWORD re_frequency;
	int i = 0;

	while (GetFrequency(res_index, i, &re_frequency))
	{
		if (re_frequency == frequency)
			return i;

		i++;
	}

	return 0;
}

DWORD CPythonSystem::GetWidth()
{
	return m_Config.width;
}

DWORD CPythonSystem::GetHeight()
{
	return m_Config.height;
}
DWORD CPythonSystem::GetBPP()
{
	return m_Config.bpp;
}
DWORD CPythonSystem::GetFrequency()
{
	return m_Config.frequency;
}

bool CPythonSystem::IsNoSoundCard()
{
	return m_Config.bNoSoundCard;
}

bool CPythonSystem::IsSoftwareCursor()
{
	return m_Config.is_software_cursor;
}

float CPythonSystem::GetMusicVolume()
{
	return m_Config.music_volume;
}

float CPythonSystem::GetSoundVolume()
{
	return m_Config.voice_volume;
}

void CPythonSystem::SetMusicVolume(float fVolume)
{
	m_Config.music_volume = fVolume;
}

void CPythonSystem::SetSoundVolume(float fVolume)
{
	m_Config.voice_volume = fVolume;
}

int CPythonSystem::GetDistance()
{
	return m_Config.iDistance;
}

int CPythonSystem::GetShadowLevel()
{
	return m_Config.iShadowLevel;
}

void CPythonSystem::SetShadowLevel(unsigned int level)
{
	m_Config.iShadowLevel = MIN(level, 5);
	CPythonBackground::instance().RefreshShadowLevel();
}

// MR-14: Fog update by Alaric
int CPythonSystem::GetFogLevel()
{
	return m_Config.iFogLevel;
}

void CPythonSystem::SetFogLevel(unsigned int level)
{
	m_Config.iFogLevel = MIN(level, 2);
}
// MR-14: -- END OF -- Fog update by Alaric

#ifdef ENABLE_GRAPHICS_POSTPROCESS
bool CPythonSystem::IsPostProcess()
{
	return m_Config.bPostProcess;
}

void CPythonSystem::SetPostProcess(bool bFlag)
{
	m_Config.bPostProcess = bFlag;
	if (CPostProcessManager::InstancePtr())
		CPostProcessManager::Instance().SetEnabled(bFlag);
}

bool CPythonSystem::IsFXAA()
{
	return m_Config.bFXAA;
}

void CPythonSystem::SetFXAA(bool bFlag)
{
	m_Config.bFXAA = bFlag;
	if (CPostProcessManager::InstancePtr())
		CPostProcessManager::Instance().SetFXAAEnabled(bFlag);
}

bool CPythonSystem::IsBloom()
{
	return m_Config.bBloom;
}

void CPythonSystem::SetBloom(bool bFlag)
{
	m_Config.bBloom = bFlag;
	if (CPostProcessManager::InstancePtr())
		CPostProcessManager::Instance().SetBloomEnabled(bFlag);
}

int CPythonSystem::GetColorPreset()
{
	return m_Config.iColorPreset;
}

void CPythonSystem::SetColorPreset(int iPreset)
{
	m_Config.iColorPreset = iPreset;
	if (CPostProcessManager::InstancePtr())
		CPostProcessManager::Instance().SetPreset(iPreset);
}

int CPythonSystem::GetAtmosphereMode()
{
	return m_Config.iAtmosphereMode;
}

void CPythonSystem::SetAtmosphereMode(int iMode)
{
	m_Config.iAtmosphereMode = iMode;
}
#endif

int CPythonSystem::IsSaveID()
{
	return m_Config.isSaveID;
}

const char * CPythonSystem::GetSaveID()
{
	return m_Config.SaveID;
}

bool CPythonSystem::isViewCulling()
{
	return m_Config.is_object_culling;
}

void CPythonSystem::SetSaveID(int iValue, const char * c_szSaveID)
{
	if (iValue != 1)
		return;
	
	m_Config.isSaveID = iValue;
	strncpy(m_Config.SaveID, c_szSaveID, sizeof(m_Config.SaveID) - 1);
}

CPythonSystem::TConfig * CPythonSystem::GetConfig()
{
	return &m_Config;
}

void CPythonSystem::SetConfig(TConfig * pNewConfig)
{
	m_Config = *pNewConfig;
}

void CPythonSystem::SetDefaultConfig()
{
	memset(&m_Config, 0, sizeof(m_Config));

	m_Config.width				= 1024;
	m_Config.height				= 768;
	m_Config.bpp				= 32;

	m_Config.bWindowed = false;
#ifdef ENABLE_UI_SCALE
    m_Config.uiScalePercent = 100;
#endif
#ifdef ENABLE_AUTO_RECONNECT
    m_Config.autoReconnect = false;
#endif
#ifdef ENABLE_WINDOW_RESIZE
    m_Config.displayMode = 2;
    m_Config.displayCentered = true;
#endif

	m_Config.is_software_cursor	= false;
	m_Config.is_object_culling	= true;
	m_Config.iDistance			= 3;

	m_Config.gamma				= 3;
	m_Config.music_volume		= 1.0f;
	m_Config.voice_volume		= 1.0f;

	m_Config.bDecompressDDS		= 0;
	m_Config.bSoftwareTiling	= 0;
	m_Config.iShadowLevel		= 3;
	// MR-14: Fog update by Alaric
	m_Config.iFogLevel			= 0;
	// MR-14: -- END OF -- Fog update by Alaric
	m_Config.bViewChat			= true;
	m_Config.bAlwaysShowName	= DEFAULT_VALUE_ALWAYS_SHOW_NAME;
	m_Config.bShowDamage		= true;
	m_Config.bShowSalesText		= true;
#ifdef ENABLE_PERFORMANCE_CROWD
	m_Config.iVisiblePlayerLimit = 64;
	m_Config.bHideShopTitles = false;
	m_Config.bHideShopBodies = false;
	m_Config.iPetVisibility = 0;
	m_Config.iEffectLOD = 1;
#endif
#ifdef ENABLE_GRAPHICS_READABILITY
	m_Config.iDamageStyle = 1;
	m_Config.iOtherEffectLevel = 0;
#endif
#ifdef ENABLE_GRAPHICS_POSTPROCESS
	m_Config.bPostProcess		= true;
	m_Config.bFXAA				= true;
	m_Config.bBloom				= true;
	m_Config.iColorPreset		= 1;
	m_Config.iAtmosphereMode	= 0;
#endif
}

bool CPythonSystem::IsWindowed()
{
	return m_Config.bWindowed;
}

bool CPythonSystem::IsViewChat()
{
	return m_Config.bViewChat;
}

void CPythonSystem::SetViewChatFlag(int iFlag)
{
	m_Config.bViewChat = iFlag == 1 ? true : false;
}

bool CPythonSystem::IsAlwaysShowName()
{
	return m_Config.bAlwaysShowName;
}

void CPythonSystem::SetAlwaysShowNameFlag(int iFlag)
{
	m_Config.bAlwaysShowName = iFlag == 1 ? true : false;
}

bool CPythonSystem::IsShowDamage()
{
	return m_Config.bShowDamage;
}

void CPythonSystem::SetShowDamageFlag(int iFlag)
{
	m_Config.bShowDamage = iFlag == 1 ? true : false;
}

bool CPythonSystem::IsShowSalesText()
{
	return m_Config.bShowSalesText;
}

void CPythonSystem::SetShowSalesTextFlag(int iFlag)
{
	m_Config.bShowSalesText = iFlag == 1 ? true : false;
}

bool CPythonSystem::IsAutoTiling()
{
	if (m_Config.bSoftwareTiling == 0)
		return true;

	return false;
}

void CPythonSystem::SetSoftwareTiling(bool isEnable)
{
	if (isEnable)
		m_Config.bSoftwareTiling=1;
	else
		m_Config.bSoftwareTiling=2;
}

bool CPythonSystem::IsSoftwareTiling()
{
	if (m_Config.bSoftwareTiling==1)
		return true;

	return false;
}

bool CPythonSystem::IsUseDefaultIME()
{
	return m_Config.bUseDefaultIME;
}

bool CPythonSystem::LoadConfig()
{
	FILE * fp = NULL;

	if (NULL == (fp = fopen("config/metin2.cfg", "rt")))
		return false;

#ifdef ENABLE_WINDOW_RESIZE
    m_Config.displayMode = -1; // old WINDOWED config compatibility
#endif
	char buf[256];
	char command[256];
	char value[256];

	while (fgets(buf, 256, fp))
	{
		if (sscanf(buf, " %255s %255s", command, value) != 2)
            continue;

		if (!stricmp(command, "WIDTH"))
			m_Config.width		= atoi(value);
		else if (!stricmp(command, "HEIGHT"))
			m_Config.height	= atoi(value);
		else if (!stricmp(command, "BPP"))
			m_Config.bpp		= atoi(value);
		else if (!stricmp(command, "FREQUENCY"))
			m_Config.frequency = atoi(value);
		else if (!stricmp(command, "SOFTWARE_CURSOR"))
			m_Config.is_software_cursor = atoi(value) ? true : false;
		else if (!stricmp(command, "OBJECT_CULLING"))
			m_Config.is_object_culling = atoi(value) ? true : false;
		else if (!stricmp(command, "VISIBILITY"))
			m_Config.iDistance = atoi(value);
		else if (!stricmp(command, "MUSIC_VOLUME"))
			m_Config.music_volume = atof(value);
		else if (!stricmp(command, "VOICE_VOLUME"))
			m_Config.voice_volume = atof(value);
		else if (!stricmp(command, "GAMMA"))
			m_Config.gamma = atoi(value);
		else if (!stricmp(command, "IS_SAVE_ID"))
			m_Config.isSaveID = atoi(value);
		else if (!stricmp(command, "SAVE_ID"))
			strncpy(m_Config.SaveID, value, 20);
		else if (!stricmp(command, "PRE_LOADING_DELAY_TIME"))
			g_iLoadingDelayTime = atoi(value);
		else if (!stricmp(command, "WINDOWED"))
		{
			m_Config.bWindowed = atoi(value) == 1 ? true : false;
		}
#ifdef ENABLE_WINDOW_RESIZE
        else if (!stricmp(command, "DISPLAY_MODE"))
            m_Config.displayMode = atoi(value);
        else if (!stricmp(command, "DISPLAY_MONITOR"))
            strncpy_s(m_Config.displayMonitor, value, _TRUNCATE);
        else if (!stricmp(command, "DISPLAY_X"))
            m_Config.displayX = atoi(value);
        else if (!stricmp(command, "DISPLAY_Y"))
            m_Config.displayY = atoi(value);
        else if (!stricmp(command, "DISPLAY_CENTERED"))
            m_Config.displayCentered = atoi(value) != 0;
#endif
		#ifdef ENABLE_UI_SCALE
        else if (!stricmp(command, "UI_SCALE")) {
            m_Config.uiScalePercent = !strcmp(value, "125") ? 125 : !strcmp(value, "150") ? 150 : 100;
        }
#endif
#ifdef ENABLE_AUTO_RECONNECT
        else if (!stricmp(command, "AUTO_RECONNECT"))
            m_Config.autoReconnect = !strcmp(value, "1");
#endif
        else if (!stricmp(command, "USE_DEFAULT_IME"))
			m_Config.bUseDefaultIME = atoi(value) == 1 ? true : false;
		else if (!stricmp(command, "SOFTWARE_TILING"))
			m_Config.bSoftwareTiling = atoi(value);
		else if (!stricmp(command, "SHADOW_LEVEL"))
			m_Config.iShadowLevel = atoi(value);
		// MR-14: Fog update by Alaric
		else if (!stricmp(command, "FOG_LEVEL"))
			m_Config.iFogLevel = atoi(value);
#ifdef ENABLE_MODERN_UI
        else if (!stricmp(command, "CAMERA_DISTANCE_INDEX"))
            m_Config.cameraDistanceIndex = atoi(value) == 1 ? 1 : 0;
#endif
		// MR-14: -- END OF -- Fog update by Alaric
		else if (!stricmp(command, "DECOMPRESSED_TEXTURE"))
			m_Config.bDecompressDDS = atoi(value) == 1 ? true : false;
		else if (!stricmp(command, "NO_SOUND_CARD"))
			m_Config.bNoSoundCard = atoi(value) == 1 ? true : false;
		else if (!stricmp(command, "VIEW_CHAT"))
			m_Config.bViewChat = atoi(value) == 1 ? true : false;
		else if (!stricmp(command, "ALWAYS_VIEW_NAME"))
			m_Config.bAlwaysShowName = atoi(value) == 1 ? true : false;
		else if (!stricmp(command, "SHOW_DAMAGE"))
			m_Config.bShowDamage = atoi(value) == 1 ? true : false;
		else if (!stricmp(command, "SHOW_SALESTEXT"))
			m_Config.bShowSalesText = atoi(value) == 1 ? true : false;
#ifdef ENABLE_PERFORMANCE_CROWD
		else if (!stricmp(command, "VISIBLE_PLAYER_LIMIT"))
			m_Config.iVisiblePlayerLimit = atoi(value);
		else if (!stricmp(command, "HIDE_SHOP_TITLES"))
			m_Config.bHideShopTitles = atoi(value) == 1;
		else if (!stricmp(command, "HIDE_SHOP_BODIES"))
			m_Config.bHideShopBodies = atoi(value) == 1;
		else if (!stricmp(command, "PET_VISIBILITY"))
			m_Config.iPetVisibility = atoi(value);
		else if (!stricmp(command, "EFFECT_LOD"))
			m_Config.iEffectLOD = atoi(value);
#endif
#ifdef ENABLE_GRAPHICS_READABILITY
		else if (!stricmp(command, "DAMAGE_STYLE"))
			m_Config.iDamageStyle = atoi(value);
		else if (!stricmp(command, "OTHER_EFFECT_LEVEL"))
			m_Config.iOtherEffectLevel = atoi(value);
#endif
#ifdef ENABLE_GRAPHICS_POSTPROCESS
		else if (!stricmp(command, "POSTPROCESS"))
			m_Config.bPostProcess = atoi(value) == 1 ? true : false;
		else if (!stricmp(command, "FXAA"))
			m_Config.bFXAA = atoi(value) == 1 ? true : false;
		else if (!stricmp(command, "BLOOM"))
			m_Config.bBloom = atoi(value) == 1 ? true : false;
		else if (!stricmp(command, "COLOR_PRESET"))
			m_Config.iColorPreset = atoi(value);
		else if (!stricmp(command, "ATMOSPHERE_MODE"))
			m_Config.iAtmosphereMode = atoi(value);
#endif
	}

#ifdef ENABLE_WINDOW_RESIZE
    if (m_Config.displayMode < 0 || m_Config.displayMode > 2)
        m_Config.displayMode = m_Config.bWindowed ? 0 : 2;
    m_Config.bWindowed = m_Config.displayMode != 2;
    m_Config.width = std::clamp<DWORD>(m_Config.width, 800, 16384);
    m_Config.height = std::clamp<DWORD>(m_Config.height, 600, 16384);
#else
	if (m_Config.bWindowed)
	{
		unsigned screen_width = GetSystemMetrics(SM_CXFULLSCREEN);
		unsigned screen_height = GetSystemMetrics(SM_CYFULLSCREEN);

		if (m_Config.width >= screen_width)
		{
			m_Config.width = screen_width;
		}
		// if (m_Config.height >= screen_height)
		// {
			// m_Config.height = screen_height;
		// }
		if (m_Config.height >= screen_height) //Fix
		{
			int config_height = m_Config.height;
			int difference = (config_height-screen_height)+7;
			m_Config.height = config_height - difference;
		}
	}
	
#endif
	m_OldConfig = m_Config;

	fclose(fp);

//	Tracef("LoadConfig: Resolution: %dx%d %dBPP %dHZ Software Cursor: %d, Music/Voice Volume: %d/%d Gamma: %d\n",
//		m_Config.width,
//		m_Config.height,
//		m_Config.bpp,
//		m_Config.frequency,
//		m_Config.is_software_cursor,
//		m_Config.music_volume,
//		m_Config.voice_volume,
//		m_Config.gamma);

	return true;
}

bool CPythonSystem::SaveConfig()
{
	FILE *fp;

#ifdef ENABLE_MODERN_UI
    char temporaryConfig[64];
    snprintf(temporaryConfig, sizeof(temporaryConfig), "config/metin2.cfg.%lu.tmp",
        static_cast<unsigned long>(GetCurrentProcessId()));
    if (NULL == (fp = fopen(temporaryConfig, "wt")))
#else
    if (NULL == (fp = fopen("config/metin2.cfg", "wt")))
#endif
		return false;

	fprintf(fp, "WIDTH						%d\n"
				"HEIGHT						%d\n"
				"BPP						%d\n"
				"FREQUENCY					%d\n"
				"SOFTWARE_CURSOR			%d\n"
				"OBJECT_CULLING				%d\n"
				"VISIBILITY					%d\n"
				"MUSIC_VOLUME				%.3f\n"
				"VOICE_VOLUME				%.3f\n"
				"GAMMA						%d\n"
				"IS_SAVE_ID					%d\n"
				"SAVE_ID					%s\n"
				"PRE_LOADING_DELAY_TIME		%d\n"
				"DECOMPRESSED_TEXTURE		%d\n",
				m_Config.width,
				m_Config.height,
				m_Config.bpp,
				m_Config.frequency,
				m_Config.is_software_cursor,
				m_Config.is_object_culling,
				m_Config.iDistance,
				m_Config.music_volume,
				m_Config.voice_volume,
				m_Config.gamma,
				m_Config.isSaveID,
				m_Config.SaveID,
				g_iLoadingDelayTime,
				m_Config.bDecompressDDS);

#ifdef ENABLE_WINDOW_RESIZE
    fprintf(fp, "DISPLAY_MODE\t%d\nDISPLAY_MONITOR\t%s\nDISPLAY_X\t%d\nDISPLAY_Y\t%d\nDISPLAY_CENTERED\t%d\n",
        m_Config.displayMode, m_Config.displayMonitor[0] ? m_Config.displayMonitor : "PRIMARY",
        m_Config.displayX, m_Config.displayY, m_Config.displayCentered);
#endif
	if (m_Config.bWindowed == 1)
		fprintf(fp, "WINDOWED			%d\n", m_Config.bWindowed);
	if (m_Config.bViewChat == 0)
		fprintf(fp, "VIEW_CHAT			%d\n", m_Config.bViewChat);
	if (m_Config.bAlwaysShowName != DEFAULT_VALUE_ALWAYS_SHOW_NAME)
		fprintf(fp, "ALWAYS_VIEW_NAME	%d\n", m_Config.bAlwaysShowName);
	if (m_Config.bShowDamage == 0)
		fprintf(fp, "SHOW_DAMAGE		%d\n", m_Config.bShowDamage);
	if (m_Config.bShowSalesText == 0)
		fprintf(fp, "SHOW_SALESTEXT		%d\n", m_Config.bShowSalesText);

#ifdef ENABLE_UI_SCALE
    fprintf(fp, "UI_SCALE\t%d\n", m_Config.uiScalePercent);
#endif
#ifdef ENABLE_AUTO_RECONNECT
    fprintf(fp, "AUTO_RECONNECT\t%d\n", m_Config.autoReconnect);
#endif
	fprintf(fp, "USE_DEFAULT_IME		%d\n", m_Config.bUseDefaultIME);
	fprintf(fp, "SOFTWARE_TILING		%d\n", m_Config.bSoftwareTiling);
	fprintf(fp, "SHADOW_LEVEL			%d\n", m_Config.iShadowLevel);
	// MR-14: Fog update by Alaric
	fprintf(fp, "FOG_LEVEL				%d\n", m_Config.iFogLevel);
#ifdef ENABLE_MODERN_UI
    fprintf(fp, "CAMERA_DISTANCE_INDEX\t%d\n", m_Config.cameraDistanceIndex);
#endif
	// MR-14: -- END OF -- Fog update by Alaric
#ifdef ENABLE_PERFORMANCE_CROWD
	fprintf(fp, "VISIBLE_PLAYER_LIMIT\t%d\n", m_Config.iVisiblePlayerLimit);
	fprintf(fp, "HIDE_SHOP_TITLES\t%d\n", m_Config.bHideShopTitles ? 1 : 0);
	fprintf(fp, "HIDE_SHOP_BODIES\t%d\n", m_Config.bHideShopBodies ? 1 : 0);
	fprintf(fp, "PET_VISIBILITY\t%d\n", m_Config.iPetVisibility);
	fprintf(fp, "EFFECT_LOD\t%d\n", m_Config.iEffectLOD);
#endif
#ifdef ENABLE_GRAPHICS_READABILITY
	fprintf(fp, "DAMAGE_STYLE\t%d\n", m_Config.iDamageStyle);
	fprintf(fp, "OTHER_EFFECT_LEVEL\t%d\n", m_Config.iOtherEffectLevel);
#endif
#ifdef ENABLE_GRAPHICS_POSTPROCESS
	fprintf(fp, "POSTPROCESS			%d\n", m_Config.bPostProcess ? 1 : 0);
	fprintf(fp, "FXAA					%d\n", m_Config.bFXAA ? 1 : 0);
	fprintf(fp, "BLOOM					%d\n", m_Config.bBloom ? 1 : 0);
	fprintf(fp, "COLOR_PRESET			%d\n", m_Config.iColorPreset);
	fprintf(fp, "ATMOSPHERE_MODE		%d\n", m_Config.iAtmosphereMode);
#endif
	fprintf(fp, "\n");

#ifdef ENABLE_MODERN_UI
    // Preserve the previous configuration on write, flush or replace failure.
    const bool written = fflush(fp) == 0 && !ferror(fp) && _commit(_fileno(fp)) == 0;
    const bool closed = fclose(fp) == 0;
    if (!written || !closed || !MoveFileExA(temporaryConfig, "config/metin2.cfg",
        MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH))
    {
        DeleteFileA(temporaryConfig);
        return false;
    }
#else
    fclose(fp);
#endif
    return true;
}

bool CPythonSystem::LoadInterfaceStatus()
{
	FILE * File;
	File = fopen("config/interface.cfg", "rb");

	if (!File)
		return false;

	fread(m_WindowStatus, 1, sizeof(TWindowStatus) * WINDOW_MAX_NUM, File);
	fclose(File);
	return true;
}

void CPythonSystem::SaveInterfaceStatus()
{
	if (!m_poInterfaceHandler)
		return;

	PyCallClassMemberFunc(m_poInterfaceHandler, "OnSaveInterfaceStatus", Py_BuildValue("()"));

	FILE * File;

	File = fopen("config/interface.cfg", "wb");

	if (!File)
	{
		TraceError("Cannot open interface.cfg");
		return;
	}

	fwrite(m_WindowStatus, 1, sizeof(TWindowStatus) * WINDOW_MAX_NUM, File);
	fclose(File);
}

bool CPythonSystem::isInterfaceConfig()
{
	return m_isInterfaceConfig;
}

const CPythonSystem::TWindowStatus & CPythonSystem::GetWindowStatusReference(int iIndex)
{
	return m_WindowStatus[iIndex];
}

void CPythonSystem::ApplyConfig() // 이전 설정과 현재 설정을 비교해서 바뀐 설정을 적용 한다.
{
	if (m_OldConfig.gamma != m_Config.gamma)
	{
		float val = 1.0f;
		
		switch (m_Config.gamma)
		{
			case 0: val = 0.4f;	break;
			case 1: val = 0.7f; break;
			case 2: val = 1.0f; break;
			case 3: val = 1.2f; break;
			case 4: val = 1.4f; break;
		}
		
		CPythonGraphic::Instance().SetGamma(val);
	}

	if (m_OldConfig.is_software_cursor != m_Config.is_software_cursor)
	{
		if (m_Config.is_software_cursor)
			CPythonApplication::Instance().SetCursorMode(CPythonApplication::CURSOR_MODE_SOFTWARE);
		else
			CPythonApplication::Instance().SetCursorMode(CPythonApplication::CURSOR_MODE_HARDWARE);
	}

#ifdef ENABLE_GRAPHICS_POSTPROCESS
	if (CPostProcessManager::InstancePtr())
	{
		CPostProcessManager::Instance().SetEnabled(m_Config.bPostProcess);
		CPostProcessManager::Instance().SetFXAAEnabled(m_Config.bFXAA);
		CPostProcessManager::Instance().SetBloomEnabled(m_Config.bBloom);
		CPostProcessManager::Instance().SetPreset(m_Config.iColorPreset);
	}
#endif

	m_OldConfig = m_Config;

	ChangeSystem();
}

void CPythonSystem::ChangeSystem()
{
	// Shadow
	/*
	if (m_Config.is_shadow)
		CScreen::SetShadowFlag(true);
	else
		CScreen::SetShadowFlag(false);
	*/
	SoundEngine& rkSndMgr = SoundEngine::Instance();
	/*
	float fMusicVolume;
	if (0 == m_Config.music_volume)
		fMusicVolume = 0.0f;
	else
		fMusicVolume= (float)pow(10.0f, (-1.0f + (float)m_Config.music_volume / 5.0f));
		*/
	rkSndMgr.SetMusicVolume(m_Config.music_volume);

	/*
	float fVoiceVolume;
	if (0 == m_Config.voice_volume)
		fVoiceVolume = 0.0f;
	else
		fVoiceVolume = (float)pow(10.0f, (-1.0f + (float)m_Config.voice_volume / 5.0f));
	*/
	rkSndMgr.SetSoundVolume(m_Config.voice_volume);
}

void CPythonSystem::Clear()
{
	SetInterfaceHandler(NULL);
}

CPythonSystem::CPythonSystem()
{
	memset(&m_Config, 0, sizeof(TConfig));

	m_poInterfaceHandler = NULL;

	SetDefaultConfig();

	LoadConfig();

	ChangeSystem();

	if (LoadInterfaceStatus())
		m_isInterfaceConfig = true;
	else
		m_isInterfaceConfig = false;
}

CPythonSystem::~CPythonSystem()
{
	assert(m_poInterfaceHandler==NULL && "CPythonSystem MUST CLEAR!");
}

#ifdef ENABLE_PERFORMANCE_CROWD
int CPythonSystem::GetVisiblePlayerLimit()
{
	return m_Config.iVisiblePlayerLimit;
}

void CPythonSystem::SetVisiblePlayerLimit(int iLimit)
{
	m_Config.iVisiblePlayerLimit = iLimit;
}

bool CPythonSystem::IsHideShopTitles()
{
	return m_Config.bHideShopTitles;
}

void CPythonSystem::SetHideShopTitles(bool bFlag)
{
	m_Config.bHideShopTitles = bFlag;
}

bool CPythonSystem::IsHideShopBodies()
{
	return m_Config.bHideShopBodies;
}

void CPythonSystem::SetHideShopBodies(bool bFlag)
{
	m_Config.bHideShopBodies = bFlag;
}

int CPythonSystem::GetPetVisibility()
{
	return m_Config.iPetVisibility;
}

void CPythonSystem::SetPetVisibility(int iMode)
{
	m_Config.iPetVisibility = iMode;
}

int CPythonSystem::GetEffectLOD()
{
	return m_Config.iEffectLOD;
}

void CPythonSystem::SetEffectLOD(int iLOD)
{
	m_Config.iEffectLOD = iLOD;
}
#endif

#ifdef ENABLE_GRAPHICS_READABILITY
int CPythonSystem::GetDamageStyle()
{
	return m_Config.iDamageStyle;
}

void CPythonSystem::SetDamageStyle(int iStyle)
{
	m_Config.iDamageStyle = iStyle;
}

int CPythonSystem::GetOtherEffectLevel()
{
	return m_Config.iOtherEffectLevel;
}

void CPythonSystem::SetOtherEffectLevel(int iLevel)
{
	m_Config.iOtherEffectLevel = iLevel;
	CActorInstance::SetOtherPlayerEffectLevel(iLevel);
}
#endif
