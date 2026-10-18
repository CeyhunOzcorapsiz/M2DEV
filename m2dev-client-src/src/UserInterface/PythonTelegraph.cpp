#include "StdAfx.h"
#include "PythonTelegraph.h"
#include "PythonBackground.h"
#include "EterPythonLib/PythonGraphic.h"
#include "EterLib/StateManager.h"
#include <cmath>

struct STelegraphVertex
{
	float x, y, z;
	DWORD color;
};

#define D3DFVF_TELEGRAPHVERTEX (D3DFVF_XYZ | D3DFVF_DIFFUSE)

CPythonTelegraph::CPythonTelegraph() : m_dwNextID(1)
{
	m_kTelegraphs.clear();
}

CPythonTelegraph::~CPythonTelegraph()
{
	Clear();
}

void CPythonTelegraph::Clear()
{
	m_kTelegraphs.clear();
}

DWORD CPythonTelegraph::AddTelegraph(ETelegraphType eType, float fx, float fy, float fz, float fParam1, float fParam2, DWORD dwDurationMs, DWORD dwColor)
{
	STelegraph tele;
	tele.dwID = m_dwNextID++;
	tele.eType = eType;
	tele.v3Center = D3DXVECTOR3(fx, fy, fz);
	tele.fRadius = fParam1;
	tele.fAngle = fParam2;
	tele.fWidth = fParam2;
	tele.dwStartTime = CTimer::Instance().GetCurrentMillisecond();
	tele.dwDurationMs = dwDurationMs > 0 ? dwDurationMs : 1500;
	tele.color = D3DXCOLOR(dwColor);

	m_kTelegraphs.push_back(tele);
	return tele.dwID;
}

DWORD CPythonTelegraph::AddCircleTelegraph(DWORD dwID, float fx, float fy, float fRadius, DWORD dwDurationMs, D3DXCOLOR color)
{
	float fz = CPythonBackground::Instance().GetHeight(fx, fy) + 3.0f;
	STelegraph tele;
	tele.dwID = dwID != 0 ? dwID : m_dwNextID++;
	tele.eType = TYPE_CIRCLE;
	tele.v3Center = D3DXVECTOR3(fx, fy, fz);
	tele.fRadius = fRadius;
	tele.fAngle = 0.0f;
	tele.fWidth = 0.0f;
	tele.dwStartTime = CTimer::Instance().GetCurrentMillisecond();
	tele.dwDurationMs = dwDurationMs > 0 ? dwDurationMs : 1500;
	tele.color = color;
	m_kTelegraphs.push_back(tele);
	return tele.dwID;
}

DWORD CPythonTelegraph::AddConeTelegraph(DWORD dwID, float fx, float fy, float fAngleDeg, float fFovDeg, float fLength, DWORD dwDurationMs, D3DXCOLOR color)
{
	float fz = CPythonBackground::Instance().GetHeight(fx, fy) + 3.0f;
	STelegraph tele;
	tele.dwID = dwID != 0 ? dwID : m_dwNextID++;
	tele.eType = TYPE_CONE;
	tele.v3Center = D3DXVECTOR3(fx, fy, fz);
	tele.fRadius = fLength;
	tele.fAngle = fAngleDeg;
	tele.fWidth = fFovDeg;
	tele.dwStartTime = CTimer::Instance().GetCurrentMillisecond();
	tele.dwDurationMs = dwDurationMs > 0 ? dwDurationMs : 1500;
	tele.color = color;
	m_kTelegraphs.push_back(tele);
	return tele.dwID;
}

DWORD CPythonTelegraph::AddRectTelegraph(DWORD dwID, float fx, float fy, float fAngleDeg, float fWidth, float fLength, DWORD dwDurationMs, D3DXCOLOR color)
{
	float fz = CPythonBackground::Instance().GetHeight(fx, fy) + 3.0f;
	STelegraph tele;
	tele.dwID = dwID != 0 ? dwID : m_dwNextID++;
	tele.eType = TYPE_RECTANGLE;
	tele.v3Center = D3DXVECTOR3(fx, fy, fz);
	tele.fRadius = fLength;
	tele.fAngle = fAngleDeg;
	tele.fWidth = fWidth;
	tele.dwStartTime = CTimer::Instance().GetCurrentMillisecond();
	tele.dwDurationMs = dwDurationMs > 0 ? dwDurationMs : 1500;
	tele.color = color;
	m_kTelegraphs.push_back(tele);
	return tele.dwID;
}

