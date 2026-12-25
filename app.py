# Offline AI Voice & Text Assistant (CLI)
# Uses Ollama (local REST API), Vosk STT (offline), and pyttsx3 TTS.

import json
import os
import queue
import sys

import pyttsx3
import sounddevice as sd
import vosk

from llm.ollama_llm import DEFAULT_MODEL, ask_ollama

SAMPLE_RATE = 16000
VOSK_MODEL_PATH = os.getenv("VOSK_MODEL_PATH", "models/vosk-model-small-en-us")

engine = pyttsx3.init()
engine.setProperty("rate", 180)
engine.setProperty("volume", 1.0)

q: "queue.Queue[bytes]" = queue.Queue()


def speak(text: str) -> None:
    engine.say(text)
    engine.runAndWait()


def audio_callback(indata, frames, time, status) -> None:
    q.put(bytes(indata))


def load_vosk_model() -> vosk.Model:
    if not os.path.exists(VOSK_MODEL_PATH):
        print(
            f"ERROR: Vosk model not found at '{VOSK_MODEL_PATH}'.\n"
            "Download 'vosk-model-small-en-us-0.15' from https://alphacephei.com/vosk/models "
            "and extract it to 'models/vosk-model-small-en-us'."
        )
        sys.exit(1)
    return vosk.Model(VOSK_MODEL_PATH)


def listen_once(model: vosk.Model) -> str:
    with sd.RawInputStream(
        samplerate=SAMPLE_RATE,
        blocksize=8000,
        dtype="int16",
        channels=1,
        callback=audio_callback,
    ):
        recognizer = vosk.KaldiRecognizer(model, SAMPLE_RATE)
        print("Listening... Speak now")
        while True:
            data = q.get()
            if recognizer.AcceptWaveform(data):
                result = json.loads(recognizer.Result())
                text = result.get("text", "").strip()
                if text:
                    return text


def main() -> None:
    print(f"Offline AI Assistant ready (model: {DEFAULT_MODEL})")
    vosk_model = None

    while True:
        print("\nChoose input method: (0) Voice (1) Text (q) Quit")
        inp = input().strip().lower()

        if inp == "q":
            print("Goodbye.")
            return

        if inp == "0":
            if vosk_model is None:
                vosk_model = load_vosk_model()
            print("Voice mode activated. Say 'back' to switch mode, or 'exit'/'quit'/'stop' to quit.")

            while True:
                user_text = listen_once(vosk_model)
                print("You (voice):", user_text)
                lower = user_text.lower()
                if lower == "back":
                    break
                if lower in {"exit", "quit", "stop"}:
                    speak("Goodbye")
                    return

                answer = ask_ollama(user_text, model_name=DEFAULT_MODEL)
                print("AI:", answer)
                speak(answer)

        elif inp == "1":
            print("Text mode activated. Type 'exit' to change mode, or 'quit'/'stop' to quit.")

            while True:
                user_text = input("You: ").strip()
                lower = user_text.lower()
                if lower == "exit":
                    break
                if lower in {"quit", "stop"}:
                    speak("Goodbye")
                    return

                answer = ask_ollama(user_text, model_name=DEFAULT_MODEL)
                print("AI:", answer)

        else:
            print("Invalid choice. Enter 0, 1, or q.")


if __name__ == "__main__":
    main()
