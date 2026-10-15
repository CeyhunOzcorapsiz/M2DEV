using System;
using System.Buffers.Binary;
using System.Net.Sockets;
using System.Threading;
using System.Threading.Tasks;
using Rokin2.Protocol;

namespace Rokin2.Network
{
    public class TcpNetworkClient : INetworkClient
    {
        private Socket? _socket;
        private CancellationTokenSource? _cts;
        private readonly byte[] _receiveBuffer = new byte[PacketFraming.MaxPacketSize * 2];
        private int _receiveOffset = 0;
        private bool _isDisposed = false;

        public event Action? OnConnected;
        public event Action<string>? OnDisconnected;
        public event Action<ushort, ReadOnlyMemory<byte>>? OnPacketReceived;

        public bool IsConnected => _socket != null && _socket.Connected;

        public async Task ConnectAsync(string host, int port, CancellationToken ct = default)
        {
            Disconnect("Reconnecting");

            _cts = CancellationTokenSource.CreateLinkedTokenSource(ct);
            _socket = new Socket(AddressFamily.InterNetwork, SocketType.Stream, ProtocolType.Tcp)
            {
                NoDelay = true
            };

            await _socket.ConnectAsync(host, port, _cts.Token);
            _receiveOffset = 0;
            OnConnected?.Invoke();

            _ = ReceiveLoopAsync(_cts.Token);
        }

        private async Task ReceiveLoopAsync(CancellationToken token)
        {
            try
            {
                while (!token.IsCancellationRequested && _socket != null && _socket.Connected)
                {
                    int space = _receiveBuffer.Length - _receiveOffset;
                    if (space == 0)
                    {
                        // Buffer full without complete packet -> reset buffer
                        _receiveOffset = 0;
                        space = _receiveBuffer.Length;
                    }

                    int received = await _socket.ReceiveAsync(
                        new Memory<byte>(_receiveBuffer, _receiveOffset, space),
                        SocketFlags.None,
                        token);

                    if (received <= 0)
                    {
                        Disconnect("Server closed connection");
                        break;
                    }

                    _receiveOffset += received;
                    ProcessReceivedPackets();
                }
            }
            catch (OperationCanceledException)
            {
                // Normal shutdown
            }
            catch (Exception ex)
            {
                Disconnect($"Receive error: {ex.Message}");
            }
        }

        private void ProcessReceivedPackets()
        {
            int readIdx = 0;

            while (_receiveOffset - readIdx >= PacketFraming.HeaderSize)
            {
                ReadOnlySpan<byte> headerSpan = _receiveBuffer.AsSpan(readIdx, PacketFraming.HeaderSize);
                ushort header = BinaryPrimitives.ReadUInt16LittleEndian(headerSpan[..2]);
                ushort length = BinaryPrimitives.ReadUInt16LittleEndian(headerSpan.Slice(2, 2));

                if (length < PacketFraming.HeaderSize || length > PacketFraming.MaxPacketSize)
                {
                    Disconnect($"Protocol violation: invalid packet length {length}");
                    return;
                }

                if (_receiveOffset - readIdx < length)
                {
                    // Incomplete packet in buffer; wait for more data
                    break;
                }

                var packetMemory = new Memory<byte>(_receiveBuffer, readIdx, length);

                try
                {
                    OnPacketReceived?.Invoke(header, packetMemory);
                }
                catch (Exception ex)
                {
                    System.Diagnostics.Debug.WriteLine($"Error processing packet 0x{header:X4}: {ex}");
                }

                readIdx += length;
            }

            if (readIdx > 0)
            {
                int remaining = _receiveOffset - readIdx;
                if (remaining > 0)
                {
                    Array.Copy(_receiveBuffer, readIdx, _receiveBuffer, 0, remaining);
                }
                _receiveOffset = remaining;
            }
        }

        public void Send(ushort header, ReadOnlySpan<byte> payload)
        {
            if (!IsConnected || _socket == null)
                return;

            int totalLen = PacketFraming.HeaderSize + payload.Length;
            byte[] packet = new byte[totalLen];
            PacketFraming.WriteHeader(packet, header, (ushort)totalLen);
            payload.CopyTo(packet.AsSpan(PacketFraming.HeaderSize));

            try
            {
                _socket.Send(packet, SocketFlags.None);
            }
            catch (Exception ex)
            {
                Disconnect($"Send error: {ex.Message}");
            }
        }

        public void SendRaw(ReadOnlySpan<byte> packet)
        {
            if (!IsConnected || _socket == null)
                return;

            try
            {
                _socket.Send(packet, SocketFlags.None);
            }
            catch (Exception ex)
            {
                Disconnect($"SendRaw error: {ex.Message}");
            }
        }

        public void Disconnect(string reason = "Client requested disconnect")
        {
            if (_socket == null)
                return;

            _cts?.Cancel();
            try
            {
                if (_socket.Connected)
                {
                    _socket.Shutdown(SocketShutdown.Both);
                }
                _socket.Close();
                _socket.Dispose();
            }
            catch
            {
                // Suppress on close
            }
            finally
            {
                _socket = null;
                _receiveOffset = 0;
                OnDisconnected?.Invoke(reason);
            }
        }

        public void Dispose()
        {
            if (!_isDisposed)
            {
                _isDisposed = true;
                Disconnect("Client disposed");
                _cts?.Dispose();
            }
        }
    }
}
