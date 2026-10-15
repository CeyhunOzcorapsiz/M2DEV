using System;
using System.Net.Sockets;
using System.Threading;
using System.Threading.Tasks;
namespace Rokin2.Network {
    public sealed class TcpNetworkClient : SecureNetworkClient {
        protected override async Task<IByteTransport> OpenAsync(string host,int port,CancellationToken token) {
            var client=new TcpClient {NoDelay=true};
            try {
                using(token.Register(client.Dispose)) await client.ConnectAsync(host,port);
                token.ThrowIfCancellationRequested(); return new TcpTransport(client);
            } catch {client.Dispose(); throw;}
        }
        private sealed class TcpTransport : IByteTransport {
            private readonly TcpClient _client;
            private readonly NetworkStream _stream;
            public TcpTransport(TcpClient client) {_client=client; _stream=client.GetStream();}
            public Task<int> ReadAsync(byte[] data,CancellationToken token)=>_stream.ReadAsync(data,0,data.Length,token);
            public Task WriteAsync(byte[] data,CancellationToken token)=>_stream.WriteAsync(data,0,data.Length,token);
            public void Dispose()=>_client.Dispose();
        }
    }
}