void CPythonTelegraph::RemoveTelegraph(DWORD dwID)
{
	for (auto it = m_kTelegraphs.begin(); it != m_kTelegraphs.end(); ++it)
	{
		if (it->dwID == dwID)
		{
			m_kTelegraphs.erase(it);
			return;
		}
	}
}

void CPythonTelegraph::Update()
{
	DWORD dwNow = CTimer::Instance().GetCurrentMillisecond();
	for (auto it = m_kTelegraphs.begin(); it != m_kTelegraphs.end(); )
	{
		// Keep alive for 150ms after duration for explosion flash
		if (dwNow > it->dwStartTime + it->dwDurationMs + 150)
		{
			it = m_kTelegraphs.erase(it);
		}
		else
		{
			++it;
		}
	}
}

// x, y are server pixel coordinates (terrain height lookups use them); vertices use world y = -y.
static float GetGroundZ(float x, float y, float fDefaultZ)
{
	CPythonBackground& rkBg = CPythonBackground::Instance();
	float fHeight = rkBg.GetHeight(x, y);
	if (fHeight > -40000.0f)
		return fHeight + 3.0f;
	return fDefaultZ + 3.0f;
}

void CPythonTelegraph::RenderCircle(const STelegraph& rTele, float fProgress)
{
	LPDIRECT3DDEVICE9 lpD3DDev = STATEMANAGER.GetDevice();
	if (!lpD3DDev)
		return;

	const int iSegments = 36;
	const float fStep = (2.0f * D3DX_PI) / float(iSegments);

	// 1. Expanding inner fill
	if (fProgress > 0.01f)
	{
		float fCurRadius = rTele.fRadius * fProgress;
		STelegraphVertex vertices[38];

		float fCenterZ = GetGroundZ(rTele.v3Center.x, rTele.v3Center.y, rTele.v3Center.z);
		DWORD dwFillColor = (DWORD)D3DCOLOR_ARGB(
			BYTE(rTele.color.a * 140.0f * (0.4f + 0.6f * fProgress)),
			BYTE(rTele.color.r * 255.0f),
			BYTE(rTele.color.g * 255.0f),
			BYTE(rTele.color.b * 255.0f)
		);

		vertices[0].x = rTele.v3Center.x;
		vertices[0].y = -rTele.v3Center.y;
		vertices[0].z = fCenterZ;
		vertices[0].color = dwFillColor;

		for (int i = 0; i <= iSegments; ++i)
		{
			float fAngle = float(i) * fStep;
			float px = rTele.v3Center.x + cosf(fAngle) * fCurRadius;
			float py = rTele.v3Center.y + sinf(fAngle) * fCurRadius;
			float pz = GetGroundZ(px, py, rTele.v3Center.z);

			vertices[i + 1].x = px;
			vertices[i + 1].y = -py;
			vertices[i + 1].z = pz;
			vertices[i + 1].color = dwFillColor;
		}

		lpD3DDev->DrawPrimitiveUP(D3DPT_TRIANGLEFAN, iSegments, vertices, sizeof(STelegraphVertex));
	}

	// 2. Outer boundary ring
	{
		STelegraphVertex ringVerts[37];
		float fPulse = 0.8f + 0.2f * sinf(float(CTimer::Instance().GetCurrentMillisecond()) * 0.008f);
		DWORD dwRingColor = (DWORD)D3DCOLOR_ARGB(
			BYTE(220.0f * fPulse),
			255, 40, 40
		);

		for (int i = 0; i <= iSegments; ++i)
		{
			float fAngle = float(i) * fStep;
			float px = rTele.v3Center.x + cosf(fAngle) * rTele.fRadius;
			float py = rTele.v3Center.y + sinf(fAngle) * rTele.fRadius;
			float pz = GetGroundZ(px, py, rTele.v3Center.z);

			ringVerts[i].x = px;
			ringVerts[i].y = -py;
			ringVerts[i].z = pz;
			ringVerts[i].color = dwRingColor;
		}

		lpD3DDev->DrawPrimitiveUP(D3DPT_LINESTRIP, iSegments, ringVerts, sizeof(STelegraphVertex));
	}
}

