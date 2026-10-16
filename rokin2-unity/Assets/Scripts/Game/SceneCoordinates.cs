using System;

namespace Rokin2.Game
{
    public sealed class SceneCoordinates
    {
        private readonly int _x, _y, _z;
        public const double UnitsPerMetre = 100;
        public SceneCoordinates(int x, int y, int z) { _x = x; _y = y; _z = z; }
        public WorldPosition Project(WorldPosition server) => new WorldPosition(
            (server.X - _x) / UnitsPerMetre, (server.Z - _z) / UnitsPerMetre, -(server.Y - _y) / UnitsPerMetre);
    }
}
