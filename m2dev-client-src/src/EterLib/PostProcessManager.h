#pragma once

#include "GrpBase.h"
#include "GrpPixelShader.h"
#include "../EterBase/Singleton.h"

#ifdef ENABLE_GRAPHICS_POSTPROCESS

class CPostProcessManager : public CGraphicBase, public CSingleton<CPostProcessManager>
{
	public:
		enum EPreset
		{
			PRESET_NEUTRAL = 0,
			PRESET_VIBRANT = 1,
			PRESET_WARM_DESERT = 2,
			PRESET_COLD_SNOW = 3,
			PRESET_DARK_DUNGEON = 4,
			PRESET_CINEMATIC = 5,
			PRESET_MAX_NUM
		};

		struct SVertex
		{
			float x, y, z, rhw;
			float u, v;
		};

	public:
		CPostProcessManager();
		virtual ~CPostProcessManager();

		void Initialize();
		void Destroy();

		bool Create(UINT uWidth, UINT uHeight);
		void ReleaseDeviceObjects();
		void RestoreDeviceObjects();
		void OnResize(UINT uWidth, UINT uHeight);

		bool BeginScene();
		void EndScene();

		// Master toggle & sub-effect flags
		void SetEnabled(bool bEnable);
		bool IsEnabled() const { return m_bEnabled; }

		void SetFXAAEnabled(bool bEnable);
		bool IsFXAAEnabled() const { return m_bFXAAEnabled; }

		void SetBloomEnabled(bool bEnable);
		bool IsBloomEnabled() const { return m_bBloomEnabled; }

		void SetTonemapEnabled(bool bEnable);
		bool IsTonemapEnabled() const { return m_bTonemapEnabled; }

		void SetVignetteEnabled(bool bEnable);
		bool IsVignetteEnabled() const { return m_bVignetteEnabled; }

		// Presets & parameters
		void SetPreset(int iPreset);
		int GetPreset() const { return m_iPreset; }

		void SetBloomParams(float fThreshold, float fIntensity);
		void SetVignetteParams(float fStrength, float fRadius);
		void SetColorAdjustParams(float fBrightness, float fContrast, float fSaturation);
		void SetColorTint(float r, float g, float b, float fExposure = 1.0f);

	protected:
		bool CompileShader();

	protected:
		bool					m_bEnabled;
		bool					m_bFXAAEnabled;
		bool					m_bBloomEnabled;
		bool					m_bTonemapEnabled;
		bool					m_bVignetteEnabled;

		int						m_iPreset;

		float					m_fBloomThreshold;
		float					m_fBloomIntensity;
		float					m_fVignetteStrength;
		float					m_fVignetteRadius;
		float					m_fBrightness;
		float					m_fContrast;
		float					m_fSaturation;
		float					m_fExposure;
		D3DXVECTOR3				m_vColorTint;

		UINT					m_uWidth;
		UINT					m_uHeight;

		bool					m_bSceneBegun;

		LPDIRECT3DTEXTURE9		m_lpSceneTexture;
		LPDIRECT3DSURFACE9		m_lpSceneSurface;
		LPDIRECT3DSURFACE9		m_lpBackupRenderTarget;

		CPixelShader			m_pixelShader;
};

#endif
