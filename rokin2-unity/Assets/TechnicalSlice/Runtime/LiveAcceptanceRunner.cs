#if UNITY_5_3_OR_NEWER && ENABLE_UNITY_TECHNICAL_SLICE
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using Rokin2.Game;
using Rokin2.Network;
using Rokin2.Protocol;
using UnityEngine;

namespace Rokin2.TechnicalSlice
{
    // Explicit local diagnostics: uses real loopback auth/game, never fake packets.
    // The observer proves the server broadcast our movement; SendRaw alone is not success.
    public sealed class LiveAcceptanceRunner : MonoBehaviour
    {
        [Serializable] private sealed class Evidence
        {
            public bool success, liveServer = true, unityPlayer = true;
            public string error = "", unityVersion, actorDisconnectReason, observerDisconnectReason, runId, utc;
            public List<string> actorStates = new List<string>(), observerStates = new List<string>();
            public uint actorVID, observerVID, targetVID;
            public int startX, startY, sentX, sentY, observedX, observedY, damage, actorVisuals, movementSteps, attackRequests;
            public bool moveObservedByOtherClient, stopObservedByOtherClient;
            public bool fullSystems, sealEquipped, sealUnequipped, sealReequipped, tempoTriggered;
            public bool wrongOwnerRejected, lootRemovedBoth, sessionCleared;
            public int sealWearCell, tempoDamage, lootCount, relogCount;
            public int ownerLootDistance, otherLootDistance;
            public uint lootVID;
            public List<uint> relogVIDs = new List<uint>();
            public string scope = "Programmatic typed packets in Windows Unity player; keyboard UX, real terrain/animation and dungeon acceptance remain open";
        }
        private readonly Evidence _evidence = new Evidence();
        private TechnicalSliceBootstrap _view;
        private GameEngine _actor, _observer;
        private string _failure = "";
        private string _output;
        private bool _collectMovement;
        private bool _expectedActorDisconnect;
        private SealVaultResult? _sealReply;

