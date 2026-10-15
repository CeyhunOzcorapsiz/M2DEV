# SecureCipher Unity plugin

This compiles the production `m2dev-server-src/src/game/SecureCipher.cpp` and the
vendored libsodium. Only its unrelated game PCH include is removed in the build
directory. There is no plaintext server exception, alternate cryptography, or
gateway key handling.

## Windows x64

```powershell
cmake -S rokin2-unity/Native~ -B build/unity-crypto -DROKIN2_CRYPTO_TEST_FIXTURE=OFF
cmake --build build/unity-crypto --config Release
```

Copy `build/unity-crypto/Release/rokin2_crypto.dll` into
`rokin2-unity/Assets/Plugins/x86_64/` before Editor/PC testing. The DLL is a build
artifact; do not commit it. Configure Unity importer for Windows x86_64 only.

## Interoperability tests (not a Unity build)

```powershell
cmake -S rokin2-unity/Native~ -B build/secure-native -DROKIN2_CRYPTO_TEST_FIXTURE=ON
cmake --build build/secure-native --config Release
dotnet test tools/tests/unity_protocol/Rokin2.Protocol.Tests.csproj -p:NativePluginPath=<absolute-path-to-rokin2_crypto.dll>
dotnet build rokin2-unity/Rokin2.Protocol.csproj -f netstandard2.1
```

The test-only exports expose a production C++ peer. Never distribute a fixture
build. Both direction keys/nonces and continuous byte offsets are tested against
that peer with different send/receive boundaries. This is compatibility with the
existing protocol, not a claim that its untagged stream provides per-packet AEAD.

Fixture builds also compile `world_fixture.cpp` against the production server
packet structs. Its test-only export supplies main-character, entity, movement,
sync, death and loot bytes to C# tests, including the encrypted TCP lifecycle.
Production (`ROKIN2_CRYPTO_TEST_FIXTURE=OFF`) plugins include neither this source
nor its export. A test build needs `src/common/`, `game/packet_structs.h` and
`libthecore/typedef.h` in addition to the cipher sources; CI sparse checkout
includes those headers. These packet fixtures do not execute game/db or prove
Unity rendering, server pickup authorization or persistent item transfer.

## Platform status

- Windows x64 native plugin and .NET Standard library: locally buildable/tested.
- Android requires an NDK build and per-ABI `.so` importer setup; not tested yet.
- iOS/WebGL use `__Internal` and require a correctly linked static library for
  that target. Web transport uses `RokinWebSocket.jslib`, never ClientWebSocket.
  Neither target has been built in Unity in this environment.
- Do not advertise mobile/browser readiness until those builds and device tests
  pass. Missing plugin or invalid token fails closed; credentials aren't sent.

## Gateway endpoints

Install `tools/gateway/requirements.txt` in a local venv. Default gateway listener:
`ws://127.0.0.1:13080/auth` → auth 11000,
`ws://127.0.0.1:13080/game` → game 11011.
Use `GameEngine.ConnectGatewayAsync(authUri, gameUri)` for a gateway connection.
External listeners require both certificate and key. The gateway forwards opaque
bytes, bounds messages/queues/bandwidth/connections, and never parses game frames.