void CPythonTelegraph::RenderCone(const STelegraph& rTele, float fProgress)
{
	LPDIRECT3DDEVICE9 lpD3DDev = STATEMANAGER.GetDevice();
	if (!lpD3DDev)
		return;

	const int iSegments = 24;
	float fHalfAngleRad = (rTele.fAngle * 0.5f) * (D3DX_PI / 180.0f);
	float fDirAngleRad = 0.0f; // facing direction
	float fStartAngle = fDirAngleRad - fHalfAngleRad;
	float fStep = (rTele.fAngle * (D3DX_PI / 180.0f)) / float(iSegments);

	// Expanding fill
	if (fProgress > 0.01f)
	{
		float fCurRadius = rTele.fRadius * fProgress;
		STelegraphVertex vertices[26];

		float fCenterZ = GetGroundZ(rTele.v3Center.x, rTele.v3Center.y, rTele.v3Center.z);
		DWORD dwFillColor = (DWORD)D3DCOLOR_ARGB(
			BYTE(rTele.color.a * 150.0f * (0.4f + 0.6f * fProgress)),
			BYTE(rTele.color.r * 255.0f),
			BYTE(rTele.color.g * 255.0f),
			BYTE(rTele.color.b * 255.0f)
		);

		vertices[0].x = rTele.v3Center.x;
		vertices[0].y = -rTele.v3Center.y;
		vertices[0].z = fCenterZ;
		vertices[0].color = dwFillColor;

		for (int i = 0; i <= iSegments; ++i)
		{
			float fA = fStartAngle + float(i) * fStep;
			float px = rTele.v3Center.x + cosf(fA) * fCurRadius;
			float py = rTele.v3Center.y + sinf(fA) * fCurRadius;
			float pz = GetGroundZ(px, py, rTele.v3Center.z);

			vertices[i + 1].x = px;
			vertices[i + 1].y = -py;
			vertices[i + 1].z = pz;
			vertices[i + 1].color = dwFillColor;
		}

		lpD3DDev->DrawPrimitiveUP(D3DPT_TRIANGLEFAN, iSegments, vertices, sizeof(STelegraphVertex));
	}

	// Boundary lines
	{
		STelegraphVertex lineVerts[27];
		DWORD dwBorderColor = (DWORD)D3DCOLOR_ARGB(230, 255, 60, 40);

		float fCenterZ = GetGroundZ(rTele.v3Center.x, rTele.v3Center.y, rTele.v3Center.z);
		lineVerts[0].x = rTele.v3Center.x;
		lineVerts[0].y = -rTele.v3Center.y;
		lineVerts[0].z = fCenterZ;
		lineVerts[0].color = dwBorderColor;

		for (int i = 0; i <= iSegments; ++i)
		{
			float fA = fStartAngle + float(i) * fStep;
			float px = rTele.v3Center.x + cosf(fA) * rTele.fRadius;
			float py = rTele.v3Center.y + sinf(fA) * rTele.fRadius;
			float pz = GetGroundZ(px, py, rTele.v3Center.z);

			lineVerts[i + 1].x = px;
			lineVerts[i + 1].y = -py;
			lineVerts[i + 1].z = pz;
			lineVerts[i + 1].color = dwBorderColor;
		}

		lineVerts[iSegments + 2] = lineVerts[0];
		lpD3DDev->DrawPrimitiveUP(D3DPT_LINESTRIP, iSegments + 2, lineVerts, sizeof(STelegraphVertex));
	}
}

