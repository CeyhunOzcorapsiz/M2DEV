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

        public void UpdatePosition(int x, int y, int z, float angle)
        {
            X = x;
            Y = y;
            Z = z;
            Angle = angle;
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
            if (!_entities.TryGetValue(add.VID, out var entity))
            {
                entity = new Entity
                {
                    VID = add.VID,
                    Type = (CharacterType)add.Type,
                    RaceNum = add.RaceNum
                };
                _entities[add.VID] = entity;
            }

            entity.UpdatePosition(add.X, add.Y, add.Z, add.Angle);
            entity.MovingSpeed = add.MovingSpeed;
            entity.AttackSpeed = add.AttackSpeed;

            OnEntitySpawned?.Invoke(entity);
        }

        public void UpdateInfo(GCCharacterAdditionalInfoPacket info)
        {
            if (_entities.TryGetValue(info.VID, out var entity))
            {
                entity.Name = info.GetName();
                entity.Level = info.Level;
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
            _entities.Clear();
            LocalPlayerVID = 0;
        }
    }
}
