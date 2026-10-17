using System;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Net;
using System.Net.Sockets;
using System.Threading.Tasks;
using Rokin2.Network;
using Rokin2.Protocol;
using Xunit;

public class SecureSessionTests
{
    // These exports use the real production C++ SecureCipher, not a C# fake peer.
    [DllImport("rokin2_crypto", CallingConvention=CallingConvention.Cdecl)] static extern IntPtr rokin_crypto_create();
    [DllImport("rokin2_crypto", CallingConvention=CallingConvention.Cdecl)] static extern void rokin_crypto_destroy(IntPtr c);
    [DllImport("rokin2_crypto", CallingConvention=CallingConvention.Cdecl)] static extern void rokin_test_challenge(IntPtr c, byte[] data);
    [DllImport("rokin2_crypto", CallingConvention=CallingConvention.Cdecl)] static extern int rokin_test_accept(IntPtr c, byte[] challenge, byte[] response, byte[] complete);
    [DllImport("rokin2_crypto", CallingConvention=CallingConvention.Cdecl)] static extern void rokin_crypto_encrypt(IntPtr c, byte[] data, int count);
    [DllImport("rokin2_crypto", CallingConvention=CallingConvention.Cdecl)] static extern void rokin_crypto_decrypt(IntPtr c, byte[] data, int count);

