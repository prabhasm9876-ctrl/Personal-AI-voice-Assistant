# Offline AI Voice Assistant
# Uses LM Studio (OpenAI-compatible API), Vosk STT, Piper/pyttsx3 TTS
# Non-streaming, short context, low tokens, GPU offload assumed via LM Studio

import json
import queue
import sounddevice as sd
import vosk
import requests
import pyttsx3
from llm.ollama_llm import ask_ollama


LM_STUDIO_API = "http://127.0.0.1:8000/assistant/chat"
MODEL_NAME = "mistral:instruct"          # Fast model
MAX_TOKENS = 12000              # Hard limit
TEMPERATURE = 0.7
TOP_P = 0.9
CONTEXT_SYSTEM_PROMPT = (
    "You are a fast offline assistant. "
    "Answer briefly in at most 4 sentences."
)

SAMPLE_RATE = 16000
VOSK_MODEL_PATH = "models/vosk-model-small-en-us"

engine = pyttsx3.init()
engine.setProperty('rate', 180)
engine.setProperty('volume', 1.0)

def speak(text: str):
    engine.say(text)
    engine.runAndWait()
#vosk
model = vosk.Model(VOSK_MODEL_PATH)
q = queue.Queue()

def audio_callback(indata, frames, time, status):
    q.put(bytes(indata))

def listen_once():
    with sd.RawInputStream(
        samplerate=SAMPLE_RATE,
        blocksize=8000,
        dtype='int16',
        channels=1,
        callback=audio_callback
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

# import requests

# OLLAMA_URL = "http://127.0.0.1:8000/assistant/chat?text="
# MODEL = "mistral"   # or phi, tinyllama, whatever you already pulled

# def ask_llm(prompt):
#     payload = {
#         "model": MODEL,
#         "prompt": prompt,
#         "stream": False,
#         "options": {
#             "num_ctx": 2048,
#             "num_predict": 200,
#             "temperature": 0.7,
#             "top_p": 0.9
#         }
#     }

#     r = requests.post(OLLAMA_URL, json=payload, timeout=120)
#     r.raise_for_status()
#     return r.json()["response"]

#     response = requests.post(LM_STUDIO_API, json=payload, timeout=120)
#     response.raise_for_status()
#     data = response.json()                                              

#     return data["choices"][0]["message"]["content"].strip()

# =========================
# MAIN LOOP
# =========================

def main():
    print("Offline AI Assistant ready (fast mode)")

    while True:
        print("\nChoose input method: (0) Voice (1) Text")
        inp = input().strip()

        if inp == "0":
            print("Voice mode activated. Say 'exit' to quit completely.")

            while True:
                user_text = listen_once()
                print("You (voice):", user_text)
                if user_text.lower()=="exit ip ":
                    break   # Go back to voice/text selection

                if user_text.lower() == "exit" or user_text.lower() in {"quit", "stop"}:
                    speak("Goodbye")
                    return   # FULL EXIT

                answer = ask_ollama(user_text)
                print("AI:", answer)
                speak(answer)

        # -------- TEXT MODE --------
        elif inp == "1":
            print("Text mode activated. Type 'exit' to change mode. Type 'quit' or 'stop' to quit.")

            while True:
                user_text = input("You: ").strip()

                if user_text.lower() == "exit":
                    break   # Go back to voice/text selection

                if user_text.lower() in {"quit", "stop"}:
                    speak("Goodbye")
                    return   # FULL EXIT

                answer = ask_ollama(user_text)
                print("AI:", answer)

        else:
            print("Invalid choice. Enter 0 or 1.")

if __name__ == "__main__":
    main()
