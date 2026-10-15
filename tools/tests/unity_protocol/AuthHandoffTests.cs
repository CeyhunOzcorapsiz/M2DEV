using System;
using System.Buffers.Binary;
using System.Threading.Tasks;
using Rokin2.Game;
using Rokin2.Protocol;
using Xunit;
namespace Rokin2.Protocol.Tests {
    public class AuthHandoffTests {
        [Fact] public async Task AuthKeyMovesToFreshGameConnection_WithLogin2AndNoPassword() {
            var auth=new MockNetworkClient(); var game=new MockNetworkClient();
            var engine=new GameEngine(auth,()=>game);
            var combat=engine.Combat; var inventory=engine.Inventory;
            await engine.ConnectAsync("127.0.0.1"); engine.Login("tester","password-for-auth-only");
            var result=new byte[9]; PacketFraming.WriteHeader(result,GCHeaders.AuthSuccess,9);
            BinaryPrimitives.WriteUInt32LittleEndian(result.AsSpan(4),123456); result[8]=1;
            auth.SimulateReceiveRaw(GCHeaders.AuthSuccess,result);
            Assert.Equal(GameState.LoggingIn,engine.State);
            Assert.Same(combat,engine.Combat); Assert.Same(inventory,engine.Inventory);
            Assert.Single(game.SentPackets); Assert.Equal(CGHeaders.Login2,game.SentPackets[0].Header);
            var decoded=PacketFraming.DeserializeStruct<CGLogin2Packet>(game.SentPackets[0].Packet);
            Assert.Equal((uint)123456,decoded.LoginKey);
            Assert.DoesNotContain("password",System.Text.Encoding.UTF8.GetString(game.SentPackets[0].Packet));
            // Late messages from the auth socket must not alter the new session.
            auth.SimulateReceiveRaw(GCHeaders.Phase,new byte[]{8,0,5,0,5});
            Assert.Equal(GameState.LoggingIn,engine.State);
        }
    }
}
