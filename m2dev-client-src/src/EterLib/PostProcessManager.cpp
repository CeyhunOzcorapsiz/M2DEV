#include "StdAfx.h"
#include "PostProcessManager.h"
#include "StateManager.h"

#ifdef ENABLE_GRAPHICS_POSTPROCESS

#ifndef SAFE_RELEASE
#define SAFE_RELEASE(p) { if (p) { (p)->Release(); (p) = nullptr; } }
#endif

#define D3DFVF_POSTPROCESS_VERTEX (D3DFVF_XYZRHW | D3DFVF_TEX1)

static const char* s_szPostProcessHLSL =
"sampler2D sScene : register(s0);\n"
"float4 c_TexelSize   : register(c0);\n" // (1/w, 1/h, w, h)
"float4 c_Flags       : register(c1);\n" // (FXAA, Bloom, Tonemap, Vignette)
"float4 c_BloomParams : register(c2);\n" // (threshold, intensity, vignetteStrength, vignetteRadius)
"float4 c_ColorAdjust : register(c3);\n" // (brightness, contrast, saturation, unused)
"float4 c_TintExposure: register(c4);\n" // (tint.r, tint.g, tint.b, exposure)
"\n"
"float RGBToLuma(float3 rgb)\n"
"{\n"
"    return dot(rgb, float3(0.299, 0.587, 0.114));\n"
"}\n"
"\n"
"float3 ApplyFXAA(float2 uv)\n"
"{\n"
"    float2 texel = c_TexelSize.xy;\n"
"    float3 rgbM = tex2D(sScene, uv).rgb;\n"
"    float lumaM = RGBToLuma(rgbM);\n"
"\n"
"    float lumaNW = RGBToLuma(tex2D(sScene, uv + float2(-texel.x, -texel.y)).rgb);\n"
"    float lumaNE = RGBToLuma(tex2D(sScene, uv + float2( texel.x, -texel.y)).rgb);\n"
"    float lumaSW = RGBToLuma(tex2D(sScene, uv + float2(-texel.x,  texel.y)).rgb);\n"
"    float lumaSE = RGBToLuma(tex2D(sScene, uv + float2( texel.x,  texel.y)).rgb);\n"
"\n"
"    float lumaMin = min(lumaM, min(min(lumaNW, lumaNE), min(lumaSW, lumaSE)));\n"
"    float lumaMax = max(lumaM, max(max(lumaNW, lumaNE), max(lumaSW, lumaSE)));\n"
"    float lumaRange = lumaMax - lumaMin;\n"
"\n"
"    if (lumaRange < max(0.04, lumaMax * 0.125))\n"
"        return rgbM;\n"
"\n"
"    float2 dir;\n"
"    dir.x = -((lumaNW + lumaNE) - (lumaSW + lumaSE));\n"
"    dir.y =  ((lumaNW + lumaSW) - (lumaNE + lumaSE));\n"
"\n"
"    float dirReduce = max((lumaNW + lumaNE + lumaSW + lumaSE) * 0.25 * 0.03125, 0.0078125);\n"
"    float rcpDirMin = 1.0 / (min(abs(dir.x), abs(dir.y)) + dirReduce);\n"
"    dir = min(float2(8.0, 8.0), max(float2(-8.0, -8.0), dir * rcpDirMin)) * texel;\n"
"\n"
"    float3 rgbA = 0.5 * (\n"
"        tex2D(sScene, uv + dir * (1.0 / 3.0 - 0.5)).rgb +\n"
"        tex2D(sScene, uv + dir * (2.0 / 3.0 - 0.5)).rgb);\n"
"    float3 rgbB = rgbA * 0.5 + 0.25 * (\n"
"        tex2D(sScene, uv + dir * -0.5).rgb +\n"
"        tex2D(sScene, uv + dir *  0.5).rgb);\n"
"\n"
"    float lumaB = RGBToLuma(rgbB);\n"
"    if ((lumaB < lumaMin) || (lumaB > lumaMax))\n"
"        return rgbA;\n"
"    return rgbB;\n"
"}\n"
"\n"
"float3 SampleBloom(float2 uv)\n"
"{\n"
"    float2 texel = c_TexelSize.xy * 2.5;\n"
"    float3 bloomSum = float3(0.0, 0.0, 0.0);\n"
"    float threshold = c_BloomParams.x;\n"
"\n"
"    float2 offsets[8] = {\n"
"        float2(-1, -1), float2(0, -1), float2(1, -1),\n"
"        float2(-1,  0),                float2(1,  0),\n"
"        float2(-1,  1), float2(0,  1), float2(1,  1)\n"
"    };\n"
"\n"
"    for (int i = 0; i < 8; ++i)\n"
"    {\n"
"        float3 sampleCol = tex2D(sScene, uv + offsets[i] * texel).rgb;\n"
"        float luma = RGBToLuma(sampleCol);\n"
"        if (luma > threshold)\n"
"        {\n"
"            bloomSum += (sampleCol - threshold) * (1.0 / (1.0 - threshold + 0.001));\n"
"        }\n"
"    }\n"
"    return bloomSum * 0.125 * c_BloomParams.y;\n"
"}\n"
"\n"
"float4 main(float2 uv : TEXCOORD0) : COLOR0\n"
"{\n"
"    float3 color;\n"
"    if (c_Flags.x > 0.5)\n"
"        color = ApplyFXAA(uv);\n"
"    else\n"
"        color = tex2D(sScene, uv).rgb;\n"
"\n"
"    if (c_Flags.y > 0.5)\n"
"    {\n"
"        float3 bloom = SampleBloom(uv);\n"
"        color += bloom;\n"
"    }\n"
"\n"
"    color *= c_TintExposure.w;\n"
"\n"
"    if (c_Flags.z > 0.5)\n"
"    {\n"
"        float a = 2.51;\n"
"        float b = 0.03;\n"
"        float c = 2.43;\n"
"        float d = 0.59;\n"
"        float e = 0.14;\n"
"        color = saturate((color * (a * color + b)) / (color * (c * color + d) + e));\n"
"    }\n"
"\n"
"    color *= c_TintExposure.rgb;\n"
"\n"
"    float contrast = c_ColorAdjust.y;\n"
"    color = saturate(((color - 0.5) * contrast) + 0.5);\n"
"\n"
"    float sat = c_ColorAdjust.z;\n"
"    float luma = RGBToLuma(color);\n"
"    color = saturate(lerp(float3(luma, luma, luma), color, sat));\n"
"\n"
"    if (c_Flags.w > 0.5)\n"
"    {\n"
"        float2 coord = (uv - 0.5) * 2.0;\n"
"        float dist = length(coord);\n"
"        float v = smoothstep(c_BloomParams.w, 1.414, dist);\n"
"        color *= lerp(1.0, 1.0 - c_BloomParams.z, v);\n"
"    }\n"
"\n"
"    return float4(color, 1.0);\n"
"}\n";

