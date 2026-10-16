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
            public string scope = "Programmatic typed packets in Windows Unity player; keyboard UX, real terrain/animation and dungeon acceptance remain open";
        }
        private readonly Evidence _evidence = new Evidence();
        private TechnicalSliceBootstrap _view;
        private GameEngine _actor, _observer;
        private string _failure = "";
        private string _output;
        private bool _collectMovement;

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
        private void Attach(GameEngine engine, string user, string password, List<string> states)
        {
            if (!user.StartsWith("u04probe", StringComparison.Ordinal) || password.Length == 0)
                throw new InvalidOperationException("Dedicated local fixture credentials required");
            engine.SetClientVersion(Environment.GetEnvironmentVariable("ROKIN_LIVE_SERVER_VERSION") ?? "1215955205");
            engine.SetGamePort(Port("ROKIN_LIVE_GAME_PORT", 21011));
            engine.OnStateChanged += state => {
                states.Add(state.ToString());
                if (state == GameState.Disconnected) _failure = "Live session disconnected: " + engine.LastDisconnectReason;
                if (state == GameState.Connected) { engine.Login(user, password); password = ""; }
                if (state == GameState.CharacterSelect) engine.SelectCharacter(0);
            };
            engine.OnLoginFailed += status => _failure = "Fixture login rejected: " + status;
        }
        private async Task WaitFor(Func<bool> condition, float seconds, string stage)
        {
            float deadline = Time.realtimeSinceStartup + seconds;
            while (!condition()) {
                if (!string.IsNullOrEmpty(_failure)) throw new InvalidOperationException(_failure);
                if (_evidence.actorVID != 0 && _actor.State == GameState.Disconnected)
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
            _observer = new GameEngine(new TcpNetworkClient(), () => {
                var transport = new TcpNetworkClient();
                transport.OnPacketReceived += ObserverPacket;
                return transport;
            });
            Attach(_observer, TakeSecret("ROKIN_LIVE_OBSERVER_USER"), TakeSecret("ROKIN_LIVE_OBSERVER_PASSWORD"), _evidence.observerStates);
            Attach(_actor, TakeSecret("ROKIN_LIVE_USER"), TakeSecret("ROKIN_LIVE_PASSWORD"), _evidence.actorStates);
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
            if (_actor.State != GameState.InGame || _observer.State != GameState.InGame)
                throw new InvalidOperationException("A live session disconnected during acceptance");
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
