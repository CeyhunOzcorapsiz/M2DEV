// Hidden, isolated GPU probe; never opens or modifies the user's game install.
#define NOMINMAX
#include <windows.h>
#include <d3d9.h>
#include <cstdio>
#include <initializer_list>
#include "EterLib/WindowResize.h"

int main()
{
    const auto instance = GetModuleHandleW(nullptr);
    WNDCLASSW klass{};
    klass.lpfnWndProc = DefWindowProcW;
    klass.hInstance = instance;
    klass.lpszClassName = L"M2DEVResizeProbe";
    if (!RegisterClassW(&klass)) return 77;
    HWND window = CreateWindowW(klass.lpszClassName, L"", WS_OVERLAPPEDWINDOW,
        0, 0, 800, 600, nullptr, nullptr, instance, nullptr);
    IDirect3D9Ex* api = nullptr;
    IDirect3DDevice9Ex* device = nullptr;
    IDirect3DTexture9* texture = nullptr;
    IDirect3DVertexBuffer9* vertices = nullptr;
    int result = 77;
    D3DPRESENT_PARAMETERS committed{};
    committed.Windowed = TRUE;
    committed.hDeviceWindow = window;
    committed.BackBufferWidth = 800;
    committed.BackBufferHeight = 600;
    committed.BackBufferCount = 1;
    committed.BackBufferFormat = D3DFMT_UNKNOWN;
    committed.SwapEffect = D3DSWAPEFFECT_DISCARD;
    committed.PresentationInterval = D3DPRESENT_INTERVAL_IMMEDIATE;
    auto input = committed;
    if (window && SUCCEEDED(Direct3DCreate9Ex(D3D_SDK_VERSION, &api)) &&
        SUCCEEDED(api->CreateDeviceEx(D3DADAPTER_DEFAULT, D3DDEVTYPE_HAL, window,
            D3DCREATE_SOFTWARE_VERTEXPROCESSING, &input, nullptr, &device)))
    {
        result = 1;
        if (SUCCEEDED(device->CreateTexture(32,32,1,0,D3DFMT_A8R8G8B8,D3DPOOL_DEFAULT,&texture,nullptr)) &&
            SUCCEEDED(device->CreateVertexBuffer(256,0,0,D3DPOOL_DEFAULT,&vertices,nullptr)))
        {
            result = 0;
            for (window_resize::Size size : {window_resize::Size{1024,768}, {1280,720}, {800,600}})
            {
                const auto state = window_resize::Apply(committed, size,
                    [&](D3DPRESENT_PARAMETERS& parameters) {
                        return SUCCEEDED(device->ResetEx(&parameters, nullptr));
                    });
                D3DSURFACE_DESC desc{};
                D3DVERTEXBUFFER_DESC vertexDesc{};
                if (state != window_resize::Result::Applied) { result = 2; break; }
                if (FAILED(texture->GetLevelDesc(0,&desc)) || desc.Width != 32 ||
                    FAILED(vertices->GetDesc(&vertexDesc)) || vertexDesc.Size != 256)
                    { result = 3; break; }
            }
        }
    }
    if (vertices) vertices->Release();
    if (texture) texture->Release();
    if (device) device->Release();
    if (api) api->Release();
    if (window) DestroyWindow(window);
    UnregisterClassW(klass.lpszClassName,instance);
    std::printf("DX9Ex resource probe result=%d (77=unavailable)\n",result);
    return result;
}
