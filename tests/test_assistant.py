"""Tests for the assistant execution pipeline."""

from unittest.mock import MagicMock

import speech_recognition as sr

from app.core.assistant import Assistant
from app.intents.parser import IntentType, ParsedIntent
from app.intents.router import CommandResult


class FakeMicrophone:
    """Mock microphone context manager."""

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False


def create_assistant(
    recognizer=None,
    speech_engine=None,
    router=None,
):
    return Assistant(
        recognizer=recognizer or MagicMock(),
        microphone_factory=FakeMicrophone,
        speech_engine=speech_engine or MagicMock(),
        router=router or MagicMock(),
    )


def test_speak_uses_tts_engine() -> None:
    engine = MagicMock()
    assistant = create_assistant(speech_engine=engine)

    assistant.speak("Hello")

    engine.say.assert_called_once_with("Hello")
    engine.runAndWait.assert_called_once()


def test_speak_without_engine_is_safe() -> None:
    assistant = Assistant()

    assistant.speak("Hello")


def test_listen_once_returns_recognized_text() -> None:
    recognizer = MagicMock()
    recognizer.listen.return_value = "audio"
    recognizer.recognize_google.return_value = "hello assistant"

    assistant = create_assistant(recognizer=recognizer)

    result = assistant.listen_once()

    assert result == "hello assistant"
    recognizer.listen.assert_called_once()


def test_listen_once_handles_unrecognized_speech() -> None:
    recognizer = MagicMock()
    recognizer.listen.return_value = "audio"
    recognizer.recognize_google.side_effect = sr.UnknownValueError()

    engine = MagicMock()
    assistant = create_assistant(
        recognizer=recognizer,
        speech_engine=engine,
    )

    result = assistant.listen_once()

    assert result is None
    engine.say.assert_called_once_with(
        "Sorry, I couldn't understand that."
    )


def test_listen_once_handles_recognition_service_error() -> None:
    recognizer = MagicMock()
    recognizer.listen.return_value = "audio"
    recognizer.recognize_google.side_effect = sr.RequestError("offline")

    engine = MagicMock()
    assistant = create_assistant(
        recognizer=recognizer,
        speech_engine=engine,
    )

    result = assistant.listen_once()

    assert result is None
    engine.say.assert_called_once_with(
        "Speech recognition is unavailable. Check your internet connection."
    )


def test_listen_once_handles_microphone_timeout() -> None:
    recognizer = MagicMock()
    recognizer.listen.side_effect = sr.WaitTimeoutError()

    engine = MagicMock()
    assistant = create_assistant(
        recognizer=recognizer,
        speech_engine=engine,
    )

    result = assistant.listen_once()

    assert result is None
    engine.say.assert_called_once_with(
        "I didn't hear anything. Please try again."
    )


def test_process_text_parses_routes_and_speaks() -> None:
    engine = MagicMock()
    router = MagicMock()
    router.route.return_value = CommandResult(
        success=True,
        message="Hello there!",
    )

    assistant = create_assistant(
        speech_engine=engine,
        router=router,
    )

    result = assistant.process_text("hello")

    assert result.success is True
    assert result.message == "Hello there!"
    router.route.assert_called_once_with(
        ParsedIntent(IntentType.GREETING)
    )
    engine.say.assert_called_once_with("Hello there!")


def test_process_text_returns_exit_result() -> None:
    router = MagicMock()
    router.route.return_value = CommandResult(
        success=True,
        message="Goodbye!",
        should_exit=True,
    )

    assistant = create_assistant(router=router)

    result = assistant.process_text("bye")

    assert result.should_exit is True


def test_run_stops_after_exit_command() -> None:
    assistant = create_assistant()
    assistant.listen_once = MagicMock(return_value="bye")
    assistant.process_text = MagicMock(
        return_value=CommandResult(
            success=True,
            message="Goodbye!",
            should_exit=True,
        )
    )

    assistant.run()

    assistant.listen_once.assert_called_once()
    assistant.process_text.assert_called_once_with("bye")
    assistant.speech_engine.stop.assert_called_once()
