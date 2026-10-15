#!/usr/bin/env python3
"""Opaque WS/WSS ↔ TCP byte bridge. Crypto terminates only at client and game.

/auth → 11000; /game → 11011. TLS-free listeners bind ONLY to 127.0.0.1.
No packet headers, ciphertext lengths or credentials are inspected or logged.
"""
import argparse
import asyncio
from collections import Counter
import logging
import ssl
import time

MAX_MESSAGE = 65536
DEFAULT_BYTES_PER_SECOND = 262144


class ByteBudget:
    def __init__(self, limit):
        self.limit, self.used, self.start = limit, 0, time.monotonic()

    def allow(self, size):
        now = time.monotonic()
        if now - self.start >= 1:
            self.used, self.start = 0, now
        self.used += size
        return self.used <= self.limit


class GatewaySession:
    def __init__(self, ws, host, port, byte_limit=DEFAULT_BYTES_PER_SECOND):
        self.ws, self.host, self.port = ws, host, port
        self.up, self.down = ByteBudget(byte_limit), ByteBudget(byte_limit)

    async def relay_ws(self, writer):
        async for message in self.ws:
            if not isinstance(message, bytes):
                await self.ws.close(1003, "Binary transport required")
                return
            if len(message) > MAX_MESSAGE or not self.up.allow(len(message)):
                await self.ws.close(1008, "Byte limit exceeded")
                return
            writer.write(message)  # Any chunk size, including 1–3 bytes, is valid.
            await writer.drain()

    async def relay_tcp(self, reader):
        while True:
            chunk = await reader.read(8192)
            if not chunk:
                return
            if not self.down.allow(len(chunk)):
                await self.ws.close(1008, "Byte limit exceeded")
                return
            await self.ws.send(chunk)

    async def run(self):
        writer, tasks = None, []
        try:
            reader, writer = await asyncio.wait_for(asyncio.open_connection(self.host, self.port), 5)
            tasks = [asyncio.create_task(self.relay_ws(writer)), asyncio.create_task(self.relay_tcp(reader))]
            await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        except (OSError, asyncio.TimeoutError):
            await self.ws.close(1011, "Backend unavailable")
        finally:
            for task in tasks:
                task.cancel()
            if tasks:
                await asyncio.gather(*tasks, return_exceptions=True)
            if writer:
                writer.close()
                try:
                    await writer.wait_closed()
                except OSError:
                    pass
            await self.ws.close()


def arguments(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ws-host", default="127.0.0.1")
    parser.add_argument("--ws-port", type=int, default=13080)
    parser.add_argument("--tcp-host", default="127.0.0.1")
    parser.add_argument("--tcp-port", type=int, default=11011, help="/game TCP port")
    parser.add_argument("--auth-port", type=int, default=11000)
    parser.add_argument("--bytes-per-second", type=int, default=DEFAULT_BYTES_PER_SECOND)
    parser.add_argument("--connections-per-ip", type=int, default=4)
    parser.add_argument("--max-connections", type=int, default=128)
    parser.add_argument("--cert")
    parser.add_argument("--key")
    args = parser.parse_args(argv)
    if bool(args.cert) != bool(args.key):
        parser.error("--cert and --key must be supplied together")
    if not args.cert and args.ws_host != "127.0.0.1":
        parser.error("TLS is required unless --ws-host is exactly 127.0.0.1")
    if any(not 1 <= p <= 65535 for p in (args.ws_port, args.tcp_port, args.auth_port)):
        parser.error("Ports must be in 1..65535")
    if min(args.bytes_per_second, args.connections_per_ip, args.max_connections) <= 0:
        parser.error("Limits must be positive")
    return args


class Gateway:
    def __init__(self, args):
        self.args, self.connections = args, Counter()

    async def handle(self, ws):
        peer = ws.remote_address[0]
        request = getattr(ws, "request", None)
        path = request.path if request else getattr(ws, "path", "")
        ports = {"/auth": self.args.auth_port, "/game": self.args.tcp_port}
        if path not in ports:
            await ws.close(1008, "Unknown endpoint")
            return
        if self.connections[peer] >= self.args.connections_per_ip or sum(self.connections.values()) >= self.args.max_connections:
            await ws.close(1008, "Connection limit exceeded")
            return
        self.connections[peer] += 1
        try:
            await GatewaySession(ws, self.args.tcp_host, ports[path], self.args.bytes_per_second).run()
        finally:
            self.connections[peer] -= 1
            if not self.connections[peer]:
                del self.connections[peer]


async def main():
    from websockets.asyncio.server import serve
    args = arguments()
    tls = None
    if args.cert:
        tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls.minimum_version = ssl.TLSVersion.TLSv1_2
        tls.load_cert_chain(args.cert, args.key)
    async with serve(Gateway(args).handle, args.ws_host, args.ws_port, ssl=tls,
                     max_size=MAX_MESSAGE, max_queue=8, compression=None,
                     open_timeout=5, close_timeout=3):
        await asyncio.Future()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
