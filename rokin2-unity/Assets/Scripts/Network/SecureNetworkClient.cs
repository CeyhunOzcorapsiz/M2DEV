using System;
using System.Collections.Generic;
using System.IO;
using System.Threading;
using System.Threading.Tasks;
using Rokin2.Protocol;
namespace Rokin2.Network {
    public abstract class SecureNetworkClient : INetworkClient {
        public interface IByteTransport : IDisposable {
            Task<int> ReadAsync(byte[] data,CancellationToken token);
            Task WriteAsync(byte[] data,CancellationToken token);
        }
        protected abstract Task<IByteTransport> OpenAsync(string host,int port,CancellationToken token);
        private sealed class Connection : IDisposable {
            public readonly CancellationTokenSource Stop;
            public readonly SecureSession Session=new();
            public readonly Queue<byte[]> Outgoing=new();
            public IByteTransport? Transport;
            public bool Sending;
            public readonly long Epoch;
            public Connection(CancellationToken token,long epoch) {Epoch=epoch; Stop=CancellationTokenSource.CreateLinkedTokenSource(token); Stop.CancelAfter(TimeSpan.FromSeconds(10));}
            public void Dispose() {Stop.Cancel(); Transport?.Dispose(); Session.Dispose(); Outgoing.Clear(); Stop.Dispose();}
        }
        private readonly object _gate=new();
        private Connection? _connection;
        private SynchronizationContext? _context;
        private long _epoch;
        private readonly Queue<Action> _events=new();
        private bool _eventDrainScheduled;
        private bool _disposed;
        public event Action? OnConnected;
        public event Action<string>? OnDisconnected;
        public event Action<ushort,ReadOnlyMemory<byte>>? OnPacketReceived;
        public bool IsConnected {get {lock(_gate) return _connection?.Session.Ready==true;}}
        public Task ConnectAsync(string host,int port,CancellationToken ct=default)=>ConnectEndpointAsync(host,port,ct);
        protected async Task ConnectEndpointAsync(string host,int port,CancellationToken ct) {
            Disconnect("Reconnecting");
            Connection c;
            lock(_gate) {
                if(_disposed) throw new ObjectDisposedException(GetType().Name);
                _context=SynchronizationContext.Current;
                _epoch++;
                c=new Connection(ct,_epoch); _connection=c;
                c.Session.SendHandshake+=data=>Queue(c,data);
                c.Session.OnReady+=()=>{c.Stop.CancelAfter(Timeout.Infinite); Dispatch(c,()=>OnConnected?.Invoke());};
                c.Session.OnPacket+=(header,data)=>Dispatch(c,()=>OnPacketReceived?.Invoke(header,data));
            }
            try {
                var transport=await OpenAsync(host,port,c.Stop.Token);
                lock(_gate) {if(_connection!=c) {transport.Dispose(); return;} c.Transport=transport;}
                _=ReadLoop(c);
            } catch {Close(c,"Connection failed"); throw;}
        }
        private void Dispatch(Connection c,Action action) {
            // Deliver packets read before EOF, before the disconnect event. A fast
            // auth server may close immediately after AuthSuccess. New connections
            // still fence stale callbacks by epoch.
            ScheduleEvent(()=>{if(_epoch==c.Epoch) action();});
        }
        private void ScheduleEvent(Action action) {
            lock(_gate) {
                _events.Enqueue(action);
                if(_eventDrainScheduled) return;
                _eventDrainScheduled=true;
            }
            if(_context==null) DrainEvents(); else _context.Post(_=>DrainEvents(),null);
        }
        private void DrainEvents() {
            while(true) {
                lock(_gate) {
                    if(_events.Count==0) {_eventDrainScheduled=false;return;}
                    var action=_events.Dequeue();
                    try {action();} catch(Exception error) {Disconnect("Packet handler failed ("+error.GetType().Name+")");}
                }
            }
        }
        private async Task ReadLoop(Connection c) {
            var buffer=new byte[8192];
            try {
                while(!c.Stop.IsCancellationRequested) {
                    int count=await c.Transport!.ReadAsync(buffer,c.Stop.Token).ConfigureAwait(false);
                    if(count==0) break;
                    lock(_gate) {if(_connection!=c) return; c.Session.Feed(buffer.AsSpan(0,count));}
                }
                Close(c,"Server closed connection");
            } catch(Exception error) {Close(c,"Secure receive failed ("+error.GetType().Name+")");}
        }
        private void Queue(Connection c,byte[] bytes) {
            if(_connection!=c) return;
            if(c.Outgoing.Count>=128) throw new IOException("Outgoing queue full");
            c.Outgoing.Enqueue(bytes);
            if(!c.Sending) {c.Sending=true; _=WriteLoop(c);}
        }
        private async Task WriteLoop(Connection c) {
            try {
                while(true) {
                    byte[] bytes;
                    lock(_gate) {
                        if(_connection!=c) return;
                        if(c.Outgoing.Count==0) {c.Sending=false; return;}
                        bytes=c.Outgoing.Dequeue();
                    }
                    await c.Transport!.WriteAsync(bytes,c.Stop.Token).ConfigureAwait(false);
                }
            } catch(Exception) {Close(c,"Secure send failed");}
        }
        public void Send(ushort header,ReadOnlySpan<byte> payload) {
            if(payload.Length>PacketFraming.MaxPacketSize-4) throw new InvalidDataException("Packet too large");
            var packet=new byte[4+payload.Length]; PacketFraming.WriteHeader(packet,header,(ushort)packet.Length); payload.CopyTo(packet.AsSpan(4)); SendRaw(packet);
        }
        public void SendRaw(ReadOnlySpan<byte> packet) {
            lock(_gate) {
                var c=_connection;
                if(c==null || !c.Session.Ready) throw new InvalidOperationException("Handshake is not complete");
                try {Queue(c,c.Session.Encode(packet));} catch {Close(c,"Secure send failed"); throw;}
            }
        }
        private void Close(Connection c,string reason) {
            SynchronizationContext? context;
            long epoch;
            lock(_gate) {if(_connection!=c) return; _connection=null; context=_context; epoch=_epoch; c.Dispose();}
            ScheduleEvent(()=>{if(_epoch==epoch && _connection==null) OnDisconnected?.Invoke(reason);});
        }
        public void Disconnect(string reason="Client requested disconnect") {lock(_gate) {if(_connection!=null) Close(_connection,reason);}}
        public void Dispose() {Disconnect("Client disposed"); _disposed=true;}
    }
}