CPostProcessManager::CPostProcessManager()
{
	Initialize();
}

CPostProcessManager::~CPostProcessManager()
{
	Destroy();
}

void CPostProcessManager::Initialize()
{
	m_bEnabled = true;
	m_bFXAAEnabled = true;
	m_bBloomEnabled = true;
	m_bTonemapEnabled = true;
	m_bVignetteEnabled = true;

	m_iPreset = PRESET_VIBRANT;

	m_fBloomThreshold = 0.75f;
	m_fBloomIntensity = 0.35f;
	m_fVignetteStrength = 0.22f;
	m_fVignetteRadius = 0.85f;
	m_fBrightness = 1.0f;
	m_fContrast = 1.06f;
	m_fSaturation = 1.10f;
	m_fExposure = 1.0f;
	m_vColorTint = D3DXVECTOR3(1.02f, 1.01f, 1.0f);

	m_uWidth = 0;
	m_uHeight = 0;

	m_bSceneBegun = false;

	m_lpSceneTexture = nullptr;
	m_lpSceneSurface = nullptr;
	m_lpBackupRenderTarget = nullptr;
}

void CPostProcessManager::Destroy()
{
	ReleaseDeviceObjects();
	m_pixelShader.Destroy();
	Initialize();
}

bool CPostProcessManager::CompileShader()
{
	if (m_pixelShader.IsValid())
		return true;

	if (!ms_lpd3dDevice)
		return false;

	return m_pixelShader.CreateFromHLSLString(s_szPostProcessHLSL, "main", "ps_3_0");
}

