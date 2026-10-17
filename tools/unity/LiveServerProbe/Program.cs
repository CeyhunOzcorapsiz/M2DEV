using System.Collections.Concurrent;
using System.Text.Json;
using Rokin2.Game;
using Rokin2.Network;

// Live local-server diagnostics; never a simulated peer or a production account.
// A single thread owns the engine, as it does in the Unity player.
internal sealed class PumpContext : SynchronizationContext, IDisposable
{
    private readonly BlockingCollection<(SendOrPostCallback, object?)> _queue = new();
    public override void Post(SendOrPostCallback callback, object? state) => _queue.Add((callback, state));
    public void PumpUntil(Task task)
    {
        while (!task.IsCompleted)
            if (_queue.TryTake(out var entry, 100)) entry.Item1(entry.Item2);
        task.GetAwaiter().GetResult();
    }
    public void Dispose() => _queue.Dispose();
}

internal static class Program
{
    public static int Main(string[] args)
    {
        using var context = new PumpContext();
        SynchronizationContext.SetSynchronizationContext(context);
        try { context.PumpUntil(Run(args)); return 0; }
        catch (Exception error) { Console.Error.WriteLine(error.GetType().Name + ": " + error.Message); return 1; }
        finally { SynchronizationContext.SetSynchronizationContext(null); }
    }

    private static async Task Run(string[] args)
    {
        string username = Environment.GetEnvironmentVariable("ROKIN_LIVE_USER") ?? "";
        string password = Environment.GetEnvironmentVariable("ROKIN_LIVE_PASSWORD") ?? "";
        if (!username.StartsWith("u04probe", StringComparison.Ordinal) || string.IsNullOrEmpty(password))
            throw new InvalidOperationException("Only dedicated u04probe fixtures are allowed; supply credentials through environment variables.");
        Environment.SetEnvironmentVariable("ROKIN_LIVE_PASSWORD", null);
        string output = args.Length > 0 ? args[0] : "build/unity-live/probe.json";
        var steps = new List<string>();
        var packets = new Queue<string>();
        TcpNetworkClient Transport() {
            var client = new TcpNetworkClient();
            client.OnPacketReceived += (header, packet) => {
                packets.Enqueue($"{header:X4}:{packet.Length}");
                while (packets.Count > 20) packets.Dequeue();
            };
            return client;
        }
        var entered = new TaskCompletionSource<bool>();
        using var engine = new GameEngine(Transport(), () => Transport());
        engine.SetClientVersion(Environment.GetEnvironmentVariable("ROKIN_LIVE_SERVER_VERSION") ?? "1215955205");
        engine.SetGamePort(int.Parse(Environment.GetEnvironmentVariable("ROKIN_LIVE_GAME_PORT") ?? "21011"));
        engine.OnStateChanged += state => {
            steps.Add(state.ToString()); Console.WriteLine("State: " + state);
            if (state == GameState.Connected) { engine.Login(username, password); password = ""; }
            if (state == GameState.CharacterSelect) engine.SelectCharacter(0);
            if (state == GameState.InGame) entered.TrySetResult(true);
            if (state == GameState.Disconnected) {
                Console.WriteLine("Disconnect reason: " + engine.LastDisconnectReason);
                entered.TrySetException(new InvalidOperationException("Disconnected before world entry: " + engine.LastDisconnectReason));
            }
        };
        engine.OnLoginFailed += status => entered.TrySetException(new InvalidOperationException("Login rejected: " + status));
        try {
            await engine.ConnectAsync("127.0.0.1", int.Parse(Environment.GetEnvironmentVariable("ROKIN_LIVE_AUTH_PORT") ?? "21000"));
            await entered.Task.WaitAsync(TimeSpan.FromSeconds(30));
            await Task.Delay(15000);
            if (engine.State != GameState.InGame) throw new InvalidOperationException("Live session disconnected: " + engine.LastDisconnectReason);
            var local = engine.Entities.LocalPlayer ?? throw new InvalidOperationException("No main character");
            var visible = engine.Entities.AllEntities.Where(e => e.VID != local.VID)
                .Select(e => new { e.VID, e.Type, e.RaceNum, e.X, e.Y,
                    distance = Math.Sqrt(Math.Pow((double)e.X-local.X,2)+Math.Pow((double)e.Y-local.Y,2)) })
                .OrderBy(e => e.distance).Take(12).ToArray();
            var evidence = new { success = true, liveServer = true, unityPlayer = false, steps,
                character = new { local.VID, local.Name, local.X, local.Y, local.MovingSpeed },
                clockKnown = engine.Clock.IsSynchronized, visible };
            Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
            await File.WriteAllTextAsync(output, JsonSerializer.Serialize(evidence, new JsonSerializerOptions { WriteIndented = true }));
            Console.WriteLine(JsonSerializer.Serialize(evidence));
        } catch (Exception error) {
            Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
            await File.WriteAllTextAsync(output, JsonSerializer.Serialize(new {
                success = false, liveServer = true, unityPlayer = false, steps, packets,
                error = error.GetType().Name + ": " + error.Message
            }, new JsonSerializerOptions { WriteIndented = true }));
            throw;
        } finally { password = ""; engine.Disconnect(); }
    }
}
