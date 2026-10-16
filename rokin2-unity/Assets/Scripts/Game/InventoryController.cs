using System;
using System.Collections.Generic;
using Rokin2.Network;
using Rokin2.Protocol;

namespace Rokin2.Game
{
    public class ItemInstance
    {
        public uint Vnum { get; set; }
        public byte Count { get; set; }
        public uint Flags { get; set; }
        public uint AntiFlags { get; set; }
        public int[] Sockets { get; set; } = new int[3];
        public PlayerItemAttribute[] Attributes { get; set; } = new PlayerItemAttribute[7];
    }

    public class InventoryController
    {
        private INetworkClient _network;
        private readonly Func<bool> _canSend;
        private readonly Dictionary<ushort, ItemInstance> _inventory = new();
        private readonly Dictionary<ushort, ItemInstance> _equipment = new();
        private readonly Dictionary<ushort, ItemInstance> _sealVault = new();

        public event Action? OnInventoryUpdated;

        public InventoryController(INetworkClient network, Func<bool>? canSend = null)
        {
            _network = network;
            _canSend = canSend ?? (() => true);
        }
        internal void BindNetwork(INetworkClient network) { _network = network; Clear(); }

        public void HandleItemSet(GCItemSetPacket itemSet)
        {
            var item = new ItemInstance
            {
                Vnum = itemSet.Vnum,
                Count = itemSet.Count,
                Flags = itemSet.Flags,
                AntiFlags = itemSet.AntiFlags
            };

            unsafe
            {
                item.Sockets[0] = itemSet.Sockets[0];
                item.Sockets[1] = itemSet.Sockets[1];
                item.Sockets[2] = itemSet.Sockets[2];
            }

            item.Attributes[0] = itemSet.Attr0;
            item.Attributes[1] = itemSet.Attr1;
            item.Attributes[2] = itemSet.Attr2;
            item.Attributes[3] = itemSet.Attr3;
            item.Attributes[4] = itemSet.Attr4;
            item.Attributes[5] = itemSet.Attr5;
            item.Attributes[6] = itemSet.Attr6;

            var window = (WindowType)itemSet.Pos.WindowType;
            if (window == WindowType.Inventory)
            {
                _inventory[itemSet.Pos.Cell] = item;
            }
            else if (window == WindowType.Equipment)
            {
                _equipment[itemSet.Pos.Cell] = item;
            }
            else if (window == WindowType.DragonSoul) // Seal Vault
            {
                _sealVault[itemSet.Pos.Cell] = item;
            }

            OnInventoryUpdated?.Invoke();
        }

        public void HandleItemDel(GCItemDelPacket itemDel)
        {
            var window = (WindowType)itemDel.Pos.WindowType;
            if (window == WindowType.Inventory)
            {
                _inventory.Remove(itemDel.Pos.Cell);
            }
            else if (window == WindowType.Equipment)
            {
                _equipment.Remove(itemDel.Pos.Cell);
            }
            else if (window == WindowType.DragonSoul)
            {
                _sealVault.Remove(itemDel.Pos.Cell);
            }

            OnInventoryUpdated?.Invoke();
        }

        public void UseItem(ushort cell)
        {
            if (!_canSend()) return;
            var pos = ItemPos.Create(WindowType.Inventory, cell);
            var req = CGItemUsePacket.Create(pos);
            byte[] raw = PacketFraming.SerializeStruct(CGHeaders.ItemUse, in req);
            _network.SendRaw(raw);
        }

        public void MoveItem(ushort fromCell, ushort toCell, byte count = 0)
        {
            if (!_canSend()) return;
            var from = ItemPos.Create(WindowType.Inventory, fromCell);
            var to = ItemPos.Create(WindowType.Inventory, toCell);
            var req = CGItemMovePacket.Create(from, to, count);
            byte[] raw = PacketFraming.SerializeStruct(CGHeaders.ItemMove, in req);
            _network.SendRaw(raw);
        }

        public void EquipSeal(uint seq, ushort invCell, byte sealSlot)
        {
            if (!_canSend()) return;
            var req = SealVaultRequest.CreateEquip(seq, invCell, sealSlot);
            byte[] raw = PacketFraming.SerializeStruct(SealVaultConstants.CGHeader, in req);
            _network.SendRaw(raw);
        }

        public void UnequipSeal(uint seq, byte sealSlot)
        {
            if (!_canSend()) return;
            var req = SealVaultRequest.CreateUnequip(seq, sealSlot);
            byte[] raw = PacketFraming.SerializeStruct(SealVaultConstants.CGHeader, in req);
            _network.SendRaw(raw);
        }

        public ItemInstance? GetItem(WindowType window, ushort cell)
        {
            if (window == WindowType.Inventory && _inventory.TryGetValue(cell, out var item))
                return item;
            if (window == WindowType.Equipment && _equipment.TryGetValue(cell, out var eq))
                return eq;
            if (window == WindowType.DragonSoul && _sealVault.TryGetValue(cell, out var seal))
                return seal;

            return null;
        }

        public IEnumerable<KeyValuePair<ushort, ItemInstance>> ItemsIn(WindowType window) => window switch {
            WindowType.Inventory => _inventory,
            WindowType.Equipment => _equipment,
            WindowType.DragonSoul => _sealVault,
            _ => Array.Empty<KeyValuePair<ushort, ItemInstance>>()
        };

        public void Clear()
        {
            _inventory.Clear();
            _equipment.Clear();
            _sealVault.Clear();
            OnInventoryUpdated?.Invoke();
        }
    }
}