bool CPostProcessManager::Create(UINT uWidth, UINT uHeight)
{
	if (!ms_lpd3dDevice)
		return false;

	if (uWidth == 0 || uHeight == 0)
		return false;

	m_uWidth = uWidth;
	m_uHeight = uHeight;

	ReleaseDeviceObjects();

	HRESULT hr = D3DXCreateTexture(
		ms_lpd3dDevice,
		m_uWidth,
		m_uHeight,
		1,
		D3DUSAGE_RENDERTARGET,
		D3DFMT_A8R8G8B8,
		D3DPOOL_DEFAULT,
		&m_lpSceneTexture
	);

	if (FAILED(hr))
	{
		TraceError("CPostProcessManager::Create: Failed to create texture (%u x %u), hr=0x%08X", m_uWidth, m_uHeight, hr);
		return false;
	}

	hr = m_lpSceneTexture->GetSurfaceLevel(0, &m_lpSceneSurface);
	if (FAILED(hr) || !m_lpSceneSurface)
	{
		TraceError("CPostProcessManager::Create: Failed to get surface level 0, hr=0x%08X", hr);
		ReleaseDeviceObjects();
		return false;
	}

	CompileShader();
	return true;
}

void CPostProcessManager::ReleaseDeviceObjects()
{
	if (m_lpSceneSurface)
	{
		m_lpSceneSurface->Release();
		m_lpSceneSurface = nullptr;
	}

	if (m_lpSceneTexture)
	{
		m_lpSceneTexture->Release();
		m_lpSceneTexture = nullptr;
	}

	if (m_lpBackupRenderTarget)
	{
		m_lpBackupRenderTarget->Release();
		m_lpBackupRenderTarget = nullptr;
	}

	m_bSceneBegun = false;
}

void CPostProcessManager::RestoreDeviceObjects()
{
	if (m_uWidth > 0 && m_uHeight > 0)
	{
		Create(m_uWidth, m_uHeight);
	}
}

void CPostProcessManager::OnResize(UINT uWidth, UINT uHeight)
{
	if (uWidth == 0 || uHeight == 0)
		return;

	if (m_uWidth == uWidth && m_uHeight == uHeight && m_lpSceneTexture)
		return;

	Create(uWidth, uHeight);
}

bool CPostProcessManager::BeginScene()
{
	if (!m_bEnabled || !ms_lpd3dDevice)
		return false;

	if (!m_lpSceneSurface || !m_pixelShader.IsValid())
	{
		if (!CompileShader() || !m_lpSceneSurface)
			return false;
	}

	if (m_bSceneBegun)
		return false;

	// The scene texture is single-sampled and sized at creation: with an anti-aliased back
	// buffer (multisampled depth-stencil) or after a resize it cannot be a render target with
	// the current depth buffer, so the frame is drawn directly instead of going black.
	if (ms_d3dPresentParameter.MultiSampleType != D3DMULTISAMPLE_NONE)
		return false;
	if (m_uWidth != static_cast<UINT>(ms_iWidth) || m_uHeight != static_cast<UINT>(ms_iHeight))
	{
		if (ms_iWidth <= 0 || ms_iHeight <= 0 || !Create(static_cast<UINT>(ms_iWidth), static_cast<UINT>(ms_iHeight)))
			return false;
	}

	HRESULT hr = ms_lpd3dDevice->GetRenderTarget(0, &m_lpBackupRenderTarget);
	if (FAILED(hr))
		return false;

	hr = ms_lpd3dDevice->SetRenderTarget(0, m_lpSceneSurface);
	if (FAILED(hr))
	{
		SAFE_RELEASE(m_lpBackupRenderTarget);
		return false;
	}

	ms_lpd3dDevice->Clear(0, nullptr, D3DCLEAR_TARGET, 0x00000000, 1.0f, 0);
	m_bSceneBegun = true;
	return true;
}

