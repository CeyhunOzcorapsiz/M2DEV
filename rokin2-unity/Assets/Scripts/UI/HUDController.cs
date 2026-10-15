using System;
using Rokin2.Game;

namespace Rokin2.UI
{
    public class HUDController
    {
        private readonly GameEngine _engine;

        public int CurrentHP { get; set; } = 1000;
        public int MaxHP { get; set; } = 1000;
        public int CurrentSP { get; set; } = 500;
        public int MaxSP { get; set; } = 500;

        public uint TargetVID { get; set; } = 0;
        public string TargetName { get; set; } = string.Empty;
        public uint CurrentDPS => _engine.Combat.DPS;
        public long TotalDamage => _engine.Combat.TotalDamage;

        public int PosX => _engine.Entities.LocalPlayer?.X ?? 0;
        public int PosY => _engine.Entities.LocalPlayer?.Y ?? 0;

        public HUDController(GameEngine engine)
        {
            _engine = engine;
            _engine.Combat.OnDamageReceived += HandleDamage;
        }

        private void HandleDamage(uint targetVID, int damage, Protocol.DamageFlag flag)
        {
            TargetVID = targetVID;
            var target = _engine.Entities.GetEntity(targetVID);
            if (target != null)
            {
                TargetName = target.Name;
            }
        }
    }

    public class LoginWindow
    {
        public string Host { get; set; } = "127.0.0.1";
        public int Port { get; set; } = 13000;
        public string Username { get; set; } = string.Empty;
        public bool RememberUsername { get; set; } = true;

        // Security rule: Password is NEVER saved or serialized to config files
        public string Password { get; set; } = string.Empty;

        public void ClearPassword()
        {
            Password = string.Empty;
        }
    }
}
