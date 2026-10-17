using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Threading;
using System.Threading.Tasks;
using Rokin2.Game;
using Rokin2.Network;
using Rokin2.Protocol;
using Xunit;

namespace Rokin2.Protocol.Tests
{
    public class MockNetworkClient : INetworkClient
    {
        public List<(ushort Header, byte[] Packet)> SentPackets { get; } = new();
        public bool IsConnected { get; private set; }

        public event Action? OnConnected;
        public event Action<string>? OnDisconnected;
        public event Action<ushort, ReadOnlyMemory<byte>>? OnPacketReceived;

        public Task ConnectAsync(string host, int port, CancellationToken ct = default)
        {
            IsConnected = true;
            OnConnected?.Invoke();
            return Task.CompletedTask;
        }

        public void Send(ushort header, ReadOnlySpan<byte> payload)
        {
            int total = PacketFraming.HeaderSize + payload.Length;
            byte[] packet = new byte[total];
            PacketFraming.WriteHeader(packet, header, (ushort)total);
            payload.CopyTo(packet.AsSpan(PacketFraming.HeaderSize));
            SentPackets.Add((header, packet));
        }

        public void SendRaw(ReadOnlySpan<byte> packet)
        {
            if (packet.Length >= PacketFraming.HeaderSize)
            {
                ushort header = System.Buffers.Binary.BinaryPrimitives.ReadUInt16LittleEndian(packet);
                SentPackets.Add((header, packet.ToArray()));
            }
        }

        public void SimulateReceive<T>(ushort header, in T packetStruct) where T : struct
        {
            byte[] raw = PacketFraming.SerializeStruct(header, in packetStruct);
            OnPacketReceived?.Invoke(header, new ReadOnlyMemory<byte>(raw));
        }

        public void SimulateReceiveRaw(ushort header, byte[] packetBytes)
        {
            OnPacketReceived?.Invoke(header, new ReadOnlyMemory<byte>(packetBytes));
        }

        public void Disconnect(string reason = "Client requested disconnect")
        {
            IsConnected = false;
            OnDisconnected?.Invoke(reason);
        }

        public void Dispose() { }
    }

