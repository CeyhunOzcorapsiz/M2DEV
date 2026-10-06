@echo off
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"
cd /d "c:\Users\Ceyhun\Desktop\M2DEV\tools\epk_unpacker"
cl /std:c++17 /EHsc /O2 /I "c:\Users\Ceyhun\Desktop\M2DEV\m2dev-client-src\vendor\lzo-2.10\include" EpkUnpacker.cpp "c:\Users\Ceyhun\Desktop\M2DEV\m2dev-client-src\build\vendor\lzo-2.10\Release\lzo2.lib" /Fe:EpkUnpacker.exe
