"""Tests for intent dispatch and handler error handling."""

from app.intents.parser import IntentType, ParsedIntent
from app.intents.router import CommandResult, IntentRouter


def test_router_dispatches_registered_handler() -> None:
    router = IntentRouter()

    router.register(
        IntentType.GREETING,
        lambda _: CommandResult(True, "Hello there!"),
    )

    result = router.route(ParsedIntent(IntentType.GREETING))

    assert result.success is True
    assert result.message == "Hello there!"
    assert result.should_exit is False


def test_router_handles_unknown_intent() -> None:
    result = IntentRouter().route(
        ParsedIntent(IntentType.UNKNOWN)
    )

    assert result.success is False
    assert "didn't understand" in result.message


def test_router_handles_unregistered_intent() -> None:
    result = IntentRouter().route(
        ParsedIntent(IntentType.TIME)
    )

    assert result.success is False
    assert "not available yet" in result.message


def test_router_exit_intent() -> None:
    result = IntentRouter().route(
        ParsedIntent(IntentType.EXIT)
    )

    assert result.success is True
    assert result.should_exit is True


def test_router_catches_handler_error() -> None:
    def broken_handler(_: ParsedIntent) -> CommandResult:
        raise RuntimeError("internal failure")

    router = IntentRouter()
    router.register(IntentType.JOKE, broken_handler)

    result = router.route(ParsedIntent(IntentType.JOKE))

    assert result.success is False
    assert "error occurred" in result.message


def test_router_rejects_unknown_handler_registration() -> None:
    router = IntentRouter()

    try:
        router.register(
            IntentType.UNKNOWN,
            lambda _: CommandResult(True, "Unexpected"),
        )
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError")


def test_router_rejects_non_callable_handler() -> None:
    router = IntentRouter()

    try:
        router.register(IntentType.GREETING, None)
    except TypeError:
        pass
    else:
        raise AssertionError("Expected TypeError")
