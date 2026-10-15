using System;
using System.Collections.Generic;
using Rokin2.Network;
using Rokin2.Protocol;

namespace Rokin2.Game
{
    public sealed class GroundItem
    {
        public uint VID { get; }
        public uint Vnum { get; }
        public int X { get; }
        public int Y { get; }
        public int Z { get; }
        // Ground packets do not contain a stack count or item attributes.
        public string OwnerName { get; internal set; } = string.Empty;
        internal GroundItem(GCItemGroundAddPacket packet)
        { VID = packet.VID; Vnum = packet.Vnum; X = packet.X; Y = packet.Y; Z = packet.Z; }
    }

    public sealed class GroundLootController
    {
        private INetworkClient _network;
        private readonly Func<bool> _canSend;
        private readonly Dictionary<uint, GroundItem> _items = new();
        public IEnumerable<GroundItem> Items => _items.Values;
        public event Action<GroundItem>? OnLootAdded;
        public event Action<GroundItem>? OnLootUpdated;
        public event Action<uint>? OnLootRemoved;

        public GroundLootController(INetworkClient network, Func<bool> canSend)
        { _network = network; _canSend = canSend; }
        internal void BindNetwork(INetworkClient network) { _network = network; Clear(); }
        public GroundItem? GetItem(uint vid) => _items.TryGetValue(vid, out var item) ? item : null;

        public void HandleAdd(GCItemGroundAddPacket packet)
        {
            if (packet.VID == 0 || packet.Vnum == 0) return;
            bool existed = _items.ContainsKey(packet.VID);
            var item = new GroundItem(packet);
            _items[packet.VID] = item;
            if (existed) OnLootUpdated?.Invoke(item); else OnLootAdded?.Invoke(item);
        }
        public void HandleOwnership(GCItemOwnershipPacket packet)
        {
            if (!_items.TryGetValue(packet.VID, out var item)) return;
            item.OwnerName = packet.GetName(); OnLootUpdated?.Invoke(item);
        }
        public void HandleRemove(uint vid)
        { if (_items.Remove(vid)) OnLootRemoved?.Invoke(vid); }

        public bool TryPickup(uint vid)
        {
            if (!_canSend() || !_items.ContainsKey(vid)) return false;
            var request = CGItemPickupPacket.Create(vid);
            _network.SendRaw(PacketFraming.SerializeStruct(CGHeaders.ItemPickup, in request));
            // Only the server may remove the ground item and populate inventory.
            // Ownership/party/distance/capacity checks remain on the server.
            return true;
        }
        public void Clear()
        {
            var removed = new List<uint>(_items.Keys); _items.Clear();
            foreach (uint vid in removed) OnLootRemoved?.Invoke(vid);
        }
    }
}
