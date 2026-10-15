using System.Runtime.InteropServices;
using Rokin2.Protocol;
using Xunit;

namespace Rokin2.Protocol.Tests
{
    public class ProtocolLayoutTests
    {
        [Fact]
        public unsafe void PacketStructSizes_MatchCPlusPlusExactWireLayout()
        {
            // Authentication & Account
            Assert.Equal(39, sizeof(CGLogin2Packet));
            Assert.Equal(52, sizeof(CGLogin3Packet));
            Assert.Equal(5, sizeof(CGPlayerSelectPacket));
            Assert.Equal(4, sizeof(CGEnterGamePacket));
            Assert.Equal(104, sizeof(SimplePlayerData));
            Assert.Equal(496, sizeof(GCLoginSuccessPacket));
            Assert.Equal(13, sizeof(GCLoginFailurePacket));

            // Movement
            Assert.Equal(19, sizeof(CGMovePacket));
            Assert.Equal(27, sizeof(GCMovePacket));

            // Combat
            Assert.Equal(11, sizeof(CGAttackPacket));
            Assert.Equal(13, sizeof(GCDamageInfoPacket));
            Assert.Equal(8, sizeof(GCDeadPacket));

            // Entity Spawning & Lifecycle
            Assert.Equal(38, sizeof(GCCharacterAddPacket));
            Assert.Equal(97, sizeof(GCCharacterAdditionalInfoPacket));
            Assert.Equal(8, sizeof(GCCharacterDeletePacket));
            Assert.Equal(118, sizeof(GCMainCharacterPacket));
            Assert.Equal(104, Marshal.OffsetOf<GCMainCharacterPacket>(nameof(GCMainCharacterPacket.X)).ToInt32());
            Assert.Equal(116, Marshal.OffsetOf<GCMainCharacterPacket>(nameof(GCMainCharacterPacket.Empire)).ToInt32());
            Assert.Equal(12, sizeof(GCSyncPositionElement));

            // Item & Inventory
            Assert.Equal(3, sizeof(PlayerItemAttribute));
            Assert.Equal(3, sizeof(ItemPos));
            Assert.Equal(54, sizeof(GCItemSetPacket));
            Assert.Equal(24, sizeof(GCItemGroundAddPacket));
            Assert.Equal(16, Marshal.OffsetOf<GCItemGroundAddPacket>(nameof(GCItemGroundAddPacket.VID)).ToInt32());
            Assert.Equal(73, sizeof(GCItemOwnershipPacket));
            Assert.Equal(8, sizeof(GCItemGroundDelPacket));
            Assert.Equal(8, sizeof(CGItemPickupPacket));

            // Modern Overhauls: Seal Vault
            Assert.Equal(12, sizeof(SealVaultRequest));
            Assert.Equal(11, sizeof(SealVaultResult));
        }

        [Fact]
        public void PacketHeaders_ValuesMatchUnifiedHeaderSpecification()
        {
            // Control
            Assert.Equal(0x0006, CGHeaders.Pong);
            Assert.Equal(0x0007, GCHeaders.Ping);

            // Auth
            Assert.Equal(0x0101, CGHeaders.Login2);
            Assert.Equal(0x0102, CGHeaders.Login3);
            Assert.Equal(0x0104, GCHeaders.LoginSuccess3);
            Assert.Equal(0x0106, GCHeaders.LoginFailure);

            // Character
            Assert.Equal(0x0203, CGHeaders.CharacterSelect);
            Assert.Equal(0x0204, CGHeaders.EnterGame);
            Assert.Equal(0x0205, GCHeaders.CharacterAdd);
            Assert.Equal(0x0207, GCHeaders.CharAdditionalInfo);
            Assert.Equal(0x0208, GCHeaders.CharacterDel);

            // Movement
            Assert.Equal(0x0301, CGHeaders.Move);
            Assert.Equal(0x0302, GCHeaders.Move);

            // Combat
            Assert.Equal(0x0401, CGHeaders.Attack);
            Assert.Equal(0x0410, GCHeaders.DamageInfo);

            // Item
            Assert.Equal(0x0501, CGHeaders.ItemUse);
            Assert.Equal(0x0511, GCHeaders.ItemSet);

            // Systems
            Assert.Equal(0x0350, CGHeaders.InventorySort);
            Assert.Equal(0x0360, CGHeaders.SealVault);
            Assert.Equal(0x0361, GCHeaders.SealVault);
            Assert.Equal(0x0360, SealVaultConstants.CGHeader);
            Assert.Equal(0x0361, SealVaultConstants.GCHeader);
            Assert.Equal(0x0340, CGHeaders.Mailbox);
            Assert.Equal(0x0341, GCHeaders.Mailbox);
            Assert.Equal(0x03A0, GCHeaders.DungeonFlow);
        }

        [Fact]
        public unsafe void Login3Packet_SerializationRoundtrip()
        {
            string username = "testrokin2";
            string password = "secretpass123";

            var req = CGLogin3Packet.Create(username, password);
            Assert.Equal(CGHeaders.Login3, req.Header);
            Assert.Equal((ushort)sizeof(CGLogin3Packet), req.Length);

            byte[] bytes = PacketFraming.SerializeStruct(CGHeaders.Login3, in req);
            Assert.Equal(sizeof(CGLogin3Packet), bytes.Length);

            var read = PacketFraming.DeserializeStruct<CGLogin3Packet>(bytes.AsSpan());
            Assert.Equal(CGHeaders.Login3, read.Header);
            Assert.Equal((ushort)sizeof(CGLogin3Packet), read.Length);

            string readUser = PacketFraming.ReadFixedString(new System.ReadOnlySpan<byte>(read.Login, AuthConstants.LoginMaxLen + 1));
            string readPass = PacketFraming.ReadFixedString(new System.ReadOnlySpan<byte>(read.Passwd, AuthConstants.PasswdMaxLen + 1));

            Assert.Equal(username, readUser);
            Assert.Equal(password, readPass);
        }

