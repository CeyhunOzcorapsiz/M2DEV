using System;
using System.Runtime.InteropServices;
using System.Security.Cryptography;

namespace Rokin2.Network
{
    // Native plugin is built from the existing game/SecureCipher.cpp, never a new cipher.
    internal sealed class SodiumCipher : IDisposable
    {
#if UNITY_WEBGL && !UNITY_EDITOR || UNITY_IOS && !UNITY_EDITOR
        private const string Library = "__Internal";
#else
        private const string Library = "rokin2_crypto";
#endif
        [DllImport(Library, CallingConvention = CallingConvention.Cdecl)] private static extern IntPtr rokin_crypto_create();
        [DllImport(Library, CallingConvention = CallingConvention.Cdecl)] private static extern void rokin_crypto_destroy(IntPtr c);
        [DllImport(Library, CallingConvention = CallingConvention.Cdecl)] private static extern int rokin_crypto_challenge(IntPtr c, byte[] pk, byte[] challenge, byte[] response);
        [DllImport(Library, CallingConvention = CallingConvention.Cdecl)] private static extern int rokin_crypto_complete(IntPtr c, byte[] token, byte[] nonce);
        [DllImport(Library, CallingConvention = CallingConvention.Cdecl)] private static extern void rokin_crypto_encrypt(IntPtr c, byte[] bytes, int length);
        [DllImport(Library, CallingConvention = CallingConvention.Cdecl)] private static extern void rokin_crypto_decrypt(IntPtr c, byte[] bytes, int length);
        private IntPtr _handle = rokin_crypto_create();
        public SodiumCipher() { if (_handle == IntPtr.Zero) throw new CryptographicException("Sodium initialization failed"); }
        public byte[] Respond(byte[] pk, byte[] challenge) {
            var response = new byte[64];
            if (rokin_crypto_challenge(_handle, pk, challenge, response) != 1) throw new CryptographicException("Invalid peer key");
            return response;
        }
        public void Complete(byte[] token, byte[] nonce) {
            if (rokin_crypto_complete(_handle, token, nonce) != 1) throw new CryptographicException("Invalid session token");
        }
        public void Encrypt(byte[] data) => rokin_crypto_encrypt(_handle, data, data.Length);
        public void Decrypt(byte[] data) => rokin_crypto_decrypt(_handle, data, data.Length);
        public void Dispose() { if (_handle != IntPtr.Zero) { rokin_crypto_destroy(_handle); _handle = IntPtr.Zero; } GC.SuppressFinalize(this); }
        ~SodiumCipher() { Dispose(); }
    }
}
