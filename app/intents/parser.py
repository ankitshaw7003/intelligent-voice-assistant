"""Normalize user commands and identify their intended action."""

from dataclasses import dataclass
from enum import Enum
from typing import ClassVar


class IntentType(str, Enum):
    GREETING = "greeting"
    TIME = "time"
    DATE = "date"
    WIKIPEDIA = "wikipedia"
    YOUTUBE = "youtube"
    JOKE = "joke"
    EXIT = "exit"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class ParsedIntent:
    """Structured representation of a recognized command."""

    intent: IntentType
    query: str = ""


class IntentParser:
    """Convert natural-language command text into structured intents."""

    _EXIT_PHRASES: ClassVar[frozenset[str]] = frozenset(
        {
            "exit",
            "quit",
            "stop assistant",
            "shutdown assistant",
            "goodbye",
            "bye",
        }
    )

    _GREETING_PHRASES: ClassVar[frozenset[str]] = frozenset(
        {
            "hello",
            "hi",
            "hey",
            "hello assistant",
            "hi assistant",
            "hey assistant",
            "good morning",
            "good afternoon",
            "good evening",
        }
    )

    def parse(self, text: str) -> ParsedIntent:
        """Identify an intent using normalized command text."""
        if not isinstance(text, str):
            return ParsedIntent(IntentType.UNKNOWN)

        normalized = " ".join(text.casefold().strip().split())
        normalized = normalized.rstrip(".,!?")

        if not normalized:
            return ParsedIntent(IntentType.UNKNOWN)

        if normalized in self._EXIT_PHRASES:
            return ParsedIntent(IntentType.EXIT)

        if normalized in self._GREETING_PHRASES:
            return ParsedIntent(IntentType.GREETING)

        if self._matches_time(normalized):
            return ParsedIntent(IntentType.TIME)

        if self._matches_date(normalized):
            return ParsedIntent(IntentType.DATE)

        query = self._extract_query(
            normalized,
            (
                "search wikipedia for ",
                "wikipedia ",
                "tell me about ",
                "who is ",
                "what is ",
                "search for information about ",
            ),
        )
        if query:
            return ParsedIntent(IntentType.WIKIPEDIA, query)

        query = self._extract_query(
            normalized,
            (
                "search youtube for ",
                "search youtube ",
                "play on youtube ",
                "youtube ",
            ),
        )
        if query:
            return ParsedIntent(IntentType.YOUTUBE, query)

        if any(
            phrase in normalized
            for phrase in (
                "tell me a joke",
                "make me laugh",
                "say a joke",
                "joke",
            )
        ):
            return ParsedIntent(IntentType.JOKE)

        return ParsedIntent(IntentType.UNKNOWN)

    @staticmethod
    def _matches_time(text: str) -> bool:
        return text in {
            "time",
            "what time is it",
            "tell me the time",
            "current time",
            "what is the time",
            "what's the time",
        }

    @staticmethod
    def _matches_date(text: str) -> bool:
        return text in {
            "date",
            "today's date",
            "what is the date",
            "what's the date",
            "what is today's date",
            "tell me the date",
            "current date",
        }

    @staticmethod
    def _extract_query(text: str, prefixes: tuple[str, ...]) -> str:
        for prefix in prefixes:
            if text.startswith(prefix):
                query = text[len(prefix):].strip(" .,!?")
                if query:
                    return query

        return ""
