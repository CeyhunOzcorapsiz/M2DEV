#pragma once

#include <vector>
#include <d3dx9.h>
#include "EterBase/Singleton.h"

class CPythonTelegraph : public CSingleton<CPythonTelegraph>
{
public:
	enum ETelegraphType
	{
		TYPE_CIRCLE = 0,
		TYPE_CONE = 1,
		TYPE_RECTANGLE = 2,
	};

	struct STelegraph
	{
		DWORD dwID;
		ETelegraphType eType;
		D3DXVECTOR3 v3Center;
		float fRadius;       // radius for circle/cone, length for rect
		float fAngle;        // cone angle in degrees, or rect rotation
		float fWidth;        // for rect width
		DWORD dwStartTime;
		DWORD dwDurationMs;
		D3DXCOLOR color;
	};

public:
	CPythonTelegraph();
	virtual ~CPythonTelegraph();

	void Clear();
	void Update();
	void Render();

	DWORD AddTelegraph(ETelegraphType eType, float fx, float fy, float fz, float fParam1, float fParam2, DWORD dwDurationMs, DWORD dwColor = 0x88FF2222);
	DWORD AddCircleTelegraph(DWORD dwID, float fx, float fy, float fRadius, DWORD dwDurationMs, D3DXCOLOR color);
	DWORD AddConeTelegraph(DWORD dwID, float fx, float fy, float fAngleDeg, float fFovDeg, float fLength, DWORD dwDurationMs, D3DXCOLOR color);
	DWORD AddRectTelegraph(DWORD dwID, float fx, float fy, float fAngleDeg, float fWidth, float fLength, DWORD dwDurationMs, D3DXCOLOR color);
	void RemoveTelegraph(DWORD dwID);

private:
	void RenderCircle(const STelegraph& rTele, float fProgress);
	void RenderCone(const STelegraph& rTele, float fProgress);
	void RenderRect(const STelegraph& rTele, float fProgress);

	std::vector<STelegraph> m_kTelegraphs;
	DWORD m_dwNextID;
};
