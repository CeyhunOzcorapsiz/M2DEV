using System;
using System.Threading;
using System.Threading.Tasks;

namespace Rokin2.Network
{
    public interface INetworkClient : IDisposable
    {
        event Action? OnConnected;
        event Action<string>? OnDisconnected;
        event Action<ushort, ReadOnlyMemory<byte>>? OnPacketReceived;

        bool IsConnected { get; }

        Task ConnectAsync(string host, int port, CancellationToken ct = default);
        void Send(ushort header, ReadOnlySpan<byte> payload);
        void SendRaw(ReadOnlySpan<byte> packet);
        void Disconnect(string reason = "Client requested disconnect");
    }
}