void CPostProcessManager::EndScene()
{
	if (!m_bSceneBegun || !ms_lpd3dDevice || !m_lpBackupRenderTarget)
		return;

	m_bSceneBegun = false;

	ms_lpd3dDevice->SetRenderTarget(0, m_lpBackupRenderTarget);
	SAFE_RELEASE(m_lpBackupRenderTarget);

	if (!m_lpSceneTexture || !m_pixelShader.IsValid())
		return;

	float w = (float)m_uWidth;
	float h = (float)m_uHeight;

	SVertex vertices[4] = {
		{ -0.5f,     -0.5f,     0.0f, 1.0f, 0.0f, 0.0f },
		{ w - 0.5f,  -0.5f,     0.0f, 1.0f, 1.0f, 0.0f },
		{ -0.5f,     h - 0.5f,  0.0f, 1.0f, 0.0f, 1.0f },
		{ w - 0.5f,  h - 0.5f,  0.0f, 1.0f, 1.0f, 1.0f }
	};

	STATEMANAGER.SaveRenderState(D3DRS_ZENABLE, FALSE);
	STATEMANAGER.SaveRenderState(D3DRS_ZWRITEENABLE, FALSE);
	STATEMANAGER.SaveRenderState(D3DRS_ALPHABLENDENABLE, FALSE);
	STATEMANAGER.SaveRenderState(D3DRS_CULLMODE, D3DCULL_NONE);
	STATEMANAGER.SaveRenderState(D3DRS_LIGHTING, FALSE);

	STATEMANAGER.SetTexture(0, m_lpSceneTexture);
	STATEMANAGER.SetSamplerState(0, D3DSAMP_MINFILTER, D3DTEXF_LINEAR);
	STATEMANAGER.SetSamplerState(0, D3DSAMP_MAGFILTER, D3DTEXF_LINEAR);
	STATEMANAGER.SetSamplerState(0, D3DSAMP_ADDRESSU, D3DTADDRESS_CLAMP);
	STATEMANAGER.SetSamplerState(0, D3DSAMP_ADDRESSV, D3DTADDRESS_CLAMP);

	m_pixelShader.Set();

	float c0[4] = { 1.0f / w, 1.0f / h, w, h };
	float c1[4] = {
		m_bFXAAEnabled ? 1.0f : 0.0f,
		m_bBloomEnabled ? 1.0f : 0.0f,
		m_bTonemapEnabled ? 1.0f : 0.0f,
		m_bVignetteEnabled ? 1.0f : 0.0f
	};
	float c2[4] = { m_fBloomThreshold, m_fBloomIntensity, m_fVignetteStrength, m_fVignetteRadius };
	float c3[4] = { m_fBrightness, m_fContrast, m_fSaturation, 0.0f };
	float c4[4] = { m_vColorTint.x, m_vColorTint.y, m_vColorTint.z, m_fExposure };

	STATEMANAGER.SetPixelShaderConstant(0, c0, 1);
	STATEMANAGER.SetPixelShaderConstant(1, c1, 1);
	STATEMANAGER.SetPixelShaderConstant(2, c2, 1);
	STATEMANAGER.SetPixelShaderConstant(3, c3, 1);
	STATEMANAGER.SetPixelShaderConstant(4, c4, 1);

	STATEMANAGER.SetFVF(D3DFVF_POSTPROCESS_VERTEX);
	STATEMANAGER.DrawPrimitiveUP(D3DPT_TRIANGLESTRIP, 2, vertices, sizeof(SVertex));

	m_pixelShader.Reset();
	STATEMANAGER.SetTexture(0, nullptr);

	STATEMANAGER.RestoreRenderState(D3DRS_ZENABLE);
	STATEMANAGER.RestoreRenderState(D3DRS_ZWRITEENABLE);
	STATEMANAGER.RestoreRenderState(D3DRS_ALPHABLENDENABLE);
	STATEMANAGER.RestoreRenderState(D3DRS_CULLMODE);
	STATEMANAGER.RestoreRenderState(D3DRS_LIGHTING);
}