void CPythonTelegraph::RenderRect(const STelegraph& rTele, float fProgress)
{
	LPDIRECT3DDEVICE9 lpD3DDev = STATEMANAGER.GetDevice();
	if (!lpD3DDev)
		return;

	float fHalfW = rTele.fWidth * 0.5f;
	float fLen = rTele.fRadius;
	float fRotRad = rTele.fAngle * (D3DX_PI / 180.0f);

	float fCos = cosf(fRotRad);
	float fSin = sinf(fRotRad);

	auto TransformPoint = [&](float lx, float ly, STelegraphVertex& outV, DWORD color) {
		float rx = rTele.v3Center.x + (lx * fCos - ly * fSin);
		float ry = rTele.v3Center.y + (lx * fSin + ly * fCos);
		outV.x = rx;
		outV.y = -ry;
		outV.z = GetGroundZ(rx, ry, rTele.v3Center.z);
		outV.color = color;
	};

	// Expanding fill
	if (fProgress > 0.01f)
	{
		float fCurLen = fLen * fProgress;
		DWORD dwFillColor = (DWORD)D3DCOLOR_ARGB(
			BYTE(rTele.color.a * 140.0f * (0.4f + 0.6f * fProgress)),
			BYTE(rTele.color.r * 255.0f),
			BYTE(rTele.color.g * 255.0f),
			BYTE(rTele.color.b * 255.0f)
		);

		STelegraphVertex fillVerts[4];
		TransformPoint(-fHalfW, 0.0f, fillVerts[0], dwFillColor);
		TransformPoint(fHalfW, 0.0f, fillVerts[1], dwFillColor);
		TransformPoint(fHalfW, fCurLen, fillVerts[2], dwFillColor);
		TransformPoint(-fHalfW, fCurLen, fillVerts[3], dwFillColor);

		STelegraphVertex triVerts[6] = {
			fillVerts[0], fillVerts[1], fillVerts[2],
			fillVerts[0], fillVerts[2], fillVerts[3]
		};

		lpD3DDev->DrawPrimitiveUP(D3DPT_TRIANGLELIST, 2, triVerts, sizeof(STelegraphVertex));
	}

	// Boundary lines
	{
		DWORD dwBorderColor = (DWORD)D3DCOLOR_ARGB(230, 255, 50, 50);
		STelegraphVertex boxVerts[5];
		TransformPoint(-fHalfW, 0.0f, boxVerts[0], dwBorderColor);
		TransformPoint(fHalfW, 0.0f, boxVerts[1], dwBorderColor);
		TransformPoint(fHalfW, fLen, boxVerts[2], dwBorderColor);
		TransformPoint(-fHalfW, fLen, boxVerts[3], dwBorderColor);
		boxVerts[4] = boxVerts[0];

		lpD3DDev->DrawPrimitiveUP(D3DPT_LINESTRIP, 4, boxVerts, sizeof(STelegraphVertex));
	}
}

void CPythonTelegraph::Render()
{
	if (m_kTelegraphs.empty())
		return;

	LPDIRECT3DDEVICE9 lpD3DDev = STATEMANAGER.GetDevice();
	if (!lpD3DDev)
		return;

	STATEMANAGER.SaveRenderState(D3DRS_ALPHABLENDENABLE, TRUE);
	STATEMANAGER.SaveRenderState(D3DRS_SRCBLEND, D3DBLEND_SRCALPHA);
	STATEMANAGER.SaveRenderState(D3DRS_DESTBLEND, D3DBLEND_INVSRCALPHA);
	STATEMANAGER.SaveRenderState(D3DRS_ZWRITEENABLE, FALSE);
	STATEMANAGER.SaveRenderState(D3DRS_CULLMODE, D3DCULL_NONE);
	STATEMANAGER.SaveRenderState(D3DRS_LIGHTING, FALSE);

	STATEMANAGER.SetTexture(0, NULL);
	STATEMANAGER.SetFVF(D3DFVF_TELEGRAPHVERTEX);

	DWORD dwNow = CTimer::Instance().GetCurrentMillisecond();

	for (size_t i = 0; i < m_kTelegraphs.size(); ++i)
	{
		const STelegraph& tele = m_kTelegraphs[i];
		DWORD dwElapsed = dwNow >= tele.dwStartTime ? (dwNow - tele.dwStartTime) : 0;
		float fProgress = fMIN(1.0f, float(dwElapsed) / float(tele.dwDurationMs));

		switch (tele.eType)
		{
		case TYPE_CIRCLE:
			RenderCircle(tele, fProgress);
			break;
		case TYPE_CONE:
			RenderCone(tele, fProgress);
			break;
		case TYPE_RECTANGLE:
			RenderRect(tele, fProgress);
			break;
		}
	}

	STATEMANAGER.RestoreRenderState(D3DRS_ALPHABLENDENABLE);
	STATEMANAGER.RestoreRenderState(D3DRS_SRCBLEND);
	STATEMANAGER.RestoreRenderState(D3DRS_DESTBLEND);
	STATEMANAGER.RestoreRenderState(D3DRS_ZWRITEENABLE);
	STATEMANAGER.RestoreRenderState(D3DRS_CULLMODE);
	STATEMANAGER.RestoreRenderState(D3DRS_LIGHTING);
}
