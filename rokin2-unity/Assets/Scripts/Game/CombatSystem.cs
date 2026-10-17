using System;
using Rokin2.Network;
using Rokin2.Protocol;

namespace Rokin2.Game
{
    public class CombatSystem
    {
        private INetworkClient _network;
        private readonly Func<bool> _canSend;
        private uint _firstHitTime = 0;
        private uint _lastHitTime = 0;

        public long TotalDamage { get; private set; } = 0;
        public int LastHitDamage { get; private set; } = 0;
        public uint HitCount { get; private set; } = 0;
        public uint DPS { get; private set; } = 0;

        public event Action<uint, int, DamageFlag>? OnDamageReceived;
        public event Action<uint>? OnTargetDied;

        public CombatSystem(INetworkClient network, Func<bool>? canSend = null)
        {
            _network = network;
            _canSend = canSend ?? (() => true);
        }
        internal void BindNetwork(INetworkClient network) { _network = network; ResetCombatStats(); }

        public void Attack(uint targetVID, AttackType type = AttackType.Normal)
        {
            if (!_canSend()) return;
            // The production server only returns a mob's DAMAGE_INFO to the
            // attacker whose server-side target matches that mob.
            var target = new CGTargetPacket { TargetVID = targetVID };
            _network.SendRaw(PacketFraming.SerializeStruct(CGHeaders.Target, in target));
            var packet = CGAttackPacket.Create(targetVID, type);
            byte[] raw = PacketFraming.SerializeStruct(CGHeaders.Attack, in packet);
            _network.SendRaw(raw);
        }

        public void UseSkill(uint skill, uint targetVID)
        {
            if (!_canSend()) return;
            var target = new CGTargetPacket { TargetVID = targetVID };
            _network.SendRaw(PacketFraming.SerializeStruct(CGHeaders.Target, in target));
            var packet = new CGUseSkillPacket { Skill=skill, TargetVID=targetVID };
            _network.SendRaw(PacketFraming.SerializeStruct(CGHeaders.UseSkill, in packet));
        }

        public void PressTempo(uint sequence)
        {
            if (!_canSend() || sequence == 0) return;
            var packet = new CGEmblemInputPacket { Sequence=sequence, Action=1 };
            _network.SendRaw(PacketFraming.SerializeStruct(CGHeaders.EmblemInput, in packet));
        }

        public void HandleDamageInfo(GCDamageInfoPacket damageInfo)
        {
            TotalDamage += damageInfo.Damage;
            LastHitDamage = damageInfo.Damage;
            HitCount++;

            uint now = (uint)Environment.TickCount;
            if (_firstHitTime == 0)
                _firstHitTime = now;

            _lastHitTime = now;
            uint elapsedMs = now - _firstHitTime;

            if (elapsedMs >= 1000)
            {
                DPS = (uint)(TotalDamage * 1000L / elapsedMs);
            }
            else
            {
                DPS = (uint)TotalDamage;
            }

            OnDamageReceived?.Invoke(damageInfo.TargetVID, damageInfo.Damage, (DamageFlag)damageInfo.Flag);
        }

        public void HandleDead(GCDeadPacket dead)
        {
            OnTargetDied?.Invoke(dead.VID);
        }

        public void ResetCombatStats()
        {
            TotalDamage = 0;
            LastHitDamage = 0;
            HitCount = 0;
            DPS = 0;
            _firstHitTime = 0;
            _lastHitTime = 0;
        }
    }
}
