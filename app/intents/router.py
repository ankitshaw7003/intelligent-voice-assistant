"""Route parsed intents to command handlers."""

from collections.abc import Callable
from dataclasses import dataclass

from app.intents.parser import IntentType, ParsedIntent


@dataclass(frozen=True)
class CommandResult:
    """Response returned by a command handler."""

    success: bool
    message: str
    should_exit: bool = False


CommandHandler = Callable[[ParsedIntent], CommandResult]


class IntentRouter:
    """Dispatch intents to registered command handlers."""

    def __init__(self) -> None:
        self._handlers: dict[IntentType, CommandHandler] = {}

    def register(
        self,
        intent: IntentType,
        handler: CommandHandler,
    ) -> None:
        """Register or replace a handler for an intent."""
        if not callable(handler):
            raise TypeError("handler must be callable")

        if intent == IntentType.UNKNOWN:
            raise ValueError("UNKNOWN intent cannot have a handler")

        self._handlers[intent] = handler

    def route(self, parsed_intent: ParsedIntent) -> CommandResult:
        """Dispatch an intent and safely handle missing routes."""
        if parsed_intent.intent == IntentType.UNKNOWN:
            return CommandResult(
                success=False,
                message="Sorry, I didn't understand that command.",
            )

        if parsed_intent.intent == IntentType.EXIT:
            return CommandResult(
                success=True,
                message="Goodbye!",
                should_exit=True,
            )

        handler = self._handlers.get(parsed_intent.intent)

        if handler is None:
            return CommandResult(
                success=False,
                message=f"The {parsed_intent.intent.value} command is not available yet.",
            )

        try:
            return handler(parsed_intent)
        except Exception:  # noqa: BLE001 - isolate handler failures at the routing boundary
            return CommandResult(
                success=False,
                message="An error occurred while processing your command.",
            )
