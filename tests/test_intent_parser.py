"""Tests for natural-language intent parsing."""

import pytest

from app.intents.parser import IntentParser, IntentType


@pytest.fixture
def parser() -> IntentParser:
    return IntentParser()


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("hello", IntentType.GREETING),
        ("HELLO ASSISTANT!", IntentType.GREETING),
        ("good morning", IntentType.GREETING),
        ("what time is it?", IntentType.TIME),
        ("current time", IntentType.TIME),
        ("what is today's date", IntentType.DATE),
        ("tell me the date", IntentType.DATE),
        ("tell me a joke", IntentType.JOKE),
        ("make me laugh", IntentType.JOKE),
        ("bye", IntentType.EXIT),
        ("stop assistant", IntentType.EXIT),
        ("random unsupported command", IntentType.UNKNOWN),
        ("", IntentType.UNKNOWN),
    ],
)
def test_parse_basic_intents(
    parser: IntentParser,
    text: str,
    expected: IntentType,
) -> None:
    result = parser.parse(text)
    assert result.intent == expected


@pytest.mark.parametrize(
    ("text", "expected_query"),
    [
        ("wikipedia Albert Einstein", "albert einstein"),
        ("search wikipedia for Python programming", "python programming"),
        ("tell me about machine learning", "machine learning"),
        ("who is Ada Lovelace", "ada lovelace"),
        ("what is neural networks", "neural networks"),
    ],
)
def test_parse_wikipedia_query(
    parser: IntentParser,
    text: str,
    expected_query: str,
) -> None:
    result = parser.parse(text)

    assert result.intent == IntentType.WIKIPEDIA
    assert result.query == expected_query


@pytest.mark.parametrize(
    ("text", "expected_query"),
    [
        ("youtube Python tutorial", "python tutorial"),
        ("search youtube for AI news", "ai news"),
        ("play on youtube music", "music"),
    ],
)
def test_parse_youtube_query(
    parser: IntentParser,
    text: str,
    expected_query: str,
) -> None:
    result = parser.parse(text)

    assert result.intent == IntentType.YOUTUBE
    assert result.query == expected_query


def test_parser_handles_non_string_input(parser: IntentParser) -> None:
    assert parser.parse(None).intent == IntentType.UNKNOWN


def test_parser_normalizes_whitespace(parser: IntentParser) -> None:
    result = parser.parse("  HELLO   ASSISTANT  ")

    assert result.intent == IntentType.GREETING
