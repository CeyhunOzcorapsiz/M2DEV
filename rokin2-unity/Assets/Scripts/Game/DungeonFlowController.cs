using System;
using Rokin2.Network;
using Rokin2.Protocol;

namespace Rokin2.Game
{
    public class DungeonStageInfo
    {
        public byte Stage { get; set; }
        public DungeonGoalKind GoalKind { get; set; }
        public ushort Progress { get; set; }
        public ushort Target { get; set; }
        public ushort ElapsedSec { get; set; }
        public ushort LimitSec { get; set; }
        public bool IsCleared { get; set; }

        public float ProgressPercent => Target > 0 ? Math.Clamp((float)Progress / Target * 100f, 0f, 100f) : 0f;
        public int RemainingSec => Math.Max(0, (int)LimitSec - (int)ElapsedSec);

        public string GoalDescription => GoalKind switch
        {
            DungeonGoalKind.Monsters => $"Canavarları Yok Et: {Progress}/{Target}",
            DungeonGoalKind.Stones => $"Metin Taşlarını Kır: {Progress}/{Target}",
            DungeonGoalKind.Bosses => $"Zindan Bossunu Katlet: {Progress}/{Target}",
            _ => "Hedef Bekleniyor..."
        };
    }

    public class DungeonFlowController
    {
        private readonly INetworkClient _network;
        public DungeonStageInfo? ActiveStage { get; private set; }

        public event Action<DungeonStageInfo>? OnDungeonHudUpdated;

        public DungeonFlowController(INetworkClient network)
        {
            _network = network;
        }

        public void HandleHudPacket(GCDungeonHudPacket packet)
        {
            if(packet.Header!=DungeonFlowConstants.GCHeader || packet.Length!=15 || packet.Kind>3 || packet.Cleared>1 || packet.Progress>packet.Target) return;
            if(packet.Kind==0) { ClearDungeonState(); return; }
            ActiveStage = new DungeonStageInfo
            {
                Stage = packet.Stage,
                GoalKind = packet.GoalKind,
                Progress = packet.Progress,
                Target = packet.Target,
                ElapsedSec = packet.ElapsedSec,
                LimitSec = packet.LimitSec,
                IsCleared = packet.IsCleared
            };

            OnDungeonHudUpdated?.Invoke(ActiveStage);
        }

        public void ClearDungeonState()
        {
            ActiveStage = null;
            OnDungeonHudUpdated?.Invoke(null!);
        }
    }
}
