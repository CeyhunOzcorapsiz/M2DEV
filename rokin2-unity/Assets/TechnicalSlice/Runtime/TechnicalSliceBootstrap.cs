#if UNITY_5_3_OR_NEWER
using System;
using System.Collections.Generic;
using System.Collections;
using System.IO;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using Rokin2.Game;
using Rokin2.Network;
using Rokin2.Protocol;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Rokin2.TechnicalSlice
{
    public sealed class TechnicalSliceBootstrap : MonoBehaviour
    {
        public Material SurfaceMaterial;
        public Material ActorMaterial;
        public GameEngine Engine { get; private set; }
        public int ActorCount => _actors.Count;
        public int LootCount => _loot.Count;
        private readonly Dictionary<uint, GameObject> _actors = new();
        private readonly Dictionary<uint, GameObject> _loot = new();
        private Camera _camera;
        private GameObject _floor;
        private SceneCoordinates _coordinates;
        private string _username = "", _password = "", _version = "0", _message = "Yerel sunucuya bağlanın.";
        private bool _showPassword, _active, _moving, _predicted, _automatedRun;
        private WorldPosition _predictedPosition;
        private float _nextMove;
        private uint _selected;

        private void Awake()
        {
#if ENABLE_UNITY_TECHNICAL_SLICE
            _active = true;
            _automatedRun = Environment.GetCommandLineArgs().Contains("--rokin-live");
            Application.targetFrameRate = 60;
            var cameraObject = new GameObject("Slice Camera"); cameraObject.transform.SetParent(transform);
            _camera = cameraObject.AddComponent<Camera>(); _camera.tag = "MainCamera";
            _camera.clearFlags = CameraClearFlags.SolidColor; _camera.backgroundColor = new Color(.035f, .05f, .075f);
            _camera.transform.position = new Vector3(0, 14, -10); _camera.transform.LookAt(Vector3.zero);
            var lightObject = new GameObject("Slice Light"); lightObject.transform.SetParent(transform);
            lightObject.transform.rotation = Quaternion.Euler(50, -25, 0);
            lightObject.AddComponent<Light>().type = LightType.Directional;
            _floor = CreatePrimitive("Diagnostic grid (not server terrain)", PrimitiveType.Plane, Color.gray, false);
            _floor.transform.localScale = new Vector3(8, 1, 8); _floor.transform.position = new Vector3(0, -.1f, 0);
            Bind(new GameEngine(new TcpNetworkClient()));
            if (_automatedRun) gameObject.AddComponent<LiveAcceptanceRunner>().Begin(this);
            if (Environment.GetCommandLineArgs().Contains("--rokin-smoke")) StartCoroutine(CaptureSmoke());
#endif
        }

        [Serializable] private sealed class SmokeEvidence
        {
            public string scenario = "PC login and diagnostic geometry; no live server acceptance";
            public string unityVersion;
            public bool nativeCipherLoaded;
            public bool connectedToGame;
            public int width, height;
        }
        private IEnumerator CaptureSmoke()
        {
            Application.runInBackground = true;
            using (var cipher = new SecureSession()) { }
            yield return new WaitForEndOfFrame(); yield return new WaitForEndOfFrame();
            string output = Path.GetDirectoryName(Application.dataPath);
            ScreenCapture.CaptureScreenshot(Path.Combine(output, "scene-smoke.png"));
            File.WriteAllText(Path.Combine(output, "player-smoke.json"), JsonUtility.ToJson(new SmokeEvidence {
                unityVersion = Application.unityVersion, nativeCipherLoaded = true,
                connectedToGame = Engine.State == GameState.InGame, width = Screen.width, height = Screen.height
            }, true));
            yield return new WaitForSecondsRealtime(1);
            Application.Quit(0);
        }

        public void Bind(GameEngine engine)
        {
            if (!_active) throw new InvalidOperationException("ENABLE_UNITY_TECHNICAL_SLICE is disabled");
            if (Engine != null) { Unbind(); Engine.Dispose(); }
            foreach (var item in _actors.Values) DestroyVisual(item); _actors.Clear();
            foreach (var item in _loot.Values) DestroyVisual(item); _loot.Clear();
            _coordinates = null; _predicted = _moving = false;
            Engine = engine ?? throw new ArgumentNullException(nameof(engine));
            Engine.Entities.OnEntitySpawned += RefreshEntity; Engine.Entities.OnEntityUpdated += RefreshEntity;
            Engine.Entities.OnEntityDespawned += RemoveActor;
            Engine.GroundLoot.OnLootAdded += RefreshLoot; Engine.GroundLoot.OnLootUpdated += RefreshLoot;
            Engine.GroundLoot.OnLootRemoved += RemoveLoot;
            Engine.OnStateChanged += StateChanged;
            Engine.OnLoginFailed += LoginFailed;
            Engine.Combat.OnDamageReceived += DamageReceived;
        }

        private void Unbind()
        {
            Engine.Entities.OnEntitySpawned -= RefreshEntity; Engine.Entities.OnEntityUpdated -= RefreshEntity;
            Engine.Entities.OnEntityDespawned -= RemoveActor;
            Engine.GroundLoot.OnLootAdded -= RefreshLoot; Engine.GroundLoot.OnLootUpdated -= RefreshLoot;
            Engine.GroundLoot.OnLootRemoved -= RemoveLoot;
            Engine.OnStateChanged -= StateChanged; Engine.OnLoginFailed -= LoginFailed;
            Engine.Combat.OnDamageReceived -= DamageReceived;
        }

        private void StateChanged(GameState state)
        {
            if (state == GameState.Connecting || state == GameState.Disconnected) {
                _coordinates = null; _predicted = _moving = false; _selected = 0;
            }
            if (state == GameState.Connecting) _message = "Bağlantı kuruluyor…";
            if (state == GameState.InGame) _message = "Oyun sunucusuna bağlandı.";
            if (state == GameState.Connected && !_automatedRun) {
                try { Engine.Login(_username, _password); }
                finally { ClearPassword(); }
            }
            if (state == GameState.Disconnected) { ClearPassword(); _message = "Bağlantı kapandı. Yeniden giriş gerekli."; }
        }
        private void LoginFailed(string status) { ClearPassword(); _message = "Giriş sonucu: " + status; }
        private void ClearPassword() { _password = string.Empty; _showPassword = false; }
        private void DamageReceived(uint target, int damage, DamageFlag flags) => _message = $"Sunucu hasarı: {target} / {damage} ({flags})";

        private async Task Connect()
        {
            if (Engine.State != GameState.Disconnected && Engine.State != GameState.Connected) return;
            if (Encoding.UTF8.GetByteCount(_username) > AuthConstants.LoginMaxLen || string.IsNullOrWhiteSpace(_username) ||
                Encoding.UTF8.GetByteCount(_password) > AuthConstants.PasswdMaxLen || _password.Length == 0) {
                _message = "Kullanıcı adı veya şifre uzunluğu geçersiz."; return;
            }
            try {
                Engine.SetClientVersion(_version);
                if (Engine.State == GameState.Connected) { Engine.Login(_username, _password); ClearPassword(); }
                else { _message = "127.0.0.1:11000 bağlantısı kuruluyor…"; await Engine.ConnectAsync("127.0.0.1", 11000); }
            } catch (Exception error) { ClearPassword(); _message = "Bağlantı hatası: " + error.GetType().Name; }
        }

        private GameObject CreatePrimitive(string label, PrimitiveType shape, Color tint, bool clickable)
        {
            var item = GameObject.CreatePrimitive(shape); item.name = label; item.transform.SetParent(transform);
            var source = clickable ? ActorMaterial : SurfaceMaterial;
            if (source == null) throw new InvalidOperationException("Prepare PC Slice must assign URP materials before Play");
            var material = new Material(source); material.color = tint; item.GetComponent<Renderer>().sharedMaterial = material;
            if (!clickable) Destroy(item.GetComponent<Collider>());
            return item;
        }
        private static Color EntityColor(Entity entity) => entity.Type switch {
            CharacterType.Player => new Color(.15f, .65f, .95f),
            CharacterType.Monster => new Color(.95f, .25f, .2f),
            CharacterType.Stone => new Color(.65f, .3f, .85f),
            _ => new Color(.25f, .8f, .5f)
        };
        private static Vector3 AsVector(WorldPosition value) => new Vector3((float)value.X, (float)value.Y, (float)value.Z);

        private void RefreshEntity(Entity entity)
        {
            if (_coordinates == null) {
                var local = Engine.Entities.LocalPlayer;
                if (local == null) return;
                _coordinates = new SceneCoordinates(local.X, local.Y, local.Z);
                foreach (var existing in Engine.Entities.AllEntities) RefreshEntity(existing);
                foreach (var ground in Engine.GroundLoot.Items) RefreshLoot(ground);
            }
            if (!_actors.TryGetValue(entity.VID, out var actor)) {
                actor = CreatePrimitive("Actor " + entity.VID, entity.Type == CharacterType.Stone ? PrimitiveType.Cube : PrimitiveType.Capsule, EntityColor(entity), true);
                var target = actor.AddComponent<SliceTarget>(); target.VID = entity.VID;
                _actors.Add(entity.VID, actor);
            }
            actor.transform.localScale = entity.IsDead ? new Vector3(1, .2f, 1) : Vector3.one;
            actor.GetComponent<Renderer>().sharedMaterial.color = entity.IsDead ? Color.gray : EntityColor(entity);
            if (entity.VID == Engine.Entities.LocalPlayerVID) { _predicted = false; _predictedPosition = entity.SamplePosition(Engine.Clock.Now); }
        }
        private void RefreshLoot(GroundItem item)
        {
            if (_coordinates == null) return;
            if (!_loot.TryGetValue(item.VID, out var visual)) {
                visual = CreatePrimitive("Loot " + item.VID, PrimitiveType.Cube, new Color(1, .75f, .2f), true);
                visual.transform.localScale = Vector3.one * .35f;
                var target = visual.AddComponent<SliceTarget>(); target.VID = item.VID; target.IsLoot = true;
                _loot.Add(item.VID, visual);
            }
            visual.transform.position = AsVector(_coordinates.Project(new WorldPosition(item.X, item.Y, item.Z))) + Vector3.up * .2f;
        }
        private static void DestroyVisual(GameObject item)
        {
            var renderer = item.GetComponent<Renderer>(); if (renderer != null) Destroy(renderer.sharedMaterial);
            Destroy(item);
        }
        private void RemoveActor(uint vid) { if (_actors.TryGetValue(vid, out var item)) { _actors.Remove(vid); DestroyVisual(item); } }
        private void RemoveLoot(uint vid) { if (_loot.TryGetValue(vid, out var item)) { _loot.Remove(vid); DestroyVisual(item); } }

        private void Update()
        {
            if (!_active || Engine == null || _coordinates == null) return;
            HandleInput();
            foreach (var entity in Engine.Entities.AllEntities) {
                if (!_actors.TryGetValue(entity.VID, out var actor)) continue;
                var point = entity.VID == Engine.Entities.LocalPlayerVID && _predicted ? _predictedPosition :
                    (Engine.Clock.IsSynchronized ? entity.SamplePosition(Engine.Clock.Now) : new WorldPosition(entity.X, entity.Y, entity.Z));
                actor.transform.position = AsVector(_coordinates.Project(point)) + Vector3.up * (entity.IsDead ? .2f : 1);
                actor.transform.rotation = Quaternion.Euler(0, entity.Angle, 0);
                if (entity.VID == Engine.Entities.LocalPlayerVID) {
                    var focus = actor.transform.position;
                    _camera.transform.position = focus + new Vector3(0, 14, -10); _camera.transform.LookAt(focus);
                    _floor.transform.position = new Vector3(focus.x, -.1f, focus.z);
                }
            }
        }

        private void HandleInput()
        {
            if (_automatedRun) return;
            if (Engine.State != GameState.InGame || GUIUtility.keyboardControl != 0 || !Application.isFocused) return;
            var local = Engine.Entities.LocalPlayer;
            if (local == null || local.IsDead) return;
            var keyboard = Keyboard.current;
            var direction = keyboard == null ? Vector2.zero : new Vector2(
                (keyboard.dKey.isPressed ? 1 : 0) - (keyboard.aKey.isPressed ? 1 : 0),
                (keyboard.sKey.isPressed ? 1 : 0) - (keyboard.wKey.isPressed ? 1 : 0));
            if (Engine.Clock.IsSynchronized && local.MovingSpeed != 0) {
                if (direction.sqrMagnitude > 0) {
                    if (!_predicted) _predictedPosition = local.SamplePosition(Engine.Clock.Now);
                    direction.Normalize();
                    // Diagnostic prediction only. Race motion speed/terrain are not imported yet.
                    double step = Math.Min(Time.unscaledDeltaTime, .1f) * 200 * local.MovingSpeed / 100d;
                    double x = Math.Clamp(_predictedPosition.X + direction.x * step, int.MinValue, int.MaxValue);
                    double y = Math.Clamp(_predictedPosition.Y + direction.y * step, int.MinValue, int.MaxValue);
                    _predictedPosition = new WorldPosition(x, y, local.Z); _predicted = _moving = true;
                    if (Time.unscaledTime >= _nextMove) {
                        _nextMove = Time.unscaledTime + .1f;
                        byte rotation = (byte)((Mathf.Atan2(direction.x, -direction.y) * Mathf.Rad2Deg + 360) % 360 / 5);
                        Engine.SendMove(MoveFuncType.Move, rotation, (int)x, (int)y, Engine.Clock.Now);
                    }
                } else if (_moving) {
                    _moving = false;
                    Engine.SendMove(MoveFuncType.Wait, 0, (int)_predictedPosition.X, (int)_predictedPosition.Y, Engine.Clock.Now);
                }
            }
            var mouse = Mouse.current;
            if (mouse != null && mouse.leftButton.wasPressedThisFrame && mouse.position.ReadValue().x > 310) {
                GUI.FocusControl(null);
                if (Physics.Raycast(_camera.ScreenPointToRay(mouse.position.ReadValue()), out var hit, 500)) {
                    var target = hit.collider.GetComponent<SliceTarget>();
                    if (target != null) {
                        if (target.IsLoot) Engine.GroundLoot.TryPickup(target.VID); else _selected = target.VID;
                    }
                }
            }
            if (keyboard != null && keyboard.spaceKey.wasPressedThisFrame && _selected != 0) {
                var target = Engine.Entities.GetEntity(_selected);
                if (target != null && !target.IsDead && (target.Type == CharacterType.Monster || target.Type == CharacterType.Stone))
                    Engine.Combat.Attack(target.VID);
            }
        }

        private void OnGUI()
        {
            if (!_active) { GUI.Label(new Rect(20, 20, 700, 30), "ENABLE_UNITY_TECHNICAL_SLICE kapalı; bağlantı başlatılmadı."); return; }
            if (Event.current.type == EventType.MouseDown && Event.current.mousePosition.x > 310) GUI.FocusControl(null);
            GUILayout.BeginArea(new Rect(12, 12, 290, Screen.height - 24), GUI.skin.box);
            GUILayout.Label("Rokin2 — PC teknik dilimi"); GUILayout.Label(Engine.State.ToString());
            GUI.enabled = !_automatedRun;
            GUILayout.Label("Temsili test düzlemi; gerçek harita/animasyon değildir.");
            if (Engine.State == GameState.Disconnected || Engine.State == GameState.Connected) {
                GUILayout.Label("Kullanıcı adı"); _username = GUILayout.TextField(_username, 30);
                GUILayout.Label("Şifre");
                _password = _showPassword ? GUILayout.TextField(_password, 16) : GUILayout.PasswordField(_password, '●', 16);
                _showPassword = GUILayout.Toggle(_showPassword, "Şifreyi göster");
                GUILayout.Label("Sunucudaki VERSION değeri"); _version = GUILayout.TextField(_version, 10);
                if (GUILayout.Button("Yerel sunucuya giriş")) { GUI.FocusControl(null); _ = Connect(); }
                GUILayout.Label("Şifre kaydedilmez. Auth:11000 / Game:11011");
            } else if (Engine.State == GameState.CharacterSelect) {
                for (byte slot = 0; slot < AuthConstants.PlayerPerAccount; slot++) {
                    var character = Engine.AccountCharacters[slot]; GUI.enabled = !_automatedRun && character.ID != 0;
                    if (GUILayout.Button(character.ID == 0 ? "Boş yuva" : $"{character.GetName()} — Lv{character.Level}")) {
                        GUI.FocusControl(null); Engine.SelectCharacter(slot);
                    }
                }
                GUI.enabled = !_automatedRun; GUILayout.Label("Bu dilim mevcut karakterle test edilir.");
            } else if (Engine.State == GameState.InGame) {
                GUILayout.Label("WASD: tahmini hareket\nMob/metin seç + Space: saldırı\nYerdeki küpe tıkla: toplama");
                GUILayout.Label("Hareket: " + (Engine.Clock.IsSynchronized ? "sunucu saati alındı" : "sunucu saati bekleniyor"));
                GUILayout.Label($"Entity: {_actors.Count}  Loot: {_loot.Count}\nHedef VID: {_selected}");
                for (ushort cell = 0; cell < 12; cell++) {
                    var item = Engine.Inventory.GetItem(WindowType.Inventory, cell);
                    if (item != null) GUILayout.Label($"[{cell}] vnum {item.Vnum} × {item.Count}");
                }
                if (GUILayout.Button("Relog — yeni giriş")) Engine.Relog();
            }
            if (Engine.State != GameState.Disconnected && GUILayout.Button("Bağlantıyı kapat")) Engine.Disconnect();
            GUILayout.Label(_message); GUILayout.EndArea(); GUI.enabled = true;
        }
        internal void ShowDiagnosticPrediction(WorldPosition position) { _predictedPosition = position; _predicted = true; }
        private void OnDestroy()
        {
            ClearPassword();
            if (Engine != null) { Unbind(); Engine.Dispose(); }
            foreach (var item in _actors.Values) DestroyVisual(item); _actors.Clear();
            foreach (var item in _loot.Values) DestroyVisual(item); _loot.Clear();
            if (_floor != null) DestroyVisual(_floor);
        }
    }
}
#endif