        public void Begin(TechnicalSliceBootstrap view)
        {
            _view = view; _actor = view.Engine;
            _evidence.runId = Environment.GetEnvironmentVariable("ROKIN_LIVE_RUN_ID") ?? "";
            _output = Environment.GetEnvironmentVariable("ROKIN_LIVE_EVIDENCE_DIR") ?? Path.GetDirectoryName(Application.dataPath);
            StartCoroutine(RunAndExit());
        }
        private IEnumerator RunAndExit()
        {
            Application.runInBackground = true;
            var task = Run();
            while (!task.IsCompleted) yield return null;
            if (task.IsFaulted) _evidence.error = task.Exception.GetBaseException().Message;
            _evidence.success = task.Status == TaskStatus.RanToCompletion;
            _evidence.unityVersion = Application.unityVersion;
            _evidence.utc = DateTime.UtcNow.ToString("O");
            _evidence.actorVisuals = _view.ActorCount;
            _evidence.actorDisconnectReason = _actor.LastDisconnectReason;
            _evidence.observerDisconnectReason = _observer?.LastDisconnectReason ?? "";
            Directory.CreateDirectory(_output);
            yield return new WaitForEndOfFrame(); yield return new WaitForEndOfFrame();
            ScreenCapture.CaptureScreenshot(Path.Combine(_output, "live-scene.png"));
            File.WriteAllText(Path.Combine(_output, "live-result.json"), JsonUtility.ToJson(_evidence, true));
            yield return new WaitForSecondsRealtime(1);
            _observer?.Dispose(); _actor.Disconnect();
            Application.Quit(_evidence.success ? 0 : 1);
        }
        private void Attach(GameEngine engine, string user, string password, List<string> states, int logins = 1)
        {
            if (!user.StartsWith("u04probe", StringComparison.Ordinal) || password.Length == 0)
                throw new InvalidOperationException("Dedicated local fixture credentials required");
            engine.SetClientVersion(Environment.GetEnvironmentVariable("ROKIN_LIVE_SERVER_VERSION") ?? "1215955205");
            engine.SetGamePort(Port("ROKIN_LIVE_GAME_PORT", 21011));
            // Only this explicit acceptance runner retains a bounded in-memory
            // credential queue. The engine/product login never remembers passwords.
            var credentials = new Queue<string>(Enumerable.Repeat(password, logins));
            password = "";
            engine.OnStateChanged += state => {
                states.Add(state.ToString());
                if (state == GameState.Disconnected && !(engine == _actor && _expectedActorDisconnect))
                    _failure = "Live session disconnected: " + engine.LastDisconnectReason;
                if (state == GameState.Connected) {
                    if (credentials.Count == 0) { _failure = "Acceptance login allowance exhausted"; return; }
                    engine.Login(user, credentials.Dequeue());
                }
                if (state == GameState.CharacterSelect) engine.SelectCharacter(0);
            };
            engine.OnLoginFailed += status => _failure = "Fixture login rejected: " + status;
        }
        private async Task WaitFor(Func<bool> condition, float seconds, string stage)
        {
            float deadline = Time.realtimeSinceStartup + seconds;
            while (!condition()) {
                if (!string.IsNullOrEmpty(_failure)) throw new InvalidOperationException(_failure);
                if (_evidence.actorVID != 0 && _actor.State == GameState.Disconnected && !_expectedActorDisconnect)
                    throw new InvalidOperationException("Actor disconnected: " + _actor.LastDisconnectReason);
                if (_evidence.observerVID != 0 && _observer.State == GameState.Disconnected)
                    throw new InvalidOperationException("Observer disconnected: " + _observer.LastDisconnectReason);
                if (Time.realtimeSinceStartup > deadline) throw new TimeoutException(stage);
                await Task.Delay(25);
            }
        }
        private static string TakeSecret(string key)
        {
            string value = Environment.GetEnvironmentVariable(key) ?? "";
            Environment.SetEnvironmentVariable(key, null); return value;
        }
        private static int Port(string key, int fallback)
        {
            string value = Environment.GetEnvironmentVariable(key);
            if (value == null) return fallback;
            if (!int.TryParse(value, out int port) || port < 1 || port > 65535)
                throw new InvalidOperationException("Invalid local acceptance port");
            return port;
        }
        private async Task Run()
        {
            _evidence.fullSystems = Environment.GetEnvironmentVariable("ROKIN_LIVE_SYSTEMS") == "1";
            _observer = new GameEngine(new TcpNetworkClient(), () => {
                var transport = new TcpNetworkClient();
                transport.OnPacketReceived += ObserverPacket;
                return transport;
            });
            Attach(_observer, TakeSecret("ROKIN_LIVE_OBSERVER_USER"), TakeSecret("ROKIN_LIVE_OBSERVER_PASSWORD"), _evidence.observerStates);
            Attach(_actor, TakeSecret("ROKIN_LIVE_USER"), TakeSecret("ROKIN_LIVE_PASSWORD"), _evidence.actorStates,
                _evidence.fullSystems ? 3 : 1);
            _actor.OnSealVaultResult += result => _sealReply = result;
            int authPort = Port("ROKIN_LIVE_AUTH_PORT", 21000);
            await _observer.ConnectAsync("127.0.0.1", authPort);
            await WaitFor(() => _observer.State == GameState.InGame, 30, "Observer world entry");
            await _actor.ConnectAsync("127.0.0.1", authPort);
            await WaitFor(() => _actor.State == GameState.InGame, 30, "Actor world entry");
            await WaitFor(() => _actor.Clock.IsSynchronized && _actor.Entities.LocalPlayer != null, 15, "Server clock/main character");
            var local = _actor.Entities.LocalPlayer;
            _evidence.actorVID = local.VID; _evidence.observerVID = _observer.Entities.LocalPlayerVID;
            _evidence.startX = local.X; _evidence.startY = local.Y;
            await WaitFor(() => _observer.Entities.GetEntity(local.VID) != null, 10, "Actor visible to observer");
            // Let real login quests/inventory arrive before exercising movement.
            await Task.Delay(5000);
            if (!string.IsNullOrEmpty(_failure)) throw new InvalidOperationException(_failure);
            if (_evidence.fullSystems) await ExerciseSeal();
            Entity Nearest(int x, int y) => _actor.Entities.AllEntities
                .Where(e => !e.IsDead && (e.Type == CharacterType.Monster || e.Type == CharacterType.Stone))
                .OrderBy(e => Math.Pow((double)e.X-x,2)+Math.Pow((double)e.Y-y,2)).FirstOrDefault();
            var target = Nearest(local.X, local.Y) ?? throw new InvalidOperationException("No live PvE target");
            double dx = (double)target.X-local.X, dy = (double)target.Y-local.Y;
            double distance = Math.Sqrt(dx*dx+dy*dy);
            if (distance > 600 || distance < 1) throw new InvalidOperationException("Fixture needs a nearby live target");
            // One small normal move toward the target; never warp or alter server positions.
            await MoveTo(local.X + (int)Math.Round(dx/distance*60), local.Y + (int)Math.Round(dy/distance*60), dx, dy);
            target = Nearest(_evidence.sentX, _evidence.sentY) ?? throw new InvalidOperationException("Target disappeared");
            // Live mobs wander. Approach in bounded normal steps, each confirmed
            // by the other client. Never warp, grant GM powers or expand range.
            for (int step = 0; step < 20 && !target.IsDead; step++) {
                dx = (double)target.X - _evidence.sentX; dy = (double)target.Y - _evidence.sentY;
                distance = Math.Sqrt(dx*dx+dy*dy);
                if (distance <= 180) break;
                await MoveTo(_evidence.sentX + (int)Math.Round(dx/distance*60),
                    _evidence.sentY + (int)Math.Round(dy/distance*60), dx, dy);
            }
            if (target.IsDead || Math.Sqrt(Math.Pow((double)target.X-_evidence.sentX,2)+Math.Pow((double)target.Y-_evidence.sentY,2)) > 180)
                throw new InvalidOperationException("PvE target moved outside normal melee range");
            _evidence.targetVID = target.VID;
            _actor.Combat.OnDamageReceived += (vid, damage, flags) => {
                if (vid == _evidence.targetVID && damage > 0) _evidence.damage += damage;
            };
            for (int attempt=0; attempt<8 && _evidence.damage==0; attempt++) {
                _actor.Combat.Attack(target.VID);
                _evidence.attackRequests++;
                await Task.Delay(700);
            }
            if (_evidence.damage <= 0) throw new InvalidOperationException("No positive authoritative PvE damage received");
            if (_evidence.fullSystems) {
                await ExerciseTempo(target);
                await ExerciseLoot(target);
                await ExerciseRelog(authPort);
            }
            if (_actor.State != GameState.InGame || _observer.State != GameState.InGame)
                throw new InvalidOperationException("A live session disconnected during acceptance");
        }
        private int Count(uint vnum) => _actor.Inventory.ItemsIn(WindowType.Inventory)
            .Where(pair => pair.Value.Vnum == vnum).Sum(pair => (int)pair.Value.Count);
        private bool SealWorn() => _actor.Inventory.ItemsIn(WindowType.Inventory)
            .Any(pair => pair.Value.Vnum == 1205000) && _actor.EmblemState?.ResourceType == 1;
        private bool SealUnique() => new[] { WindowType.Inventory, WindowType.Equipment, WindowType.DragonSoul }
            .SelectMany(window => _actor.Inventory.ItemsIn(window)).Count(pair => pair.Value.Vnum == 1205000) == 1;
        private async Task SealRequest(bool equip, ushort cell, uint sequence)
        {
            for (int attempt = 0; attempt < 10; attempt++) {
                uint current = sequence + (uint)attempt;
                _sealReply = null;
                if (equip) _actor.Inventory.EquipSeal(current, cell, 0);
                else _actor.Inventory.UnequipSeal(current, 0);
                await WaitFor(() => _sealReply?.Sequence == current, 10, "Seal reply missing");
                if (_sealReply.Value.Status == (byte)SealStatus.Ok) return;
                if (_sealReply.Value.Status != (byte)SealStatus.Busy)
                    throw new InvalidOperationException("Seal rejected: " + _sealReply.Value.Status);
                await Task.Delay(1000);
            }
            throw new InvalidOperationException("Seal remained busy");
        }
        private async Task ExerciseSeal()
        {
            await WaitFor(() => _actor.Inventory.GetItem(WindowType.DragonSoul, 256)?.Vnum == 1205000 &&
                _actor.Inventory.GetItem(WindowType.DragonSoul, 0)?.Vnum == 205001, 15, "Wide seal storage fixture missing");
            await SealRequest(true, 256, 100);
            await WaitFor(() => SealWorn() && _actor.Inventory.GetItem(WindowType.DragonSoul, 256) == null,
                10, "Authoritative seal equip snapshot missing");
            if (!SealUnique()) throw new InvalidOperationException("Seal duplicate after equip");
            _evidence.sealWearCell = _actor.Inventory.ItemsIn(WindowType.Inventory).Single(pair => pair.Value.Vnum == 1205000).Key;
            _evidence.sealEquipped = true;
            await SealRequest(false, 0, 120);
            await WaitFor(() => _actor.EmblemState?.ResourceType == 0 && _actor.Inventory.ItemsIn(WindowType.DragonSoul)
                .Any(pair => pair.Value.Vnum == 1205000), 10, "Authoritative seal unequip snapshot missing");
            if (!SealUnique()) throw new InvalidOperationException("Seal duplicate after unequip");
            _evidence.sealUnequipped = true;
            ushort cell = _actor.Inventory.ItemsIn(WindowType.DragonSoul).Single(pair => pair.Value.Vnum == 1205000).Key;
            await SealRequest(true, cell, 140);
            await WaitFor(SealWorn, 10, "Seal re-equip missing");
            if (!SealUnique() || _actor.Inventory.GetItem(WindowType.DragonSoul, 0)?.Vnum != 205001)
                throw new InvalidOperationException("Seal storage sentinel changed");
            _evidence.sealReequipped = true;
        }
        private async Task ExerciseTempo(Entity target)
        {
            if (target.IsDead) throw new InvalidOperationException("Target died before emblem acceptance");
            bool opened = false;
            int baseline = 0;
            void OnState(GCEmblemStatePacket state) {
                if (!opened && (state.Flags & 1) != 0) { baseline = _evidence.damage; opened = true; }
            }
            _actor.OnEmblemState += OnState;
            try {
                _actor.Combat.UseSkill(1, target.VID);
                await WaitFor(() => opened, 10, "Tempo cast window missing");
                var state = _actor.EmblemState.Value;
                if (!int.TryParse(Environment.GetEnvironmentVariable("ROKIN_LIVE_TEMPO_CENTER_MS"), out int center))
                    throw new InvalidOperationException("Production tempo timing missing");
                await Task.Delay(Math.Max(0, center - (int)(state.TotalMs - state.RemainingMs)));
                _actor.Combat.PressTempo(1);
                await WaitFor(() => _actor.EmblemState?.Stacks > 0 && _evidence.damage > baseline,
                    5, "No authoritative tempo stack and damage");
                _evidence.tempoDamage = _evidence.damage - baseline;
                _evidence.tempoTriggered = true;
            } finally { _actor.OnEmblemState -= OnState; }
        }
        private async Task ExerciseLoot(Entity target)
        {
            for (int attempt = 0; attempt < 45 && !target.IsDead; attempt++) {
                _actor.Combat.Attack(target.VID); _evidence.attackRequests++;
                await Task.Delay(700);
            }
            await WaitFor(() => target.IsDead, 10, "Controlled PvE target did not die");
            await WaitFor(() => _actor.GroundLoot.Items.Any(item => item.Vnum == 27001 &&
                item.OwnerName == _actor.Entities.LocalPlayer.Name), 10, "Owned ground loot missing");
            var loot = _actor.GroundLoot.Items.First(item => item.Vnum == 27001 && item.OwnerName == _actor.Entities.LocalPlayer.Name);
            _evidence.lootVID = loot.VID;
            await WaitFor(() => _observer.GroundLoot.GetItem(loot.VID) != null, 10, "Observer ground loot missing");
            // Put the other client inside pickup range too: a distance rejection
            // must not be mistaken for proof of server-side ownership checks.
            for (int step = 0; step < 20; step++) {
                var other = _actor.Entities.GetEntity(_evidence.observerVID);
                double dx = (double)loot.X - other.X, dy = (double)loot.Y - other.Y;
                double distance = Math.Sqrt(dx*dx+dy*dy);
                if (distance <= 180) break;
                int x = other.X + (int)Math.Round(dx/distance*60), y = other.Y + (int)Math.Round(dy/distance*60);
                byte rotation = (byte)((Math.Atan2(dx,-dy)*180/Math.PI+360)%360/5);
                _observer.SendMove(MoveFuncType.Move, rotation, x, y, _observer.Clock.Now);
                await Task.Delay(500);
                _observer.SendMove(MoveFuncType.Wait, rotation, x, y, _observer.Clock.Now);
                await WaitFor(() => _actor.Entities.GetEntity(_evidence.observerVID)?.X == x &&
                    _actor.Entities.GetEntity(_evidence.observerVID)?.Y == y, 10, "Observer approach not broadcast");
            }
            var observerPosition = _actor.Entities.GetEntity(_evidence.observerVID);
            _evidence.otherLootDistance = (int)Math.Sqrt(Math.Pow((double)observerPosition.X-loot.X,2)+Math.Pow((double)observerPosition.Y-loot.Y,2));
            _evidence.ownerLootDistance = (int)Math.Sqrt(Math.Pow((double)_evidence.sentX-loot.X,2)+Math.Pow((double)_evidence.sentY-loot.Y,2));
            if (_evidence.otherLootDistance > 200 || _evidence.ownerLootDistance > 200 ||
                _observer.GroundLoot.GetItem(loot.VID)?.OwnerName != _actor.Entities.LocalPlayer.Name)
                throw new InvalidOperationException("Ownership acceptance preconditions not satisfied");
            int observerBefore = _observer.Inventory.ItemsIn(WindowType.Inventory)
                .Where(pair => pair.Value.Vnum == 27001).Sum(pair => (int)pair.Value.Count);
            if (!_observer.GroundLoot.TryPickup(loot.VID)) throw new InvalidOperationException("Observer pickup request not sent");
            await Task.Delay(800);
            _evidence.wrongOwnerRejected = _observer.GroundLoot.GetItem(loot.VID) != null &&
                _observer.Inventory.ItemsIn(WindowType.Inventory).Where(pair => pair.Value.Vnum == 27001)
                    .Sum(pair => (int)pair.Value.Count) == observerBefore;
            if (!_evidence.wrongOwnerRejected) throw new InvalidOperationException("Wrong owner received loot");
            int before = Count(27001);
            if (!_actor.GroundLoot.TryPickup(loot.VID)) throw new InvalidOperationException("Owner pickup request not sent");
            await WaitFor(() => _actor.GroundLoot.GetItem(loot.VID) == null && _observer.GroundLoot.GetItem(loot.VID) == null &&
                Count(27001) == before + 1, 10, "Authoritative pickup inventory/delete missing");
            _evidence.lootCount = Count(27001); _evidence.lootRemovedBoth = true;
        }
        private async Task ExerciseRelog(int authPort)
        {
            _evidence.sessionCleared = true;
            for (int attempt = 0; attempt < 2; attempt++) {
                _expectedActorDisconnect = true;
                _actor.Relog();
                bool cleared = !_actor.Entities.AllEntities.Any() && !_actor.GroundLoot.Items.Any() &&
                    _actor.EmblemState == null && new[] { WindowType.Inventory, WindowType.Equipment, WindowType.DragonSoul }
                        .All(window => !_actor.Inventory.ItemsIn(window).Any());
                _evidence.sessionCleared &= cleared;
                if (!cleared) throw new InvalidOperationException("Relog retained old session data");
                // Allow server logout/save before authenticating again.
                await Task.Delay(2500);
                await _actor.ConnectAsync("127.0.0.1", authPort);
                _expectedActorDisconnect = false;
                await WaitFor(() => _actor.State == GameState.InGame && SealWorn() && Count(27001) == _evidence.lootCount,
                    30, "Relog lost seal or loot");
                if (!SealUnique() || _actor.Inventory.GetItem(WindowType.DragonSoul, 0)?.Vnum != 205001)
                    throw new InvalidOperationException("Relog duplicated/changed seal storage");
                _evidence.relogVIDs.Add(_actor.Entities.LocalPlayerVID);
                _evidence.relogCount++;
            }
        }
        private async Task MoveTo(int x, int y, double dx, double dy)
        {
            _evidence.sentX = x; _evidence.sentY = y;
            _evidence.moveObservedByOtherClient = _evidence.stopObservedByOtherClient = false;
            _collectMovement = true;
            byte rotation = (byte)((Math.Atan2(dx,-dy)*180/Math.PI+360)%360/5);
            _actor.SendMove(MoveFuncType.Move, rotation, x, y, _actor.Clock.Now);
            _view.ShowDiagnosticPrediction(new WorldPosition(x, y, 0));
            await WaitFor(() => _evidence.moveObservedByOtherClient, 10, "No server movement broadcast to observer");
            await Task.Delay(400);
            _actor.SendMove(MoveFuncType.Wait, rotation, x, y, _actor.Clock.Now);
            await WaitFor(() => _evidence.stopObservedByOtherClient, 10, "No server stop broadcast to observer");
            _collectMovement = false;
            _evidence.movementSteps++;
        }
        private void ObserverPacket(ushort header, ReadOnlyMemory<byte> packet)
        {
            // EntityManager correctly clears interpolation on WAIT. Inspect the
            // real decoded game packet, not Entity.Movement (which is then null).
            if (!_collectMovement || header != GCHeaders.Move ||
                !PacketFraming.TryDeserializeExactStruct<GCMovePacket>(packet.Span, out var motion) ||
                motion.VID != _evidence.actorVID || motion.X != _evidence.sentX || motion.Y != _evidence.sentY) return;
            _evidence.observedX = motion.X; _evidence.observedY = motion.Y;
            if (motion.Func == (byte)MoveFuncType.Move) _evidence.moveObservedByOtherClient = true;
            if (motion.Func == (byte)MoveFuncType.Wait) _evidence.stopObservedByOtherClient = true;
        }
        private void OnDestroy() { _observer?.Dispose(); }
    }
}
#endif
