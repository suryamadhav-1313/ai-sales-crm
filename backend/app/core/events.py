from collections.abc import Callable
from typing import Any


class EventBus:
    def __init__(self):
        self._handlers: dict[str, list[Callable]] = {}

    def on(self, event_name: str, handler: Callable):
        self._handlers.setdefault(event_name, []).append(handler)

    async def emit(self, event_name: str, data: Any = None):
        handlers = self._handlers.get(event_name, [])
        for handler in handlers:
            await handler(data)


event_bus = EventBus()
