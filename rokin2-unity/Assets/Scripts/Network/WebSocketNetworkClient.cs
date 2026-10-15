using System;
using System.Net.WebSockets;
using System.Threading;
using System.Threading.Tasks;
using Rokin2.Protocol;

namespace Rokin2.Network
{
    public class WebSocketNetworkClient : INetworkClient
    {
        private ClientWebSocket? _ws;
        private CancellationTokenSource? _cts;
        private readonly byte[] _receiveBuffer = new byte[PacketFraming.MaxPacketSize * 2];
        private int _receiveOffset = 0;
        private bool _isDisposed = false;

        public event Action? OnConnected;
        public event Action<string>? OnDisconnected;
        public event Action<ushort, ReadOnlyMemory<byte>>? OnPacketReceived;

        public bool IsConnected => _ws != null && _ws.State == WebSocketState.Open;

        public async Task ConnectAsync(string host, int port, CancellationToken ct = default)
        {
            Disconnect("Reconnecting");

            _cts = CancellationTokenSource.CreateLinkedTokenSource(ct);
            _ws = new ClientWebSocket();

            // Format WSS / WS endpoint URL
            string scheme = port == 443 ? "wss" : "ws";
            Uri uri = new Uri($"{scheme}://{host}:{port}/game");

            await _ws.ConnectAsync(uri, _cts.Token);
            _receiveOffset = 0;
            OnConnected?.Invoke();

            _ = ReceiveLoopAsync(_cts.Token);
        }

        public async Task ConnectToUriAsync(Uri uri, CancellationToken ct = default)
        {
            Disconnect("Reconnecting");

            _cts = CancellationTokenSource.CreateLinkedTokenSource(ct);
            _ws = new ClientWebSocket();

            await _ws.ConnectAsync(uri, _cts.Token);
            _receiveOffset = 0;
            OnConnected?.Invoke();

            _ = ReceiveLoopAsync(_cts.Token);
        }

        private async Task ReceiveLoopAsync(CancellationToken token)
        {
            try
            {
                while (!token.IsCancellationRequested && _ws != null && _ws.State == WebSocketState.Open)
                {
                    int space = _receiveBuffer.Length - _receiveOffset;
                    if (space == 0)
                    {
                        _receiveOffset = 0;
                        space = _receiveBuffer.Length;
                    }

                    var result = await _ws.ReceiveAsync(
                        new Memory<byte>(_receiveBuffer, _receiveOffset, space),
                        token);

                    if (result.MessageType == WebSocketMessageType.Close)
                    {
                        Disconnect("Gateway closed connection");
                        break;
                    }

                    _receiveOffset += result.Count;
                    ProcessReceivedPackets();
                }
            }
            catch (OperationCanceledException)
            {
                // Normal shutdown
            }
            catch (Exception ex)
            {
                Disconnect($"WebSocket receive error: {ex.Message}");
            }
        }

        private void ProcessReceivedPackets()
        {
            int readIdx = 0;

            while (_receiveOffset - readIdx >= PacketFraming.HeaderSize)
            {
                ReadOnlySpan<byte> slice = _receiveBuffer.AsSpan(readIdx);
                if (!PacketFraming.TryReadHeader(slice, out ushort header, out ushort length))
                {
                    Disconnect("Invalid packet framing from WebSocket");
                    return;
                }

                if (_receiveOffset - readIdx < length)
                {
                    break;
                }

                var packetMemory = new Memory<byte>(_receiveBuffer, readIdx, length);

                try
                {
                    OnPacketReceived?.Invoke(header, packetMemory);
                }
                catch (Exception ex)
                {
                    System.Diagnostics.Debug.WriteLine($"Error dispatching WS packet 0x{header:X4}: {ex}");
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
            if (!IsConnected || _ws == null || _cts == null)
                return;

            int totalLen = PacketFraming.HeaderSize + payload.Length;
            byte[] packet = new byte[totalLen];
            PacketFraming.WriteHeader(packet, header, (ushort)totalLen);
            payload.CopyTo(packet.AsSpan(PacketFraming.HeaderSize));

            _ = SendInternalAsync(packet);
        }

        public void SendRaw(ReadOnlySpan<byte> packet)
        {
            if (!IsConnected || _ws == null || _cts == null)
                return;

            byte[] copy = packet.ToArray();
            _ = SendInternalAsync(copy);
        }

        private async Task SendInternalAsync(byte[] data)
        {
            try
            {
                if (_ws != null && _cts != null && _ws.State == WebSocketState.Open)
                {
                    await _ws.SendAsync(new ArraySegment<byte>(data), WebSocketMessageType.Binary, true, _cts.Token);
                }
            }
            catch (Exception ex)
            {
                Disconnect($"Send error: {ex.Message}");
            }
        }

        public async void Disconnect(string reason = "Client requested disconnect")
        {
            if (_ws == null)
                return;

            _cts?.Cancel();
            try
            {
                if (_ws.State == WebSocketState.Open || _ws.State == WebSocketState.CloseReceived)
                {
                    await _ws.CloseAsync(WebSocketCloseStatus.NormalClosure, reason, CancellationToken.None);
                }
                _ws.Dispose();
            }
            catch
            {
                // Suppress on close
            }
            finally
            {
                _ws = null;
                _receiveOffset = 0;
                OnDisconnected?.Invoke(reason);
            }
        }

        public void Dispose()
        {
            if (!_isDisposed)
            {
                _isDisposed = true;
                Disconnect("Disposing client");
                _cts?.Dispose();
            }
        }
    }
}
