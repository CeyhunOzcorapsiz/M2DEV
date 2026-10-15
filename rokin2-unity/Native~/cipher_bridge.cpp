#include <new>
#include "SecureCipher.h"
#ifdef _WIN32
#define API extern "C" __declspec(dllexport)
#else
#define API extern "C" __attribute__((visibility("default")))
#endif
// Opaque handles keep keys/counters in the same libsodium-backed implementation as game.
API SecureCipher* rokin_crypto_create() noexcept {
    try { auto* c = new SecureCipher; if (!c->Initialize()) { delete c; return nullptr; } return c; }
    catch (...) { return nullptr; }
}
API void rokin_crypto_destroy(SecureCipher* c) { delete c; }
API int rokin_crypto_challenge(SecureCipher* c, const uint8_t* pk, const uint8_t* challenge, uint8_t* response) {
    if (!c || !c->ComputeClientKeys(pk)) return 0;
    c->GetPublicKey(response); c->ComputeChallengeResponse(challenge, response + 32); return 1;
}
API int rokin_crypto_complete(SecureCipher* c, const uint8_t* token, const uint8_t* nonce) {
    uint8_t plain[32]{};
    if (!c || !c->DecryptToken(token, 48, nonce, plain)) { sodium_memzero(plain, sizeof plain); return 0; }
    c->SetSessionToken(plain); sodium_memzero(plain, sizeof plain); c->SetActivated(true); return 1;
}
API void rokin_crypto_encrypt(SecureCipher* c, uint8_t* data, int length) { if (c && length > 0) c->EncryptInPlace(data, length); }
API void rokin_crypto_decrypt(SecureCipher* c, uint8_t* data, int length) { if (c && length > 0) c->DecryptInPlace(data, length); }
#ifdef ROKIN2_CRYPTO_TEST_FIXTURE
API void rokin_test_challenge(SecureCipher* c, uint8_t* packet) {
    c->GetPublicKey(packet); c->GenerateChallenge(packet + 32);
}
API int rokin_test_accept(SecureCipher* c, const uint8_t* challenge, const uint8_t* response, uint8_t* complete) {
    if (!c->ComputeServerKeys(response) || !c->VerifyChallengeResponse(challenge, response + 32)) return 0;
    uint8_t token[32]; randombytes_buf(token, sizeof token);
    const bool ok = c->EncryptToken(token, sizeof token, complete, complete + 48);
    c->SetSessionToken(token); sodium_memzero(token, sizeof token); c->SetActivated(ok); return ok ? 1 : 0;
}
#endif
