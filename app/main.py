"""Desktop entry point for the conversational voice assistant."""

import pyttsx3
import speech_recognition as sr

from app.core.assistant import Assistant


def main() -> None:
    """Initialize speech services and launch the assistant."""
    recognizer = sr.Recognizer()
    speech_engine = pyttsx3.init()

    assistant = Assistant(
        recognizer=recognizer,
        microphone_factory=sr.Microphone,
        speech_engine=speech_engine,
    )

    try:
        assistant.run()
    except KeyboardInterrupt:
        print("\nAssistant stopped by keyboard interruption.")
    finally:
        speech_engine.stop()


if __name__ == "__main__":
    main()
