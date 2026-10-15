using System;
using System.Buffers.Binary;
using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;
using System.Text;

namespace Rokin2.Protocol
{
    /// <summary>
    /// Binary packet framing and serialization utility.
    /// Wire format: [header:2 uint16 LE] [length:2 uint16 LE] [payload...]
    /// </summary>
    public static class PacketFraming
    {
        public const int HeaderSize = 4;
        public const int MaxPacketSize = 65535;

        [MethodImpl(MethodImplOptions.AggressiveInlining)]
        public static bool TryReadHeader(ReadOnlySpan<byte> buffer, out ushort header, out ushort length)
        {
            if (buffer.Length < HeaderSize)
            {
                header = 0;
                length = 0;
                return false;
            }

            header = BinaryPrimitives.ReadUInt16LittleEndian(buffer[..2]);
            length = BinaryPrimitives.ReadUInt16LittleEndian(buffer.Slice(2, 2));

            if (length < HeaderSize)
            {
                // Corrupted or invalid length
                return false;
            }

            return true;
        }

        [MethodImpl(MethodImplOptions.AggressiveInlining)]
        public static void WriteHeader(Span<byte> buffer, ushort header, ushort length)
        {
            BinaryPrimitives.WriteUInt16LittleEndian(buffer[..2], header);
            BinaryPrimitives.WriteUInt16LittleEndian(buffer.Slice(2, 2), length);
        }

        public static byte[] SerializeStruct<T>(ushort header, in T data) where T : struct
        {
            int structSize = Marshal.SizeOf<T>();
            byte[] packet = new byte[structSize];
            T copy = data;
#if NET8_0_OR_GREATER
            MemoryMarshal.Write(packet.AsSpan(), in copy);
#else
            MemoryMarshal.Write(packet.AsSpan(), ref copy);
#endif
            WriteHeader(packet, header, (ushort)structSize);
            return packet;
        }

        public static T DeserializeStruct<T>(ReadOnlySpan<byte> span) where T : struct
        {
            return MemoryMarshal.Read<T>(span);
        }

        public static bool TryDeserializeStruct<T>(ReadOnlySpan<byte> payload, out T result) where T : struct
        {
            int structSize = Marshal.SizeOf<T>();
            if (payload.Length < structSize)
            {
                result = default;
                return false;
            }

            result = MemoryMarshal.Read<T>(payload[..structSize]);
            return true;
        }

        public static bool TryDeserializeExactStruct<T>(ReadOnlySpan<byte> payload, out T result) where T : struct
        {
            if (payload.Length != Marshal.SizeOf<T>()) { result = default; return false; }
            result = MemoryMarshal.Read<T>(payload);
            return true;
        }

        public static string ReadFixedString(ReadOnlySpan<byte> span)
        {
            int nullIdx = span.IndexOf((byte)0);
            int len = (nullIdx >= 0) ? nullIdx : span.Length;
            return Encoding.UTF8.GetString(span[..len]);
        }

        public static void WriteFixedString(Span<byte> span, string text)
        {
            span.Clear();
            if (string.IsNullOrEmpty(text) || span.Length == 0)
                return;

            int maxBytes = span.Length - 1; // Reserve at least 1 byte for null terminator
            if (maxBytes <= 0)
                return;

            var encoder = Encoding.UTF8.GetEncoder();
            encoder.Convert(text.AsSpan(), span[..maxBytes], flush: true, out _, out int bytesUsed, out _);
            span[bytesUsed] = 0;
        }
    }
}
