"""Command handler services for the voice assistant."""

from datetime import datetime
from urllib.parse import quote_plus

import wikipedia
from wikipedia.exceptions import DisambiguationError, PageError, WikipediaException

from app.intents.parser import IntentType, ParsedIntent
from app.intents.router import CommandResult, IntentRouter


class CommandHandlers:
    """Implement assistant responses for supported intents."""

    def greeting(self, intent: ParsedIntent) -> CommandResult:
        """Respond to a greeting."""
        return CommandResult(
            success=True,
            message="Hello! I'm your voice assistant. How can I help you?",
        )

    def get_time(self, intent: ParsedIntent) -> CommandResult:
        """Return the current local system time."""
        current_time = datetime.now().strftime("%I:%M %p")

        return CommandResult(
            success=True,
            message=f"The current time is {current_time}.",
        )

    def get_date(self, intent: ParsedIntent) -> CommandResult:
        """Return the current local system date."""
        current_date = datetime.now().strftime("%A, %d %B %Y")

        return CommandResult(
            success=True,
            message=f"Today's date is {current_date}.",
        )

    def wikipedia_search(self, intent: ParsedIntent) -> CommandResult:
        """Retrieve a short Wikipedia summary."""
        query = intent.query.strip()

        if not query:
            return CommandResult(
                success=False,
                message="Please tell me what you want to search on Wikipedia.",
            )

        try:
            summary = wikipedia.summary(
                query,
                sentences=2,
                auto_suggest=False,
            )
        except DisambiguationError as error:
            options = ", ".join(error.options[:5])
            return CommandResult(
                success=False,
                message=f"That topic is ambiguous. Possible topics: {options}.",
            )
        except PageError:
            return CommandResult(
                success=False,
                message=f"I couldn't find a Wikipedia page for {query}.",
            )
        except WikipediaException:
            return CommandResult(
                success=False,
                message="Wikipedia is currently unavailable. Please try again later.",
            )

        return CommandResult(
            success=True,
            message=summary,
        )

    def youtube_search(self, intent: ParsedIntent) -> CommandResult:
        """Create a YouTube search URL for the requested query."""
        query = intent.query.strip()

        if not query:
            return CommandResult(
                success=False,
                message="Please tell me what you want to search on YouTube.",
            )

        search_url = f"https://www.youtube.com/results?search_query={quote_plus(query)}"

        return CommandResult(
            success=True,
            message=f"Here is your YouTube search link: {search_url}",
        )

    def tell_joke(self, intent: ParsedIntent) -> CommandResult:
        """Return a simple built-in joke."""
        return CommandResult(
            success=True,
            message=(
                "Why do programmers prefer dark mode? "
                "Because light attracts bugs!"
            ),
        )


def build_router(handlers: CommandHandlers | None = None) -> IntentRouter:
    """Create a router and register all implemented command handlers."""
    command_handlers = handlers or CommandHandlers()
    router = IntentRouter()

    router.register(IntentType.GREETING, command_handlers.greeting)
    router.register(IntentType.TIME, command_handlers.get_time)
    router.register(IntentType.DATE, command_handlers.get_date)
    router.register(IntentType.WIKIPEDIA, command_handlers.wikipedia_search)
    router.register(IntentType.YOUTUBE, command_handlers.youtube_search)
    router.register(IntentType.JOKE, command_handlers.tell_joke)

    return router
