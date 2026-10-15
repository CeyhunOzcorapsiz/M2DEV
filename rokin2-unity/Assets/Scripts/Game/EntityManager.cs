using System;
using System.Collections.Generic;
using Rokin2.Protocol;

namespace Rokin2.Game
{
    public class Entity
    {
        public uint VID { get; set; }
        public string Name { get; set; } = string.Empty;
        public CharacterType Type { get; set; }
        public ushort RaceNum { get; set; }
        public int X { get; set; }
        public int Y { get; set; }
        public int Z { get; set; }
        public float Angle { get; set; }
        public byte MovingSpeed { get; set; }
        public byte AttackSpeed { get; set; }
        public uint Level { get; set; }
        public bool IsDead { get; set; }
        public byte Empire { get; internal set; }
        public byte SkillGroup { get; internal set; }
        public byte StateFlag { get; internal set; }
        public uint AffectFlag0 { get; internal set; }
        public uint AffectFlag1 { get; internal set; }
        public EntityMovement? Movement { get; internal set; }

        // X/Y remain the latest server destination/correction. Rendering samples
        // motion separately; sending a local move never changes this snapshot.
        public WorldPosition SamplePosition(uint serverTime) => Movement?.Sample(serverTime) ?? new WorldPosition(X, Y, Z);

        public void UpdatePosition(int x, int y, int z, float angle)
        {
            X = x;
            Y = y;
            Z = z;
            Angle = angle;
            Movement = null;
        }
    }

    public readonly struct WorldPosition
    {
        public readonly double X, Y, Z;
        public WorldPosition(double x, double y, double z) { X = x; Y = y; Z = z; }
    }

    public sealed class EntityMovement
    {
        public WorldPosition Start { get; }
        public WorldPosition Target { get; }
        public uint ServerTime { get; }
        public uint Duration { get; }
        public byte Function { get; }
        public byte Argument { get; }
        public EntityMovement(WorldPosition start, WorldPosition target, GCMovePacket packet)
        {
            Start = start; Target = target; ServerTime = packet.Time; Duration = packet.Duration;
            Function = packet.Func; Argument = packet.Arg;
        }
        public WorldPosition Sample(uint serverTime)
        {
            // Server time is uint32 milliseconds. The signed difference handles
            // wrap-around and future-dated packets within half the clock period.
            int elapsed = unchecked((int)(serverTime - ServerTime));
            double fraction = Duration == 0 ? 1 : Math.Min(1, Math.Max(0, (double)elapsed / Duration));
            return new WorldPosition(Start.X + (Target.X - Start.X) * fraction,
                Start.Y + (Target.Y - Start.Y) * fraction, Start.Z + (Target.Z - Start.Z) * fraction);
        }
    }

    public class EntityManager
    {
        private readonly Dictionary<uint, Entity> _entities = new();
        public uint LocalPlayerVID { get; private set; }
        public Entity? LocalPlayer => GetEntity(LocalPlayerVID);

        public event Action<Entity>? OnEntitySpawned;
        public event Action<uint>? OnEntityDespawned;
        public event Action<Entity>? OnEntityUpdated;

        public void SetLocalPlayer(uint vid)
        {
            LocalPlayerVID = vid;
        }

        public void AddOrUpdate(GCCharacterAddPacket add)
        {
            if (add.VID == 0 || add.Type > (byte)CharacterType.Goto || float.IsNaN(add.Angle) || float.IsInfinity(add.Angle)) return;
            bool created = !_entities.TryGetValue(add.VID, out var entity);
            if (created)
            {
                entity = new Entity
                {
                    VID = add.VID,
                    Type = (CharacterType)add.Type,
                    RaceNum = add.RaceNum
                };
                _entities[add.VID] = entity;
            }

            entity!.Type = (CharacterType)add.Type;
            entity.RaceNum = add.RaceNum;
            entity.UpdatePosition(add.X, add.Y, add.Z, add.Angle);
            entity.MovingSpeed = add.MovingSpeed;
            entity.AttackSpeed = add.AttackSpeed;
            entity.StateFlag = add.StateFlag;
            entity.AffectFlag0 = add.AffectFlag0; entity.AffectFlag1 = add.AffectFlag1;
            entity.IsDead = (add.StateFlag & (byte)CharacterState.Dead) != 0;

            if (created) OnEntitySpawned?.Invoke(entity);
            else OnEntityUpdated?.Invoke(entity);
        }

