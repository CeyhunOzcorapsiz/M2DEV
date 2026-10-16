#if UNITY_5_3_OR_NEWER && ENABLE_UNITY_TECHNICAL_SLICE
using System.Collections;
using NUnit.Framework;
using Rokin2.Game;
using Rokin2.Network;
using Rokin2.Protocol;
using Rokin2.TechnicalSlice;
using UnityEngine;
using UnityEngine.TestTools;

public class SceneBindingTests
{
    private sealed class TestNetwork : INetworkClient
    {
        public bool IsConnected => false;
        public event System.Action OnConnected { add {} remove {} }
        public event System.Action<string> OnDisconnected { add {} remove {} }
        public event System.Action<ushort, System.ReadOnlyMemory<byte>> OnPacketReceived { add {} remove {} }
        public System.Threading.Tasks.Task ConnectAsync(string host, int port, System.Threading.CancellationToken ct = default)
            => throw new System.InvalidOperationException("Synthetic view test must not connect");
        public void Send(ushort header, System.ReadOnlySpan<byte> packet) => throw new System.InvalidOperationException("No network in view test");
        public void SendRaw(System.ReadOnlySpan<byte> packet) => throw new System.InvalidOperationException("No network in view test");
        public void Disconnect(string reason = "Test") {}
        public void Dispose() {}
    }
    private static TechnicalSliceBootstrap Create()
    {
        var root = new GameObject("Synthetic view test — not a live game test"); root.SetActive(false);
        var bootstrap = root.AddComponent<TechnicalSliceBootstrap>();
        var shader = Shader.Find("Universal Render Pipeline/Lit"); Assert.IsNotNull(shader);
        bootstrap.SurfaceMaterial = new Material(shader); bootstrap.ActorMaterial = new Material(shader);
        root.SetActive(true); bootstrap.Bind(new GameEngine(new TestNetwork())); return bootstrap;
    }
    private static void Dispose(TechnicalSliceBootstrap bootstrap)
    {
        Object.Destroy(bootstrap.SurfaceMaterial); Object.Destroy(bootstrap.ActorMaterial); Object.Destroy(bootstrap.gameObject);
    }
    [UnityTest]
    public IEnumerator MainCharacterAndLootCreateVisuals_AndDisconnectRemovesThem()
    {
        var bootstrap = Create();
        bootstrap.Engine.Entities.SetMainCharacter(new GCMainCharacterPacket { VID = 101, X = 850000, Y = 12500 });
        bootstrap.Engine.Entities.AddOrUpdate(new GCCharacterAddPacket { VID = 202, Type = (byte)CharacterType.Monster, X = 850100, Y = 12500 });
        bootstrap.Engine.GroundLoot.HandleAdd(new GCItemGroundAddPacket { VID = 303, Vnum = 60064, X = 850200, Y = 12500 });
        yield return null;
        Assert.AreEqual(2, bootstrap.ActorCount); Assert.AreEqual(1, bootstrap.LootCount);
        bootstrap.Engine.Disconnect(); yield return null;
        Assert.AreEqual(0, bootstrap.ActorCount); Assert.AreEqual(0, bootstrap.LootCount);
        Dispose(bootstrap); yield return null;
    }
    [UnityTest]
    public IEnumerator DuplicateAddUpdatesOneVisual_AndDeathChangesIt()
    {
        var bootstrap = Create();
        bootstrap.Engine.Entities.SetMainCharacter(new GCMainCharacterPacket { VID = 101 });
        var add = new GCCharacterAddPacket { VID = 202, Type = (byte)CharacterType.Stone };
        bootstrap.Engine.Entities.AddOrUpdate(add); bootstrap.Engine.Entities.AddOrUpdate(add);
        yield return null; Assert.AreEqual(2, bootstrap.ActorCount);
        bootstrap.Engine.Entities.MarkDead(202); yield return null;
        var targets = bootstrap.GetComponentsInChildren<SliceTarget>();
        foreach (var target in targets) if (target.VID == 202) Assert.Less(target.transform.localScale.y, 1);
        Dispose(bootstrap); yield return null;
    }
    [UnityTest]
    public IEnumerator RebindingDetachesOldEngineEvents()
    {
        var bootstrap = Create(); var retired = bootstrap.Engine;
        bootstrap.Bind(new GameEngine(new TestNetwork()));
        retired.Entities.SetMainCharacter(new GCMainCharacterPacket { VID = 101 });
        yield return null; Assert.AreEqual(0, bootstrap.ActorCount);
        Dispose(bootstrap); yield return null;
    }
}
#endif
