using System;
using System.IO;
using System.Net.WebSockets;
using System.Threading;
using System.Threading.Tasks;
namespace Rokin2.Network {
    public sealed class WebSocketNetworkClient : SecureNetworkClient {
        public Task ConnectToUriAsync(Uri uri,CancellationToken token=default) {
            ValidateEndpoint(uri); return ConnectEndpointAsync(uri.ToString(),0,token);
        }
        public static void ValidateEndpoint(Uri uri) {
            if(!uri.IsAbsoluteUri || (uri.Scheme!="wss" && uri.Scheme!="ws") || !string.IsNullOrEmpty(uri.UserInfo))
                throw new ArgumentException("Expected a WS/WSS endpoint");
            if(uri.Scheme=="ws" && !uri.IsLoopback) throw new ArgumentException("Remote endpoints require WSS");
        }
        protected override async Task<IByteTransport> OpenAsync(string host,int port,CancellationToken token) {
            var uri=port==0 ? new Uri(host) : new UriBuilder(port==443 ? "wss":"ws",host,port,"game").Uri;
            ValidateEndpoint(uri);
#if UNITY_WEBGL && !UNITY_EDITOR
            return await BrowserSocket.OpenAsync(uri,token);
#else
            var socket=new ClientWebSocket();
            try {await socket.ConnectAsync(uri,token); return new WsTransport(socket);}
            catch {socket.Dispose(); throw;}
#endif
        }
#if !UNITY_WEBGL || UNITY_EDITOR
        private sealed class WsTransport : IByteTransport {
            private readonly ClientWebSocket _socket;
            public WsTransport(ClientWebSocket socket)=>_socket=socket;
            public async Task<int> ReadAsync(byte[] data,CancellationToken token) {
                var result=await _socket.ReceiveAsync(new ArraySegment<byte>(data),token);
                if(result.MessageType==WebSocketMessageType.Close) return 0;
                if(result.MessageType!=WebSocketMessageType.Binary) throw new InvalidDataException("Expected binary bytes");
                return result.Count;
            }
            public Task WriteAsync(byte[] data,CancellationToken token)=>_socket.SendAsync(new ArraySegment<byte>(data),WebSocketMessageType.Binary,true,token);
            public void Dispose() {_socket.Abort(); _socket.Dispose();}
        }
#endif
    }
}