        public void SetMainCharacter(GCMainCharacterPacket packet)
        {
            if (packet.VID == 0) return;
            bool created = !_entities.TryGetValue(packet.VID, out var entity);
            if (created) { entity = new Entity { VID = packet.VID }; _entities.Add(packet.VID, entity); }
            LocalPlayerVID = packet.VID;
            entity!.Type = CharacterType.Player; entity.RaceNum = packet.RaceNum;
            entity.Name = packet.GetName(); entity.Empire = packet.Empire; entity.SkillGroup = packet.SkillGroup;
            entity.IsDead = false;
            entity.StateFlag = (byte)(entity.StateFlag & ~(byte)CharacterState.Dead);
            entity.UpdatePosition(packet.X, packet.Y, packet.Z, entity.Angle);
            if (created) OnEntitySpawned?.Invoke(entity); else OnEntityUpdated?.Invoke(entity);
        }

        public void ApplyMove(GCMovePacket packet)
        {
            if (!_entities.TryGetValue(packet.VID, out var entity) || entity.IsDead) return;
            var start = entity.SamplePosition(packet.Time);
            entity.UpdatePosition(packet.X, packet.Y, entity.Z, packet.Rot * 5f);
            if (packet.Duration != 0 && packet.Func == (byte)MoveFuncType.Move)
                entity.Movement = new EntityMovement(start, new WorldPosition(packet.X, packet.Y, entity.Z), packet);
            OnEntityUpdated?.Invoke(entity);
        }

        public bool TryApplySync(ReadOnlySpan<byte> packet)
        {
            if (!PacketFraming.TryReadHeader(packet, out var header, out var size) || header != GCHeaders.SyncPosition ||
                size != packet.Length || (packet.Length - PacketFraming.HeaderSize) % 12 != 0) return false;
            // Validate the complete variable-length shape before changing any entity.
            for (int offset = PacketFraming.HeaderSize; offset < packet.Length; offset += 12)
            {
                var row = PacketFraming.DeserializeStruct<GCSyncPositionElement>(packet.Slice(offset, 12));
                if (!_entities.TryGetValue(row.VID, out var entity)) continue;
                entity.UpdatePosition(row.X, row.Y, entity.Z, entity.Angle);
                OnEntityUpdated?.Invoke(entity);
            }
            return true;
        }

        public void MarkDead(uint vid)
        {
            if (!_entities.TryGetValue(vid, out var entity)) return;
            entity.IsDead = true; entity.StateFlag |= (byte)CharacterState.Dead; entity.Movement = null;
            OnEntityUpdated?.Invoke(entity);
        }

        public void UpdateInfo(GCCharacterAdditionalInfoPacket info)
        {
            if (_entities.TryGetValue(info.VID, out var entity))
            {
                entity.Name = info.GetName();
                entity.Level = info.Level;
                entity.Empire = info.Empire;
                OnEntityUpdated?.Invoke(entity);
            }
        }

        public void Remove(uint vid)
        {
            if (_entities.Remove(vid))
            {
                OnEntityDespawned?.Invoke(vid);
            }
        }

        public Entity? GetEntity(uint vid)
        {
            return _entities.TryGetValue(vid, out var e) ? e : null;
        }

        public IEnumerable<Entity> AllEntities => _entities.Values;

        public void Clear()
        {
            var removed = new List<uint>(_entities.Keys);
            _entities.Clear();
            LocalPlayerVID = 0;
            foreach (uint vid in removed) OnEntityDespawned?.Invoke(vid);
        }
    }
}
