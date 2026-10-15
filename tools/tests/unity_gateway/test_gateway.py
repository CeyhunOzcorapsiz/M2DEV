"""Real loopback sockets: ciphertext must survive arbitrary WS/TCP chunking."""
import argparse
import asyncio
import contextlib
import importlib.util
import io
from pathlib import Path
import unittest
from websockets.asyncio.client import connect
from websockets.asyncio.server import serve
from websockets.exceptions import ConnectionClosed

ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("gateway", ROOT / "tools/gateway/rokin2_wss_gateway.py")
gateway = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gateway)


class GatewayTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        async def echo(reader, writer):
            try:
                while chunk := await reader.read(17):
                    writer.write(chunk)
                    await writer.drain()
            finally:
                writer.close()
                await writer.wait_closed()
        self.backend = await asyncio.start_server(echo, "127.0.0.1", 0)
        port = self.backend.sockets[0].getsockname()[1]
        args = argparse.Namespace(tcp_host="127.0.0.1", tcp_port=port, auth_port=port,
                                  connections_per_ip=1, max_connections=2, bytes_per_second=262144)
        self.gateway = gateway.Gateway(args)
        self.server = await serve(self.gateway.handle, "127.0.0.1", 0, max_size=gateway.MAX_MESSAGE, compression=None)
        self.url = f"ws://127.0.0.1:{self.server.sockets[0].getsockname()[1]}"

    async def asyncTearDown(self):
        self.server.close()
        await self.server.wait_closed()
        self.backend.close()
        await self.backend.wait_closed()

    async def test_opaque_ciphertext_and_subheader_chunks_roundtrip(self):
        data = bytes(range(256)) * 3
        for endpoint in ("/auth", "/game"):
            async with connect(self.url + endpoint) as ws:
                for i in range(0, len(data), 3):
                    await ws.send(data[i:i+3])
                received = b""
                while len(received) < len(data):
                    received += await asyncio.wait_for(ws.recv(), 3)
                self.assertEqual(received, data)
            # Wait for handler's finally to release the IP slot.
            for _ in range(100):
                if not self.gateway.connections:
                    break
                await asyncio.sleep(.01)

    async def test_per_ip_connection_limit(self):
        async with connect(self.url + "/auth") as first:
            await first.send(b"x")
            self.assertEqual(await first.recv(), b"x")
            async with connect(self.url + "/game") as second:
                with self.assertRaises(ConnectionClosed) as error:
                    await second.recv()
                self.assertEqual(error.exception.rcvd.code, 1008)

    async def test_text_rejected(self):
        async with connect(self.url + "/game") as ws:
            await ws.send("not binary")
            with self.assertRaises(ConnectionClosed) as error:
                await ws.recv()
            self.assertEqual(error.exception.rcvd.code, 1003)

    def test_tls_defaults_and_external_listener_rejected(self):
        args = gateway.arguments([])
        self.assertEqual((args.ws_host, args.auth_port, args.tcp_port), ("127.0.0.1", 11000, 11011))
        for argv in (["--ws-host", "0.0.0.0"], ["--cert", "only-cert"], ["--bytes-per-second", "0"]):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                gateway.arguments(argv)

    def test_byte_budget_counts_bytes_not_frames(self):
        budget = gateway.ByteBudget(10)
        self.assertTrue(budget.allow(8))
        self.assertFalse(budget.allow(3))


if __name__ == "__main__":
    unittest.main()
