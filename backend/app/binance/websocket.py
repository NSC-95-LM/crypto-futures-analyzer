import asyncio
import json
import logging
from typing import Dict, Set, Callable, Any, Optional
import websockets
from websockets.protocol import State

logger = logging.getLogger("binance_ws")

BINANCE_FUTURES_WS_URL = "wss://fstream.binance.com"

class BinanceWebSocketManager:
    """
    Manages live WebSocket stream connections to Binance USD(S)-M Futures.
    Supports dynamic stream subscriptions, automatic reconnection, and websockets 17.x lifecycle.
    """
    def __init__(self, base_url: str = BINANCE_FUTURES_WS_URL):
        self.base_url = base_url
        self.active_streams: Set[str] = set()
        self.listeners: Set[Callable[[Dict[str, Any]], Any]] = set()
        self._running = False
        self._task: Optional[asyncio.Task] = None
        self._ws = None

    def is_ws_open(self) -> bool:
        if not self._ws:
            return False
        # Compatible with both websockets <= 13 and >= 14/15/16/17
        state = getattr(self._ws, "state", None)
        if state is not None:
            return state == State.OPEN
        return not getattr(self._ws, "closed", True)

    def add_listener(self, callback: Callable[[Dict[str, Any]], Any]):
        self.listeners.add(callback)

    def remove_listener(self, callback: Callable[[Dict[str, Any]], Any]):
        self.listeners.discard(callback)

    def subscribe(self, stream: str):
        """Add a stream name, e.g. btcusdt@kline_1m or btcusdt@depth"""
        stream_lower = stream.lower()
        self.active_streams.add(stream_lower)
        if self.is_ws_open():
            asyncio.create_task(self._send_subscription([stream_lower], "SUBSCRIBE"))

    def unsubscribe(self, stream: str):
        stream_lower = stream.lower()
        self.active_streams.discard(stream_lower)
        if self.is_ws_open():
            asyncio.create_task(self._send_subscription([stream_lower], "UNSUBSCRIBE"))

    async def _send_subscription(self, streams: list[str], method: str):
        try:
            if not self.is_ws_open():
                return
            payload = {
                "method": method,
                "params": streams,
                "id": int(asyncio.get_event_loop().time() * 1000)
            }
            await self._ws.send(json.dumps(payload))
        except Exception as e:
            logger.error(f"Failed to send WS subscription {method}: {e}")

    async def start(self):
        if self._running:
            return
        self._running = True
        self._task = asyncio.create_task(self._run_loop())

    async def stop(self):
        self._running = False
        if self.is_ws_open():
            try:
                await self._ws.close()
            except Exception:
                pass
        if self._task:
            self._task.cancel()

    async def _run_loop(self):
        retry_delay = 2
        while self._running:
            try:
                url = f"{self.base_url}/ws"
                async with websockets.connect(url, ping_interval=20, ping_timeout=20, max_size=10_000_000) as ws:
                    self._ws = ws
                    logger.info("Connected to Binance Futures WebSocket")
                    retry_delay = 2

                    streams = list(self.active_streams)
                    if "!ticker@arr" not in streams:
                        streams.append("!ticker@arr")

                    await self._send_subscription(streams, "SUBSCRIBE")

                    async for msg in ws:
                        if not self._running:
                            break
                        try:
                            data = json.loads(msg)
                            for callback in list(self.listeners):
                                try:
                                    if asyncio.iscoroutinefunction(callback):
                                        asyncio.create_task(callback(data))
                                    else:
                                        callback(data)
                                except Exception:
                                    pass
                        except json.JSONDecodeError:
                            continue
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.warning(f"Binance WS disconnected: {e}. Reconnecting in {retry_delay}s...")
                await asyncio.sleep(retry_delay)
                retry_delay = min(retry_delay * 2, 30)

# Singleton instance
ws_manager = BinanceWebSocketManager()
