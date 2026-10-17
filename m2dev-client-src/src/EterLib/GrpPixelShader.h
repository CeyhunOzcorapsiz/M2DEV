#pragma once

#include "GrpBase.h"

class CPixelShader : public CGraphicBase
{
	public:
		CPixelShader();
		virtual ~CPixelShader();

		void Destroy();
		bool CreateFromDiskFile(const char* c_szFileName);
		bool CreateFromHLSLString(const char* szSource, const char* szEntryPoint = "main", const char* szProfile = "ps_3_0");
		bool CreateFromHLSLFile(const char* c_szFileName, const char* szEntryPoint = "main", const char* szProfile = "ps_3_0");

		void Set();
		void Reset();
		bool IsValid() const { return m_handle != nullptr; }
		LPDIRECT3DPIXELSHADER9 GetHandle() const { return m_handle; }

	protected:
		void Initialize();

	protected:
		LPDIRECT3DPIXELSHADER9 m_handle;
};