        [Fact]
        public void MovePacket_SerializationRoundtrip()
        {
            var move = CGMovePacket.Create(
                func: MoveFuncType.Move,
                rot: 180,
                x: 120500,
                y: 840200,
                time: 55443322
            );

            Assert.Equal(CGHeaders.Move, move.Header);
            Assert.Equal(19, move.Length);
            Assert.Equal((byte)MoveFuncType.Move, move.Func);
            Assert.Equal((byte)180, move.Rot);
            Assert.Equal(120500, move.X);
            Assert.Equal(840200, move.Y);
            Assert.Equal((uint)55443322, move.Time);

            byte[] bytes = PacketFraming.SerializeStruct(CGHeaders.Move, in move);
            Assert.Equal(19, bytes.Length);

            var unpacked = PacketFraming.DeserializeStruct<CGMovePacket>(bytes.AsSpan());
            Assert.Equal(move.Header, unpacked.Header);
            Assert.Equal(move.Length, unpacked.Length);
            Assert.Equal(move.Func, unpacked.Func);
            Assert.Equal(move.Rot, unpacked.Rot);
            Assert.Equal(move.X, unpacked.X);
            Assert.Equal(move.Y, unpacked.Y);
            Assert.Equal(move.Time, unpacked.Time);
        }

        [Fact]
        public void AttackPacket_SerializationRoundtrip()
        {
            var attack = CGAttackPacket.Create(targetVID: 987654, type: AttackType.Normal);
            Assert.Equal(CGHeaders.Attack, attack.Header);
            Assert.Equal(11, attack.Length);
            Assert.Equal((byte)AttackType.Normal, attack.Type);
            Assert.Equal((uint)987654, attack.TargetVID);

            byte[] bytes = PacketFraming.SerializeStruct(CGHeaders.Attack, in attack);
            Assert.Equal(11, bytes.Length);

            var unpacked = PacketFraming.DeserializeStruct<CGAttackPacket>(bytes.AsSpan());
            Assert.Equal((uint)987654, unpacked.TargetVID);
            Assert.Equal((byte)AttackType.Normal, unpacked.Type);
        }

        [Fact]
        public void SealVaultPacket_SerializationRoundtrip()
        {
            var req = SealVaultRequest.CreateEquip(seq: 42, cell: 15, slot: 2);
            Assert.Equal(SealVaultConstants.CGHeader, req.Header);
            Assert.Equal(12, req.Length);
            Assert.Equal((uint)42, req.Sequence);
            Assert.Equal((byte)SealAction.Equip, req.Action);
            Assert.Equal((ushort)15, req.Cell);
            Assert.Equal((byte)2, req.Slot);

            byte[] bytes = PacketFraming.SerializeStruct(SealVaultConstants.CGHeader, in req);
            Assert.Equal(12, bytes.Length);

            var unpacked = PacketFraming.DeserializeStruct<SealVaultRequest>(bytes.AsSpan());
            Assert.Equal((uint)42, unpacked.Sequence);
            Assert.Equal((byte)SealAction.Equip, unpacked.Action);
            Assert.Equal((ushort)15, unpacked.Cell);
            Assert.Equal((byte)2, unpacked.Slot);
        }

        [Fact]
        public void DamageInfoPacket_FieldAndWireValidation()
        {
            var damage = new GCDamageInfoPacket
            {
                Header = GCHeaders.DamageInfo,
                Length = 13,
                TargetVID = 5001,
                Flag = 0x01, // Normal hit
                Damage = 15420
            };

            byte[] bytes = PacketFraming.SerializeStruct(GCHeaders.DamageInfo, in damage);
            Assert.Equal(13, bytes.Length);

            var unpacked = PacketFraming.DeserializeStruct<GCDamageInfoPacket>(bytes.AsSpan());
            Assert.Equal((uint)5001, unpacked.TargetVID);
            Assert.Equal(0x01, unpacked.Flag);
            Assert.Equal(15420, unpacked.Damage);
        }

        [Fact]
        public void PacketFraming_HeaderParsingAndValidation()
        {
            byte[] buffer = new byte[100];
            PacketFraming.WriteHeader(buffer, 0x1234, 45);

            bool ok = PacketFraming.TryReadHeader(buffer, out ushort header, out ushort length);
            Assert.True(ok);
            Assert.Equal(0x1234, header);
            Assert.Equal(45, length);

            // Too short buffer should fail
            bool shortOk = PacketFraming.TryReadHeader(buffer.AsSpan(0, 3), out _, out _);
            Assert.False(shortOk);
        }

        [Fact]
        public void FixedString_TruncationAndNullTermination()
        {
            byte[] buffer = new byte[8];
            PacketFraming.WriteFixedString(buffer, "VeryLongStringThatExceedsBuffer");

            // Must be null terminated and at most 7 chars
            Assert.Equal((byte)0, buffer[7]);

            string result = PacketFraming.ReadFixedString(buffer);
            Assert.Equal("VeryLon", result);
        }

        [Fact]
        public unsafe void ParityPackets_ByteSizeMatchesCppLayout()
        {
            Assert.Equal(3, sizeof(MailboxAttribute));
            Assert.Equal(51, sizeof(MailboxRow));
            Assert.Equal(17, sizeof(CGMailboxRequest));
            Assert.Equal(15, sizeof(GCDungeonHudPacket));
            Assert.Equal(21, sizeof(CGMaterialStorageRequest));
            Assert.Equal(19, sizeof(CGAccountStorageRequest));
        }
    }
}
