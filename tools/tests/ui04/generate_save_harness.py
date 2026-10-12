"""Compile the actual native SaveConfig and TConfig, without the game runtime."""
from pathlib import Path
import sys
root = Path(__file__).resolve().parents[3]
src = root / 'm2dev-client-src/src/UserInterface'
header = (src / 'PythonSystem.h').read_text(encoding='utf-8')
config = header[header.index('typedef struct SConfig'):header.index('} TConfig;') + len('} TConfig;')]
source = (src / 'PythonSystem.cpp').read_text(encoding='utf-8')
save = source[source.index('bool CPythonSystem::SaveConfig()'):source.index('bool CPythonSystem::LoadInterfaceStatus()')]
Path(sys.argv[1]).write_text('''#include <windows.h>
#include <cstdio>
#include <io.h>
static bool failCommit = false;
int TestCommit(int fd) { return failCommit ? -1 : _commit(fd); }
#define _commit TestCommit
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <string>
#define DEFAULT_VALUE_ALWAYS_SHOW_NAME false
int g_iLoadingDelayTime = 0;
class CPythonSystem { public:
''' + config + '''
TConfig m_Config{};
bool SaveConfig();
};
''' + save + '''
void check(bool ok) { if (!ok) std::abort(); }
std::string read() { std::ifstream f("config/metin2.cfg"); return {std::istreambuf_iterator<char>(f), {}}; }
int main() {
    namespace fs = std::filesystem;
    // Each test runs inside its own CMake build directory, never user game data.
    fs::create_directory("test-save"); fs::current_path("test-save");
    fs::create_directory("config");
    CPythonSystem system;
    system.m_Config.width=1024; system.m_Config.height=768;
    system.m_Config.music_volume=.25f; system.m_Config.voice_volume=.75f;
    system.m_Config.iShadowLevel=4; system.m_Config.iFogLevel=2;
    system.m_Config.bViewChat=true; system.m_Config.bShowDamage=true;
    system.m_Config.bShowSalesText=true; system.m_Config.bSoftwareTiling=1;
#ifdef ENABLE_MODERN_UI
    system.m_Config.cameraDistanceIndex=1;
#endif
    check(system.SaveConfig());
    auto old=read(); check(old.find("0.250")!=std::string::npos);
#ifdef ENABLE_MODERN_UI
    check(old.find("CAMERA_DISTANCE_INDEX\\t1")!=std::string::npos);
    failCommit=true;
    check(!system.SaveConfig()); check(read()==old);
    failCommit=false;
    HANDLE locked=CreateFileA("config/metin2.cfg", GENERIC_READ, FILE_SHARE_READ,
        nullptr, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, nullptr);
    check(locked!=INVALID_HANDLE_VALUE);
    system.m_Config.music_volume=.8f;
    check(!system.SaveConfig()); check(read()==old); CloseHandle(locked);
    check(system.SaveConfig()); check(read()!=old);
    for(auto& file: fs::directory_iterator("config"))
        check(file.path().extension()!=".tmp");
#else
    check(old.find("CAMERA_DISTANCE_INDEX")==std::string::npos);
#endif
    return 0;
}
''', encoding='utf-8')
