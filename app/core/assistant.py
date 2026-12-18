"""Core execution loop for the conversational voice assistant."""

from collections.abc import Callable
from typing import Protocol

import speech_recognition as sr

from app.handlers.command_handlers import build_router
from app.intents.parser import IntentParser
from app.intents.router import CommandResult, IntentRouter


class SpeechEngine(Protocol):
    """Minimal interface required from a text-to-speech engine."""

    def say(self, text: str) -> None: ...

    def runAndWait(self) -> None: ...

    def stop(self) -> None: ...


class Assistant:
    """Coordinate speech input, intent routing, and spoken responses."""

    def __init__(
        self,
        recognizer: sr.Recognizer | None = None,
        microphone_factory: Callable[[], object] | None = None,
        speech_engine: SpeechEngine | None = None,
        parser: IntentParser | None = None,
        router: IntentRouter | None = None,
    ) -> None:
        self.recognizer = recognizer or sr.Recognizer()
        self.microphone_factory = microphone_factory or sr.Microphone
        self.speech_engine = speech_engine
        self.parser = parser or IntentParser()
        self.router = router or build_router()

    def speak(self, text: str) -> None:
        """Speak a response and wait for playback to finish."""
        if not text or self.speech_engine is None:
            return

        self.speech_engine.say(text)
        self.speech_engine.runAndWait()

    def listen_once(self) -> str | None:
        """Capture one microphone utterance and transcribe it."""
        try:
            with self.microphone_factory() as microphone:
                audio = self.recognizer.listen(
                    microphone,
                    timeout=5,
                    phrase_time_limit=10,
                )

            return self.recognizer.recognize_google(audio)

        except sr.WaitTimeoutError:
            self.speak("I didn't hear anything. Please try again.")
        except sr.UnknownValueError:
            self.speak("Sorry, I couldn't understand that.")
        except sr.RequestError:
            self.speak("Speech recognition is unavailable. Check your internet connection.")
        except OSError:
            self.speak("I couldn't access the microphone. Please check your audio device.")

        return None

    def process_text(self, text: str) -> CommandResult:
        """Parse and route recognized text, then speak the result."""
        parsed_intent = self.parser.parse(text)
        result = self.router.route(parsed_intent)
        self.speak(result.message)
        return result

    def run(self) -> None:
        """Run the assistant until an exit command is recognized."""
        self.speak("Voice assistant started. How can I help you?")

        while True:
            text = self.listen_once()

            if text is None:
                continue

            result = self.process_text(text)

            if result.should_exit:
                break

        if self.speech_engine is not None:
            self.speech_engine.stop()
