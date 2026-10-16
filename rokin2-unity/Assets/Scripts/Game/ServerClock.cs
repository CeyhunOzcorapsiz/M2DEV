using System;

namespace Rokin2.Game
{
    // A receive-time estimate, not RTT-compensated synchronization. Unity timeScale
    // and rendering pauses must never stop protocol timestamps.
    public sealed class ServerClock
    {
        private readonly Func<uint> _localTime;
        private uint _serverAtReceipt, _localAtReceipt;
        public bool IsSynchronized { get; private set; }
        public ServerClock(Func<uint>? localTime = null) => _localTime = localTime ?? (() => unchecked((uint)Environment.TickCount));
        public uint Now => IsSynchronized ? unchecked(_serverAtReceipt + _localTime() - _localAtReceipt) : 0;
        public void Observe(uint serverTime) { _serverAtReceipt = serverTime; _localAtReceipt = _localTime(); IsSynchronized = true; }
        public void Reset() { IsSynchronized = false; _serverAtReceipt = _localAtReceipt = 0; }
    }
}