    public class GameEngineStateMachineTests
    {
        [Fact]
        public async Task FullLifecycle_ConnectLoginSelectEnterCombatDisconnect()
        {
            var mockNet = new MockNetworkClient();
            var auth = new MockNetworkClient();
            using var engine = new GameEngine(auth, () => mockNet);

            Assert.Equal(GameState.Disconnected, engine.State);

            // 1. Connect
            await engine.ConnectAsync("127.0.0.1", 13000);
            Assert.Equal(GameState.Connected, engine.State);
            Assert.True(auth.IsConnected);

            // 2. Login
            engine.Login("testwarrior", "password123");
            Assert.Equal(GameState.LoggingIn, engine.State);
            Assert.Single(auth.SentPackets);
            Assert.Equal(CGHeaders.Login3, auth.SentPackets[0].Header);
            var key = new byte[9]; PacketFraming.WriteHeader(key, GCHeaders.AuthSuccess, 9);
            System.Buffers.Binary.BinaryPrimitives.WriteUInt32LittleEndian(key.AsSpan(4), 123456);
            key[8] = 1;
            auth.SimulateReceiveRaw(GCHeaders.AuthSuccess, key);
            Assert.Single(mockNet.SentPackets);
            Assert.Equal(CGHeaders.Login2, mockNet.SentPackets[0].Header);

            // 3. Receive Login Success
            var loginSuccess = new GCLoginSuccessPacket
            {
                Header = GCHeaders.LoginSuccess3,
                Length = (ushort)Marshal.SizeOf<GCLoginSuccessPacket>(),
                Handle = 1001,
                RandomKey = 0xABCD1234
            };
            loginSuccess.Player0.ID = 501;
            loginSuccess.Player0.Level = 75;
            loginSuccess.Player0.Job = 0; // Warrior

            mockNet.SimulateReceive(GCHeaders.LoginSuccess3, in loginSuccess);

            Assert.Equal(GameState.CharacterSelect, engine.State);
            Assert.Equal((uint)501, engine.AccountCharacters[0].ID);
            Assert.Equal((ushort)75, engine.AccountCharacters[0].Level);

            // 4. Select Character & Enter Game
            mockNet.SentPackets.Clear();
            engine.SelectCharacter(0);

            Assert.Equal(GameState.EnteringGame, engine.State);
            Assert.Single(mockNet.SentPackets);
            Assert.Equal(CGHeaders.CharacterSelect, mockNet.SentPackets[0].Header);
            mockNet.SimulateReceiveRaw(GCHeaders.MainCharacter, WorldPacketFixture.Read(0));
            mockNet.SimulateReceiveRaw(GCHeaders.Phase, new byte[]{8,0,5,0,4});
            Assert.Equal(2, mockNet.SentPackets.Count);
            Assert.Equal(CGHeaders.EnterGame, mockNet.SentPackets[1].Header);

            // 5. Server responds with CharacterAdd and sets LocalPlayerVID
            var playerAdd = new GCCharacterAddPacket
            {
                Header = GCHeaders.CharacterAdd,
                Length = 38,
                VID = 10001,
                X = 150000,
                Y = 250000,
                Z = 0,
                Angle = 90.0f,
                Type = (byte)CharacterType.Player,
                MovingSpeed = 100,
                AttackSpeed = 100
            };
            mockNet.SimulateReceive(GCHeaders.CharacterAdd, in playerAdd);

            var main = WorldPacketFixture.Read(0);
            mockNet.SimulateReceiveRaw(GCHeaders.MainCharacter, main);
            Assert.Equal(GameState.EnteringGame, engine.State); // An arbitrary entity is not GAME readiness.
            mockNet.SimulateReceiveRaw(GCHeaders.Phase, new byte[]{8,0,5,0,5});
            Assert.Equal(GameState.InGame, engine.State);
            var mainPlayer = engine.Entities.LocalPlayer;
            Assert.NotNull(mainPlayer);
            Assert.Equal((uint)10001, mainPlayer.VID);

            // 6. Spawn a Monster (Wild Dog)
            var mobAdd = new GCCharacterAddPacket
            {
                Header = GCHeaders.CharacterAdd,
                Length = 38,
                VID = 20002,
                X = 150500,
                Y = 250500,
                Z = 0,
                Angle = 0f,
                Type = (byte)CharacterType.Monster,
                RaceNum = 101, // Wild Dog
                MovingSpeed = 80,
                AttackSpeed = 80
            };
            mockNet.SimulateReceive(GCHeaders.CharacterAdd, in mobAdd);
            var mob = engine.Entities.GetEntity(20002);
            Assert.NotNull(mob);
            Assert.Equal((uint)20002, mob.VID);
            Assert.Equal(CharacterType.Monster, mob.Type);
            Assert.False(mob.IsDead);

            // 7. Attack the Monster
            mockNet.SentPackets.Clear();
            engine.Combat.Attack(20002);

            Assert.Equal(2, mockNet.SentPackets.Count);
            Assert.Equal(CGHeaders.Target, mockNet.SentPackets[0].Header);
            Assert.Equal(CGHeaders.Attack, mockNet.SentPackets[1].Header);

            // 8. Receive Damage Info from server
            var damageInfo = new GCDamageInfoPacket
            {
                Header = GCHeaders.DamageInfo,
                Length = 13,
                TargetVID = 20002,
                Flag = 0x01,
                Damage = 4500
            };
            mockNet.SimulateReceive(GCHeaders.DamageInfo, in damageInfo);

            Assert.Equal(4500, engine.Combat.LastHitDamage);
            Assert.Equal(4500L, engine.Combat.TotalDamage);
            Assert.True(engine.Combat.DPS >= 0);

            // 9. Receive Item Drop/Set in Inventory
            var itemSet = new GCItemSetPacket
            {
                Header = GCHeaders.ItemSet,
                Length = 54,
                Pos = ItemPos.Create(WindowType.Inventory, 0),
                Vnum = 189, // Battle Sword+9
                Count = 1
            };
            mockNet.SimulateReceive(GCHeaders.ItemSet, in itemSet);

            var item = engine.Inventory.GetItem(WindowType.Inventory, 0);
            Assert.NotNull(item);
            Assert.Equal((uint)189, item.Vnum);
            Assert.Equal((byte)1, item.Count);

            // 10. Monster Dies
            var deadPacket = new GCDeadPacket
            {
                Header = GCHeaders.Dead,
                Length = 8,
                VID = 20002
            };
            mockNet.SimulateReceive(GCHeaders.Dead, in deadPacket);

            // 11. Disconnect
            mockNet.Disconnect("Server maintenance");
            Assert.Equal(GameState.Disconnected, engine.State);
            Assert.Null(engine.Entities.LocalPlayer);
            Assert.Null(engine.Inventory.GetItem(WindowType.Inventory, 0));
        }

        [Fact]
        public void Inventory_ItemAddUpdateDeleteClear()
        {
            var mockNet = new MockNetworkClient();
            var inventory = new InventoryController(mockNet);

            var pos = ItemPos.Create(WindowType.Inventory, 12);

            // Add item
            var itemSet = new GCItemSetPacket
            {
                Header = GCHeaders.ItemSet,
                Length = 54,
                Pos = pos,
                Vnum = 50300, // Skill Book
                Count = 5
            };
            inventory.HandleItemSet(itemSet);

            var item = inventory.GetItem(WindowType.Inventory, 12);
            Assert.NotNull(item);
            Assert.Equal((uint)50300, item.Vnum);
            Assert.Equal((byte)5, item.Count);

            // Update item count
            itemSet.Count = 10;
            inventory.HandleItemSet(itemSet);

            item = inventory.GetItem(WindowType.Inventory, 12);
            Assert.NotNull(item);
            Assert.Equal((byte)10, item.Count);

            // Delete item
            var itemDel = new GCItemDelPacket
            {
                Header = GCHeaders.ItemDel,
                Length = 7,
                Pos = pos
            };
            inventory.HandleItemDel(itemDel);

            item = inventory.GetItem(WindowType.Inventory, 12);
            Assert.Null(item);
        }
    }
}