void CPostProcessManager::SetEnabled(bool bEnable)
{
	m_bEnabled = bEnable;
}

void CPostProcessManager::SetFXAAEnabled(bool bEnable)
{
	m_bFXAAEnabled = bEnable;
}

void CPostProcessManager::SetBloomEnabled(bool bEnable)
{
	m_bBloomEnabled = bEnable;
}

void CPostProcessManager::SetTonemapEnabled(bool bEnable)
{
	m_bTonemapEnabled = bEnable;
}

void CPostProcessManager::SetVignetteEnabled(bool bEnable)
{
	m_bVignetteEnabled = bEnable;
}

void CPostProcessManager::SetPreset(int iPreset)
{
	if (iPreset < 0 || iPreset >= PRESET_MAX_NUM)
		iPreset = PRESET_VIBRANT;

	m_iPreset = iPreset;

	switch (m_iPreset)
	{
		case PRESET_NEUTRAL:
			m_vColorTint = D3DXVECTOR3(1.0f, 1.0f, 1.0f);
			m_fContrast = 1.0f;
			m_fSaturation = 1.0f;
			m_fVignetteStrength = 0.15f;
			m_fBloomIntensity = 0.25f;
			break;

		case PRESET_VIBRANT:
			m_vColorTint = D3DXVECTOR3(1.02f, 1.01f, 1.0f);
			m_fContrast = 1.08f;
			m_fSaturation = 1.15f;
			m_fVignetteStrength = 0.22f;
			m_fBloomIntensity = 0.35f;
			break;

		case PRESET_WARM_DESERT:
			m_vColorTint = D3DXVECTOR3(1.08f, 1.02f, 0.94f);
			m_fContrast = 1.06f;
			m_fSaturation = 1.12f;
			m_fVignetteStrength = 0.25f;
			m_fBloomIntensity = 0.40f;
			break;

		case PRESET_COLD_SNOW:
			m_vColorTint = D3DXVECTOR3(0.95f, 1.02f, 1.10f);
			m_fContrast = 1.08f;
			m_fSaturation = 1.02f;
			m_fVignetteStrength = 0.20f;
			m_fBloomIntensity = 0.38f;
			break;

		case PRESET_DARK_DUNGEON:
			m_vColorTint = D3DXVECTOR3(0.92f, 0.95f, 1.02f);
			m_fContrast = 1.16f;
			m_fSaturation = 0.92f;
			m_fVignetteStrength = 0.42f;
			m_fBloomIntensity = 0.30f;
			break;

		case PRESET_CINEMATIC:
			m_vColorTint = D3DXVECTOR3(1.03f, 1.0f, 0.97f);
			m_fContrast = 1.12f;
			m_fSaturation = 1.06f;
			m_fVignetteStrength = 0.32f;
			m_fBloomIntensity = 0.35f;
			break;
	}
}

void CPostProcessManager::SetBloomParams(float fThreshold, float fIntensity)
{
	m_fBloomThreshold = fThreshold;
	m_fBloomIntensity = fIntensity;
}

void CPostProcessManager::SetVignetteParams(float fStrength, float fRadius)
{
	m_fVignetteStrength = fStrength;
	m_fVignetteRadius = fRadius;
}

void CPostProcessManager::SetColorAdjustParams(float fBrightness, float fContrast, float fSaturation)
{
	m_fBrightness = fBrightness;
	m_fContrast = fContrast;
	m_fSaturation = fSaturation;
}

void CPostProcessManager::SetColorTint(float r, float g, float b, float fExposure)
{
	m_vColorTint = D3DXVECTOR3(r, g, b);
	m_fExposure = fExposure;
}

#endif
