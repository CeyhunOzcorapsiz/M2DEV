#if UNITY_WEBGL && !UNITY_EDITOR
using System;
using System.IO;
using System.Runtime.InteropServices;
using System.Threading;
using System.Threading.Tasks;
namespace Rokin2.Network {
    // Browser transport only; encrypted bytes still pass through SecureSession.
    internal sealed class BrowserSocket : SecureNetworkClient.IByteTransport {
        [DllImport("__Internal")] static extern int RokinWSOpen(string uri);
        [DllImport("__Internal")] static extern int RokinWSState(int id);
        [DllImport("__Internal")] static extern int RokinWSRead(int id,byte[] data,int count);
        [DllImport("__Internal")] static extern int RokinWSSend(int id,byte[] data,int count);
        [DllImport("__Internal")] static extern void RokinWSClose(int id);
        private readonly int _id;
        private BrowserSocket(int id)=>_id=id;
        public static async Task<BrowserSocket> OpenAsync(Uri uri,CancellationToken token) {
            var socket=new BrowserSocket(RokinWSOpen(uri.ToString()));
            try {
                while(RokinWSState(socket._id)==0) {token.ThrowIfCancellationRequested(); await Task.Delay(10,token);}
                if(RokinWSState(socket._id)!=1) throw new IOException("Browser WebSocket failed");
                return socket;
            } catch {socket.Dispose(); throw;}
        }
        public async Task<int> ReadAsync(byte[] data,CancellationToken token) {
            while(true) {
                token.ThrowIfCancellationRequested();
                int count=RokinWSRead(_id,data,data.Length);
                if(count>0) return count;
                if(RokinWSState(_id)!=1) return 0;
                await Task.Delay(10,token);
            }
        }
        public Task WriteAsync(byte[] data,CancellationToken token) {
            token.ThrowIfCancellationRequested();
            if(RokinWSSend(_id,data,data.Length)!=1) throw new IOException("Browser send failed");
            return Task.CompletedTask;
        }
        public void Dispose()=>RokinWSClose(_id);
    }
}
#endif
