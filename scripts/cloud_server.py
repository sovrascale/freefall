"""Cloud Run / Kubernetes entrypoint for Freefall brain (HTTP health + WebSocket)."""

from __future__ import annotations

import asyncio
import json
import os
from http import HTTPStatus

from websockets.asyncio.server import Response, serve as ws_listen
from websockets.datastructures import Headers

from freefall.config import Config
from freefall.server import Hub, ws_logger


def _health_handler(connection, request):
    if request.path in ("/", "/health", "/healthz"):
        body = json.dumps(
            {
                "status": "ok",
                "service": "freefall",
                "version": "0.3.0",
                "provider": os.environ.get("FREEFALL_PROVIDER", "openai-compatible:claude-all"),
            }
        ).encode("utf-8")
        return Response(
            HTTPStatus.OK,
            "OK",
            Headers({"Content-Type": "application/json", "Content-Length": str(len(body))}),
            body,
        )
    return None


async def main() -> None:
    port = int(os.environ.get("PORT", "8080"))
    cfg = Config(
        provider=os.environ.get("FREEFALL_PROVIDER", "openai-compatible:claude-all"),
        decider=os.environ.get("FREEFALL_DECIDER", "local"),
        base_urls={
            "openai-compatible": os.environ.get(
                "FREEFALL_OPENAI_COMPATIBLE_BASE_URL", "https://router.sovrascale.com/v1"
            ),
            "anthropic": os.environ.get("FREEFALL_ANTHROPIC_BASE_URL", "https://router.sovrascale.com/v1"),
        },
    )
    hub = Hub(cfg)
    async with ws_listen(
        hub.websocket,
        "0.0.0.0",
        port,
        max_size=8 << 20,
        process_request=_health_handler,
        logger=ws_logger(),
    ):
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
