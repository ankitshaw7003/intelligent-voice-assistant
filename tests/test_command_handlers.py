"""Tests for voice assistant command handlers."""

from datetime import datetime
from unittest.mock import patch
from urllib.parse import quote_plus

from wikipedia.exceptions import DisambiguationError, PageError

from app.handlers.command_handlers import CommandHandlers, build_router
from app.intents.parser import IntentParser, IntentType, ParsedIntent


def test_greeting_handler_returns_success() -> None:
    result = CommandHandlers().greeting(ParsedIntent(IntentType.GREETING))

    assert result.success is True
    assert "Hello" in result.message


def test_time_handler_returns_current_time() -> None:
    before = datetime.now().strftime("%I:%M %p")

    result = CommandHandlers().get_time(ParsedIntent(IntentType.TIME))

    after = datetime.now().strftime("%I:%M %p")

    assert result.success is True
    assert before in result.message or after in result.message


def test_date_handler_returns_current_date() -> None:
    expected_date = datetime.now().strftime("%A, %d %B %Y")

    result = CommandHandlers().get_date(ParsedIntent(IntentType.DATE))

    assert result.success is True
    assert expected_date in result.message


def test_wikipedia_returns_summary() -> None:
    intent = ParsedIntent(IntentType.WIKIPEDIA, "Python")
    expected_summary = "Python is a programming language."

    with patch(
        "app.handlers.command_handlers.wikipedia.summary",
        return_value=expected_summary,
    ) as mock_summary:
        result = CommandHandlers().wikipedia_search(intent)

    assert result.success is True
    assert result.message == expected_summary
    mock_summary.assert_called_once_with(
        "Python",
        sentences=2,
        auto_suggest=False,
    )


def test_wikipedia_handles_disambiguation() -> None:
    intent = ParsedIntent(IntentType.WIKIPEDIA, "Mercury")

    with patch(
        "app.handlers.command_handlers.wikipedia.summary",
        side_effect=DisambiguationError("Mercury", ["Planet", "Element"]),
    ):
        result = CommandHandlers().wikipedia_search(intent)

    assert result.success is False
    assert "ambiguous" in result.message
    assert "Planet" in result.message


def test_wikipedia_handles_missing_page() -> None:
    intent = ParsedIntent(IntentType.WIKIPEDIA, "Unknown topic")

    with patch(
        "app.handlers.command_handlers.wikipedia.summary",
        side_effect=PageError("Unknown topic"),
    ):
        result = CommandHandlers().wikipedia_search(intent)

    assert result.success is False
    assert "couldn't find" in result.message


def test_wikipedia_rejects_empty_query() -> None:
    intent = ParsedIntent(IntentType.WIKIPEDIA, " ")

    result = CommandHandlers().wikipedia_search(intent)

    assert result.success is False
    assert "Please tell me" in result.message


def test_youtube_handler_generates_search_url() -> None:
    query = "Python machine learning"
    intent = ParsedIntent(IntentType.YOUTUBE, query)

    result = CommandHandlers().youtube_search(intent)

    assert result.success is True
    assert quote_plus(query) in result.message
    assert "youtube.com/results" in result.message


def test_joke_handler_returns_joke() -> None:
    result = CommandHandlers().tell_joke(ParsedIntent(IntentType.JOKE))

    assert result.success is True
    assert "programmers" in result.message


def test_build_router_registers_handlers() -> None:
    parser = IntentParser()
    router = build_router()

    with patch(
        "app.handlers.command_handlers.wikipedia.summary",
        return_value="Python is a programming language.",
    ):
        for command in (
            "hello",
            "what time is it",
            "what is today's date",
            "tell me about Python",
            "search youtube for Python",
            "tell me a joke",
        ):
            result = router.route(parser.parse(command))
            assert result.success is True, command


def test_youtube_handler_rejects_empty_query() -> None:
    intent = ParsedIntent(IntentType.YOUTUBE, "")

    result = CommandHandlers().youtube_search(intent)

    assert result.success is False
    assert "Please tell me" in result.message