    static byte[] Packet(ushort header,byte[] payload) {
        var packet=new byte[4+payload.Length]; PacketFraming.WriteHeader(packet,header,(ushort)packet.Length); payload.CopyTo(packet,4); return packet;
    }
    sealed class Peer : IDisposable {
        public readonly IntPtr Handle=rokin_crypto_create();
        public readonly byte[] Challenge=new byte[68];
        public Peer(){ Assert.NotEqual(IntPtr.Zero,Handle); rokin_test_challenge(Handle,Challenge); }
        public byte[] Begin()=>Packet(GCHeaders.KeyChallenge,Challenge);
        public byte[] Accept(byte[] response) {
            var token=new byte[72]; Assert.Equal(1,rokin_test_accept(Handle,Challenge.Skip(32).Take(32).ToArray(),response.Skip(4).ToArray(),token));
            return Packet(GCHeaders.KeyComplete,token);
        }
        public byte[] Encrypt(byte[] raw){var copy=raw.ToArray(); rokin_crypto_encrypt(Handle,copy,copy.Length); return copy;}
        public byte[] Decrypt(byte[] raw){var copy=raw.ToArray(); rokin_crypto_decrypt(Handle,copy,copy.Length); return copy;}
        public void Dispose()=>rokin_crypto_destroy(Handle);
    }
    [Fact] public void ProductionCipher_PartialHandshake_CoalescedActivation_AndArbitraryStreamChunks() {
        foreach(int size in new[]{1,2,3,7,63,64,65,8192}) {
            using var peer=new Peer(); using var session=new SecureSession();
            byte[]? response=null; int ready=0; var seen=new System.Collections.Generic.List<byte[]>();
            session.SendHandshake+=r=>response=r;
            session.OnReady+=()=>ready++;
            session.OnPacket+=(h,p)=>seen.Add(p.ToArray());
            Assert.Throws<InvalidOperationException>(()=>session.Encode(Packet(CGHeaders.Login3,new byte[48])));
            var challenge=Packet(GCHeaders.Phase,new byte[]{1}).Concat(peer.Begin()).ToArray();
            Feed(session,challenge,size);
            Assert.NotNull(response); Assert.False(session.Ready);
            var complete=peer.Accept(response!);
            var phase=Packet(GCHeaders.Phase,new byte[]{10});
            var body=Packet(GCHeaders.Ping,Array.Empty<byte>());
            // Last plaintext completion and first encrypted phase deliberately share reads.
            Feed(session,complete.Concat(peer.Encrypt(phase.Concat(body).ToArray())).ToArray(),size);
            Assert.True(session.Active); Assert.True(session.Ready); Assert.Equal(1,ready);
            Assert.Equal(phase,seen[0]); Assert.Equal(body,seen[1]);
            var login=CGLogin3Packet.Create("test","not-a-real-password");
            var plain=PacketFraming.SerializeStruct(CGHeaders.Login3,in login);
            var encrypted=session.Encode(plain);
            Assert.False(plain.SequenceEqual(encrypted));
            var pieces=Enumerable.Range(0,encrypted.Length).Select(i=>peer.Decrypt(new[]{encrypted[i]})[0]).ToArray();
            Assert.Equal(plain,pieces);
            // More than one cipher block; sender and receiver boundaries differ.
            var large=Packet(0x0666,Enumerable.Range(0,300).Select(i=>(byte)i).ToArray());
            Feed(session,peer.Encrypt(large),size); Assert.Equal(large,seen.Last());
        }
    }
    static void Feed(SecureSession session,byte[] data,int size) {
        for(int i=0;i<data.Length;i+=size) session.Feed(data.AsSpan(i,Math.Min(size,data.Length-i)));
    }
    [Fact] public void InvalidKeyOrToken_IsRejected_BeforeCredentialsCanBeSent() {
        using(var bad=new SecureSession()) {
            Assert.Throws<CryptographicException>(()=>bad.Feed(Packet(GCHeaders.KeyChallenge,new byte[68])));
            Assert.False(bad.Ready);
        }
        using var peer=new Peer(); using var session=new SecureSession(); byte[]? response=null;
        session.SendHandshake+=r=>response=r; session.Feed(peer.Begin());
        var token=peer.Accept(response!); token[20]^=1;
        Assert.Throws<CryptographicException>(()=>session.Feed(token)); Assert.False(session.Ready);
    }
    [Theory]
    [InlineData("ws://example.com:13080/auth",false)]
    [InlineData("ws://127.0.0.1:13080/auth",true)]
    [InlineData("wss://example.com:8443/auth",true)]
    public void RemoteWsRequiresTls(string endpoint,bool valid) {
        if(valid) WebSocketNetworkClient.ValidateEndpoint(new Uri(endpoint));
        else Assert.Throws<ArgumentException>(()=>WebSocketNetworkClient.ValidateEndpoint(new Uri(endpoint)));
    }
    [Fact] public async Task TcpTransport_CompletesProductionHandshake_BeforeSendingLogin() {
        using var listener=new TcpListener(IPAddress.Loopback,0); listener.Start();
        int port=((IPEndPoint)listener.LocalEndpoint).Port;
        var server=Task.Run(async()=> {
            using var socket=await listener.AcceptTcpClientAsync(); var stream=socket.GetStream(); using var peer=new Peer();
            var challenge=peer.Begin();
            foreach(byte b in challenge) await stream.WriteAsync(new[]{b});
            var response=new byte[68]; await stream.ReadExactlyAsync(response);
            Assert.Equal((byte)CGHeaders.KeyResponse,response[0]);
            var complete=peer.Accept(response);
            var encryptedPhase=peer.Encrypt(Packet(GCHeaders.Phase,new byte[]{10}));
            await stream.WriteAsync(complete.Concat(encryptedPhase).ToArray());
            var loginCiphertext=new byte[52]; await stream.ReadExactlyAsync(loginCiphertext);
            var login=peer.Decrypt(loginCiphertext);
            Assert.Equal(CGHeaders.Login3,System.Buffers.Binary.BinaryPrimitives.ReadUInt16LittleEndian(login));
            Assert.Equal("tester",System.Text.Encoding.UTF8.GetString(login,4,6));
        });
        using var client=new TcpNetworkClient(); var ready=new TaskCompletionSource<bool>(TaskCreationOptions.RunContinuationsAsynchronously);
        client.OnConnected+=()=>ready.TrySetResult(true);
        await client.ConnectAsync("127.0.0.1",port);
        await ready.Task.WaitAsync(TimeSpan.FromSeconds(5)); Assert.True(client.IsConnected);
        var request=CGLogin3Packet.Create("tester","test-only");
        client.SendRaw(PacketFraming.SerializeStruct(CGHeaders.Login3,in request));
        await server.WaitAsync(TimeSpan.FromSeconds(5));
    }
    [Fact] public async Task RealTcp_AuthWorldMovePickupRelog_Twice_UsesFreshEncryptedSessions() {
        using var authListener=new TcpListener(IPAddress.Loopback,0); authListener.Start();
        using var gameListener=new TcpListener(IPAddress.Loopback,0); gameListener.Start();
        async Task<byte[]> ReadEncrypted(System.IO.Stream stream,Peer peer,int count) {
            var data=new byte[count]; await stream.ReadExactlyAsync(data); return peer.Decrypt(data);
        }
        async Task Serve(TcpListener listener,byte phase,Func<System.IO.Stream,Peer,Task> body) {
            using var socket=await listener.AcceptTcpClientAsync(); var stream=socket.GetStream(); using var peer=new Peer();
            await stream.WriteAsync(peer.Begin()); var response=new byte[68]; await stream.ReadExactlyAsync(response);
            await stream.WriteAsync(peer.Accept(response).Concat(peer.Encrypt(Packet(GCHeaders.Phase,new[]{phase}))).ToArray());
            await body(stream,peer);
        }
        var authTask=Task.Run(async()=> {
            for(uint session=1; session<=2; ++session) {
                uint key=998877+session;
                await Serve(authListener,10,async(stream,peer)=> {
                    var login=await ReadEncrypted(stream,peer,52);
                    Assert.Equal(CGHeaders.Login3,System.Buffers.Binary.BinaryPrimitives.ReadUInt16LittleEndian(login));
                    var result=new byte[5]; System.Buffers.Binary.BinaryPrimitives.WriteUInt32LittleEndian(result,key); result[4]=1;
                    await stream.WriteAsync(peer.Encrypt(Packet(GCHeaders.AuthSuccess,result)));
                });
            }
        });
        var gameTask=Task.Run(async()=> {
            for(uint session=1; session<=2; ++session) {
                uint key=998877+session;
                await Serve(gameListener,2,async(stream,peer)=> {
                    var login=await ReadEncrypted(stream,peer,39);
                    Assert.Equal(CGHeaders.Login2,System.Buffers.Binary.BinaryPrimitives.ReadUInt16LittleEndian(login));
                    Assert.Equal(key,System.Buffers.Binary.BinaryPrimitives.ReadUInt32LittleEndian(login.AsSpan(35,4)));
                    // A real occupied slot is required; all-zero character lists cannot be selected.
                    await stream.WriteAsync(peer.Encrypt(Rokin2.Protocol.Tests.SessionPackets.CharacterList()));
                    var select=await ReadEncrypted(stream,peer,5);
                    Assert.Equal(CGHeaders.CharacterSelect,System.Buffers.Binary.BinaryPrimitives.ReadUInt16LittleEndian(select));
                    Assert.Equal(0,select[4]);
                    await stream.WriteAsync(peer.Encrypt(Packet(GCHeaders.Phase,new byte[]{4})
                        .Concat(Rokin2.Protocol.Tests.WorldPacketFixture.Read(0)).ToArray()));
                    var version=await ReadEncrypted(stream,peer,70);
                    Assert.Equal(CGHeaders.ClientVersion,System.Buffers.Binary.BinaryPrimitives.ReadUInt16LittleEndian(version));
                    Assert.Equal("20261016",System.Text.Encoding.ASCII.GetString(version,37,8));
                    var enter=await ReadEncrypted(stream,peer,4);
                    Assert.Equal(CGHeaders.EnterGame,System.Buffers.Binary.BinaryPrimitives.ReadUInt16LittleEndian(enter));
                    // Actual production C++ structs pass through the real cipher and TCP framing.
                    var world=new[]{1,4,7,8}.SelectMany(Rokin2.Protocol.Tests.WorldPacketFixture.Read)
                        .Concat(Packet(GCHeaders.Phase,new byte[]{5})).ToArray();
                    await stream.WriteAsync(peer.Encrypt(world));
                    var pickup=await ReadEncrypted(stream,peer,8);
                    Assert.Equal(CGHeaders.ItemPickup,System.Buffers.Binary.BinaryPrimitives.ReadUInt16LittleEndian(pickup));
                    Assert.Equal(30003u,System.Buffers.Binary.BinaryPrimitives.ReadUInt32LittleEndian(pickup.AsSpan(4)));
                    await stream.WriteAsync(peer.Encrypt(new[]{6,13,9}.SelectMany(Rokin2.Protocol.Tests.WorldPacketFixture.Read).ToArray()));
                    // Explicit relog must close this socket; do not rely on a timing sleep.
                    Assert.Equal(0,await stream.ReadAsync(new byte[1]));
                });
            }
        });
        using var engine=new Rokin2.Game.GameEngine(new TcpNetworkClient());
        engine.SetClientVersion("20261016");
        engine.SetGamePort(((IPEndPoint)gameListener.LocalEndpoint).Port);
        var entered=new TaskCompletionSource<bool>(TaskCreationOptions.RunContinuationsAsynchronously);
        var looted=new TaskCompletionSource<bool>(TaskCreationOptions.RunContinuationsAsynchronously);
        engine.OnStateChanged+=state=> {
            if(state==Rokin2.Game.GameState.Connected) engine.Login("tester","test-only");
            if(state==Rokin2.Game.GameState.CharacterSelect) engine.SelectCharacter(0);
            if(state==Rokin2.Game.GameState.InGame) entered.TrySetResult(true);
        };
        engine.GroundLoot.OnLootRemoved+=vid=>{if(vid==30003) looted.TrySetResult(true);};
        for(int session=0; session<2; ++session) {
            await engine.ConnectAsync("127.0.0.1",((IPEndPoint)authListener.LocalEndpoint).Port);
            await entered.Task.WaitAsync(TimeSpan.FromSeconds(5));
            Assert.Equal("Tester",engine.Entities.LocalPlayer!.Name);
            Assert.Equal(Rokin2.Protocol.CharacterType.Monster,engine.Entities.GetEntity(20002)!.Type);
            Assert.Equal(150800,engine.Entities.GetEntity(20002)!.X);
            Assert.Equal("Tester",engine.GroundLoot.GetItem(30003)!.OwnerName);
            Assert.True(engine.GroundLoot.TryPickup(30003));
            await looted.Task.WaitAsync(TimeSpan.FromSeconds(5));
            Assert.True(engine.Entities.GetEntity(20002)!.IsDead);
            Assert.Equal(60064u,engine.Inventory.GetItem(WindowType.Inventory,3)!.Vnum);
            engine.Relog(); Assert.Equal(Rokin2.Game.GameState.Disconnected,engine.State);
            Assert.Empty(engine.GroundLoot.Items); Assert.Empty(engine.Entities.AllEntities);
            entered=new TaskCompletionSource<bool>(TaskCreationOptions.RunContinuationsAsynchronously);
            looted=new TaskCompletionSource<bool>(TaskCreationOptions.RunContinuationsAsynchronously);
        }
        await Task.WhenAll(authTask,gameTask).WaitAsync(TimeSpan.FromSeconds(5));
    }
}
