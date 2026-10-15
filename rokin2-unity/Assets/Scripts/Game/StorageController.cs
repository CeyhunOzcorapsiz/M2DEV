using System;
using System.Collections.Generic;
using Rokin2.Network;
using Rokin2.Protocol;

namespace Rokin2.Game
{
    public class StorageController
    {
        private readonly INetworkClient _network;

        // Extended Inventory: 4 Pages x 45 Cells = 180 slots (0..179)
        public const int InventorySlotsPerPage = 45;
        public const int InventoryPageCount = 4;
        public const int TotalInventorySlots = InventorySlotsPerPage * InventoryPageCount;

        // Material Storage: 4 Categories x 45 Cells = 180 slots
        public const int MaterialSlotsPerCategory = 45;

        // Account Storage (Shared Safebox): 90 Cells
        public const int AccountStorageSlots = 180;

        private readonly Dictionary<ushort, ItemInstance> _extendedInventory = new();
        private readonly Dictionary<MaterialCategory, Dictionary<ushort, ItemInstance>> _materialStorage = new();
        private readonly Dictionary<ushort, ItemInstance> _accountStorage = new();

        public long Yang { get; private set; }
        public int Cheque { get; private set; }
        public byte ActiveInventoryPage { get; private set; } = 0;
        public MaterialCategory ActiveMaterialCategory { get; private set; } = MaterialCategory.Upgrade;

        public event Action? OnStorageUpdated;

        public StorageController(INetworkClient network)
        {
            _network = network;
            foreach (MaterialCategory cat in Enum.GetValues(typeof(MaterialCategory)))
            {
                _materialStorage[cat] = new Dictionary<ushort, ItemInstance>();
            }
        }

        public void SetCurrencies(long yang, int cheque)
        {
            Yang = Math.Max(0, yang);
            Cheque = Math.Max(0, cheque);
            OnStorageUpdated?.Invoke();
        }

        public void SetActiveInventoryPage(byte page)
        {
            if (page < InventoryPageCount)
            {
                ActiveInventoryPage = page;
                OnStorageUpdated?.Invoke();
            }
        }

        public void SetActiveMaterialCategory(MaterialCategory cat)
        {
            ActiveMaterialCategory = cat;
            OnStorageUpdated?.Invoke();
        }

        public ItemInstance? GetInventoryItem(byte page, ushort slotIndex)
        {
            if (page >= InventoryPageCount || slotIndex >= InventorySlotsPerPage)
                return null;

            ushort globalCell = (ushort)(page * InventorySlotsPerPage + slotIndex);
            return _extendedInventory.GetValueOrDefault(globalCell);
        }

        public void SetInventoryItem(ushort globalCell, ItemInstance item)
        {
            if (globalCell < TotalInventorySlots)
            {
                _extendedInventory[globalCell] = item;
                OnStorageUpdated?.Invoke();
            }
        }

        public void RemoveInventoryItem(ushort globalCell)
        {
            if (_extendedInventory.Remove(globalCell))
            {
                OnStorageUpdated?.Invoke();
            }
        }

        public ItemInstance? GetMaterialItem(MaterialCategory category, ushort slotIndex)
        {
            if (slotIndex >= MaterialSlotsPerCategory)
                return null;

            return _materialStorage[category].GetValueOrDefault(slotIndex);
        }

        public void SetMaterialItem(MaterialCategory category, ushort slotIndex, ItemInstance item)
        {
            if (slotIndex < MaterialSlotsPerCategory)
            {
                _materialStorage[category][slotIndex] = item;
                OnStorageUpdated?.Invoke();
            }
        }

        public ItemInstance? GetAccountStorageItem(ushort slotIndex)
        {
            if (slotIndex >= AccountStorageSlots)
                return null;

            return _accountStorage.GetValueOrDefault(slotIndex);
        }

        public void SetAccountStorageItem(ushort slotIndex, ItemInstance item)
        {
            if (slotIndex < AccountStorageSlots)
            {
                _accountStorage[slotIndex] = item;
                OnStorageUpdated?.Invoke();
            }
        }

        public void MoveInventoryItem(ushort fromCell, ushort toCell)
        {
            if (fromCell >= TotalInventorySlots || toCell >= TotalInventorySlots || fromCell == toCell)
                return;

            var fromPos = ItemPos.Create(WindowType.Inventory, fromCell);
            var toPos = ItemPos.Create(WindowType.Inventory, toCell);
            var req = CGItemMovePacket.Create(fromPos, toPos, 0);
            byte[] raw = PacketFraming.SerializeStruct(CGHeaders.ItemMove, in req);
            _network.SendRaw(raw);
        }

        private uint _sequence;
        private uint NextSequence() { if (++_sequence == 0) ++_sequence; return _sequence; }
        public void DepositToMaterialStorage(ushort invCell)
        {
            if(invCell>=TotalInventorySlots) throw new ArgumentOutOfRangeException(nameof(invCell));
            var req=CGMaterialStorageRequest.CreateDeposit(NextSequence(),invCell);
            _network.SendRaw(PacketFraming.SerializeStruct(CGHeaders.MaterialStorage,in req));
        }
        public void WithdrawFromMaterialStorage(uint vnum, ushort amount)
        {
            if(vnum==0 || amount==0 || amount>200) throw new ArgumentOutOfRangeException(nameof(amount));
            var req=CGMaterialStorageRequest.CreateWithdraw(NextSequence(),vnum,amount);
            _network.SendRaw(PacketFraming.SerializeStruct(CGHeaders.MaterialStorage,in req));
        }
        public void DepositToAccountStorage(ushort invCell)
        {
            if(invCell>=TotalInventorySlots) throw new ArgumentOutOfRangeException(nameof(invCell));
            var req=CGAccountStorageRequest.CreateDeposit(NextSequence(),invCell);
            _network.SendRaw(PacketFraming.SerializeStruct(CGHeaders.AccountStorage,in req));
        }
        public void WithdrawFromAccountStorage(uint itemId)
        {
            if(itemId==0) throw new ArgumentOutOfRangeException(nameof(itemId));
            var req=CGAccountStorageRequest.CreateWithdraw(NextSequence(),itemId);
            _network.SendRaw(PacketFraming.SerializeStruct(CGHeaders.AccountStorage,in req));
        }

        public int GetFirstEmptyInventoryCell()
        {
            for (ushort i = 0; i < TotalInventorySlots; i++)
            {
                if (!_extendedInventory.ContainsKey(i))
                    return i;
            }
            return -1;
        }

        public int GetFirstEmptyMaterialCell(MaterialCategory category)
        {
            var dict = _materialStorage[category];
            for (ushort i = 0; i < MaterialSlotsPerCategory; i++)
            {
                if (!dict.ContainsKey(i))
                    return i;
            }
            return -1;
        }
    }
}
