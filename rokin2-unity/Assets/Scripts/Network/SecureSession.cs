using System;
using System.Collections.Generic;
using System.IO;
using Rokin2.Protocol;

namespace Rokin2.Network
{
    // One instance per physical connection. Caller serializes Feed and Encode.
    public sealed class SecureSession : IDisposable
    {
        private readonly SodiumCipher _cipher = new();
        private readonly List<byte> _pending = new();
        private bool _challenged;
        public bool Active { get; private set; }
        public bool Ready { get; private set; }
        public event Action<byte[]>? SendHandshake;
        public event Action? OnReady;
        public event Action<ushort, ReadOnlyMemory<byte>>? OnPacket;

        public byte[] Encode(ReadOnlySpan<byte> packet) {
            if (!Ready) throw new InvalidOperationException("Secure connection is not ready");
            if (packet.Length > PacketFraming.MaxPacketSize || !PacketFraming.TryReadHeader(packet, out _, out var length) || length != packet.Length)
                throw new InvalidDataException("Invalid outgoing packet length");
            var encrypted = packet.ToArray(); _cipher.Encrypt(encrypted); return encrypted;
        }
        public void Feed(ReadOnlySpan<byte> bytes) {
            while (bytes.Length > 0) {
                if (Active) {
                    var decrypted = bytes.ToArray(); _cipher.Decrypt(decrypted);
                    // Drain as we append: no unbounded input or dependence on read boundaries.
                    foreach (var b in decrypted) { _pending.Add(b); Drain(); }
                    return;
                }
                _pending.Add(bytes[0]); bytes = bytes.Slice(1); Drain();
                // KeyComplete can share a TCP read with the first encrypted Phase packet.
                // Only bytes AFTER KeyComplete enter the stream cipher.
            }
        }
        private void Drain() {
            if (_pending.Count < 4) return;
            byte[] headerBytes = {_pending[0], _pending[1], _pending[2], _pending[3]};
            if (!PacketFraming.TryReadHeader(headerBytes, out var header, out var length)) throw new InvalidDataException("Invalid packet framing");
            if (_pending.Count < length) return;
            var packet = _pending.ToArray(); _pending.Clear();
            if (!Active) {
                if (header == GCHeaders.Phase && length == 5 && packet[4] == 1) return;
                if (header == GCHeaders.KeyChallenge && length == 72 && !_challenged) {
                    var response = _cipher.Respond(packet.AsSpan(4,32).ToArray(), packet.AsSpan(36,32).ToArray());
                    var wire = new byte[68]; PacketFraming.WriteHeader(wire, CGHeaders.KeyResponse, 68); response.CopyTo(wire,4);
                    _challenged = true; SendHandshake?.Invoke(wire); return;
                }
                if (header == GCHeaders.KeyComplete && length == 76 && _challenged) {
                    _cipher.Complete(packet.AsSpan(4,48).ToArray(), packet.AsSpan(52,24).ToArray()); Active = true; return;
                }
                throw new InvalidDataException("Unexpected plaintext handshake packet");
            }
            if (header == GCHeaders.KeyChallenge || header == GCHeaders.KeyComplete) throw new InvalidDataException("Repeated handshake");
            if (header == GCHeaders.Phase && length == 5) {
                if (packet[4] == 0) throw new IOException("Server closed session");
                if (!Ready && (packet[4] == 2 || packet[4] == 10)) { Ready = true; OnReady?.Invoke(); }
            }
            OnPacket?.Invoke(header, packet);
        }
        public void Dispose() { Ready = Active = false; _pending.Clear(); _cipher.Dispose(); }
    }
}
