using System;
using System.Collections.Generic;

namespace Rokin2.Network
{
    public class NetworkResilience
    {
        public const int MaxBufferedPackets = 64;
        public const int BaseDelayMs = 1000;
        public const int MaxDelayMs = 16000;

        private readonly Queue<byte[]> _pendingBuffer = new();
        private int _reconnectAttempt = 0;

        public int BufferedPacketCount => _pendingBuffer.Count;
        public int ReconnectAttempt => _reconnectAttempt;

        public int GetNextReconnectDelayMs()
        {
            // Exponential backoff: 1000ms, 2000ms, 4000ms, 8000ms, 16000ms
            int delay = BaseDelayMs * (1 << Math.Min(_reconnectAttempt, 4));
            _reconnectAttempt++;
            return Math.Min(delay, MaxDelayMs);
        }

        public void ResetReconnectAttempts()
        {
            _reconnectAttempt = 0;
        }

        public bool EnqueuePacket(byte[] packet)
        {
            if (_pendingBuffer.Count >= MaxBufferedPackets)
            {
                // Discard oldest packet to avoid unbounded memory growth
                _pendingBuffer.Dequeue();
            }

            _pendingBuffer.Enqueue(packet);
            return true;
        }

        public List<byte[]> DrainPendingBuffer()
        {
            var drained = new List<byte[]>(_pendingBuffer);
            _pendingBuffer.Clear();
            return drained;
        }
    }
}
