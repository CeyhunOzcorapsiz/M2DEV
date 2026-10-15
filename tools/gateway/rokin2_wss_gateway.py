#!/usr/bin/env python3
"""
Rokin2 WebSocket-to-TCP Gateway.

Bridges modern Web/Browser clients (e.g., Unity WebGL, HTML5 frontend)
communicating over WebSocket/WSS to the native C++ game/auth TCP server.

Features:
- Binary frame framing verification [header:2 uint16 LE] [length:2 uint16 LE]
- Enforces MAX_PACKET_SIZE (65535 bytes) to prevent buffer overflows
- Per-connection rate limiting (DoS mitigation)
- Bi-directional asynchronous stream piping with clean connection lifecycle
- Optional TLS/WSS termination via --cert and --key flags
"""

import argparse
import asyncio
import logging
import ssl
import struct
import sys
import time

try:
    import websockets
    try:
        from websockets.asyncio.server import serve
    except ImportError:
        from websockets.server import serve
except ImportError:
    print("ERROR: 'websockets' library is required. Install with: pip install websockets", file=sys.stderr)
    sys.exit(1)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [%(name)s] %(message)s"
)
logger = logging.getLogger("Rokin2Gateway")

HEADER_SIZE = 4
MAX_PACKET_SIZE = 65535
DEFAULT_RATE_LIMIT = 120  # Max packets per second per connection


class GatewaySession:
    def __init__(self, ws, tcp_host: str, tcp_port: int, rate_limit: int):
        self.ws = ws
        self.tcp_host = tcp_host
        self.tcp_port = tcp_port
        self.rate_limit = rate_limit
        self.tcp_reader = None
        self.tcp_writer = None
        self.is_running = True

        # Rate limiting state
        self._packet_count = 0
        self._window_start = time.monotonic()

    def _check_rate_limit(self) -> bool:
        now = time.monotonic()
        if now - self._window_start >= 1.0:
            self._window_start = now
            self._packet_count = 0

        self._packet_count += 1
        return self._packet_count <= self.rate_limit

    async def run(self):
        remote_ip = getattr(self.ws, "remote_address", ("unknown", 0))[0]
        logger.info(f"New client connected from {remote_ip}. Connecting to backend {self.tcp_host}:{self.tcp_port}...")

        try:
            self.tcp_reader, self.tcp_writer = await asyncio.open_connection(self.tcp_host, self.tcp_port)
        except Exception as e:
            logger.error(f"Failed to connect to backend {self.tcp_host}:{self.tcp_port}: {e}")
            await self.ws.close(1011, f"Backend unavailable: {e}")
            return

        logger.info(f"Connected to backend {self.tcp_host}:{self.tcp_port} for client {remote_ip}")

        ws_to_tcp = asyncio.create_task(self._relay_ws_to_tcp(remote_ip))
        tcp_to_ws = asyncio.create_task(self._relay_tcp_to_ws(remote_ip))

        done, pending = await asyncio.wait(
            [ws_to_tcp, tcp_to_ws],
            return_when=asyncio.FIRST_COMPLETED
        )

        for task in pending:
            task.cancel()

        await self._cleanup()
        logger.info(f"Session closed for {remote_ip}")

    async def _relay_ws_to_tcp(self, remote_ip: str):
        try:
            async for message in self.ws:
                if not isinstance(message, bytes):
                    logger.warning(f"Rejected non-binary message from {remote_ip}")
                    continue

                if not self._check_rate_limit():
                    logger.warning(f"Rate limit exceeded for {remote_ip} ({self._packet_count} pps), disconnecting")
                    await self.ws.close(1008, "Rate limit exceeded")
                    break

                if len(message) < HEADER_SIZE:
                    logger.warning(f"Received malformed packet from {remote_ip} (len={len(message)})")
                    continue

                header, length = struct.unpack_from("<HH", message, 0)
                if length > MAX_PACKET_SIZE or length < HEADER_SIZE:
                    logger.warning(f"Invalid packet length 0x{header:04X} len={length} from {remote_ip}")
                    continue

                self.tcp_writer.write(message)
                await self.tcp_writer.drain()
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Error in ws_to_tcp ({remote_ip}): {e}")

    async def _relay_tcp_to_ws(self, remote_ip: str):
        buf = bytearray()
        try:
            while self.is_running:
                chunk = await self.tcp_reader.read(4096)
                if not chunk:
                    logger.info(f"Backend closed connection for {remote_ip}")
                    break

                buf.extend(chunk)

                # Process all complete framed packets
                while len(buf) >= HEADER_SIZE:
                    header, length = struct.unpack_from("<HH", buf, 0)
                    if length < HEADER_SIZE or length > MAX_PACKET_SIZE:
                        logger.error(f"Backend sent invalid packet framing 0x{header:04X} len={length}")
                        return

                    if len(buf) < length:
                        # Need more data
                        break

                    packet = bytes(buf[:length])
                    del buf[:length]

                    await self.ws.send(packet)
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Error in tcp_to_ws ({remote_ip}): {e}")

    async def _cleanup(self):
        self.is_running = False
        if self.tcp_writer:
            try:
                self.tcp_writer.close()
                await self.tcp_writer.wait_closed()
            except Exception:
                pass


async def main():
    parser = argparse.ArgumentParser(description="Rokin2 WebSocket-to-TCP Gateway")
    parser.add_argument("--ws-host", default="0.0.0.0", help="WebSocket bind host (default: 0.0.0.0)")
    parser.add_argument("--ws-port", type=int, default=13080, help="WebSocket bind port (default: 13080)")
    parser.add_argument("--tcp-host", default="127.0.0.1", help="Game server TCP host (default: 127.0.0.1)")
    parser.add_argument("--tcp-port", type=int, default=13000, help="Game server TCP port (default: 13000)")
    parser.add_argument("--rate-limit", type=int, default=DEFAULT_RATE_LIMIT, help="Max packets/sec per connection")
    parser.add_argument("--cert", default=None, help="SSL certificate for WSS")
    parser.add_argument("--key", default=None, help="SSL private key for WSS")
    args = parser.parse_args()

    ssl_context = None
    if args.cert and args.key:
        ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ssl_context.load_cert_chain(args.cert, args.key)
        proto = "wss"
    else:
        proto = "ws"

    async def handler(websocket):
        session = GatewaySession(websocket, args.tcp_host, args.tcp_port, args.rate_limit)
        await session.run()

    logger.info(f"Starting Rokin2 Gateway on {proto}://{args.ws_host}:{args.ws_port} -> {args.tcp_host}:{args.tcp_port}")
    async with serve(handler, args.ws_host, args.ws_port, ssl=ssl_context):
        await asyncio.Future()  # run forever


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Gateway stopped by user.")
