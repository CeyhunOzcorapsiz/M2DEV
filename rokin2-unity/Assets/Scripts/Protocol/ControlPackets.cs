using System;
using System.Runtime.InteropServices;

namespace Rokin2.Protocol
{
    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public struct GCPingPacket
    {
        public ushort Header, Length;
        public uint ServerTime;
    }

    [StructLayout(LayoutKind.Sequential, Pack = 1)]
    public unsafe struct CGClientVersionPacket
    {
        public ushort Header, Length;
        public fixed byte Filename[33];
        public fixed byte Timestamp[33];
        public static CGClientVersionPacket Create(string timestamp)
        {
            if (!int.TryParse(timestamp, System.Globalization.NumberStyles.None, System.Globalization.CultureInfo.InvariantCulture, out _))
                throw new ArgumentException("Version must fit the server's numeric version field", nameof(timestamp));
            var packet = new CGClientVersionPacket { Header = CGHeaders.ClientVersion, Length = 70 };
            PacketFraming.WriteFixedString(new Span<byte>(packet.Filename, 33), "Rokin2.exe");
            PacketFraming.WriteFixedString(new Span<byte>(packet.Timestamp, 33), timestamp);
            return packet;
        }
    }
}
