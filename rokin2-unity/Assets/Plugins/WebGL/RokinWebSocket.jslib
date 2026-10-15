mergeInto(LibraryManager.library, {
  $RokinSockets: {next: 1, entries: {}},
  RokinWSOpen__deps: ['$RokinSockets'],
  RokinWSOpen: function(uri) {
    var id = RokinSockets.next++, ws = new WebSocket(UTF8ToString(uri));
    var e = {ws: ws, chunks: [], bytes: 0}; RokinSockets.entries[id] = e;
    ws.binaryType = 'arraybuffer';
    ws.onmessage = function(event) {
      if (!(event.data instanceof ArrayBuffer) || e.bytes + event.data.byteLength > 524288) { ws.close(); return; }
      e.chunks.push(new Uint8Array(event.data)); e.bytes += event.data.byteLength;
    };
    return id;
  },
  RokinWSState__deps: ['$RokinSockets'],
  RokinWSState: function(id) {var e=RokinSockets.entries[id]; return e ? e.ws.readyState : 3;},
  RokinWSRead__deps: ['$RokinSockets'],
  RokinWSRead: function(id,ptr,capacity) {
    var e=RokinSockets.entries[id]; if (!e) return 0;
    var copied=0;
    while (e.chunks.length && copied<capacity) {
      var chunk=e.chunks[0], n=Math.min(chunk.length,capacity-copied);
      HEAPU8.set(chunk.subarray(0,n),ptr+copied); copied+=n; e.bytes-=n;
      if(n===chunk.length) e.chunks.shift(); else e.chunks[0]=chunk.subarray(n);
    }
    return copied;
  },
  RokinWSSend__deps: ['$RokinSockets'],
  RokinWSSend: function(id,ptr,count) {
    var e=RokinSockets.entries[id];
    if(!e || e.ws.readyState!==1 || e.ws.bufferedAmount+count>262144) return 0;
    e.ws.send(HEAPU8.slice(ptr,ptr+count)); return 1;
  },
  RokinWSClose__deps: ['$RokinSockets'],
  RokinWSClose: function(id) {var e=RokinSockets.entries[id]; if(e) {e.ws.close(); delete RokinSockets.entries[id];}}
});
