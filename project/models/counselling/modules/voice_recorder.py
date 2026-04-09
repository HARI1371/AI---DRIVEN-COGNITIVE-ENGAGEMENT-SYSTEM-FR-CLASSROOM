import speech_recognition as sr
import threading

recognizer = sr.Recognizer()
microphone = sr.Microphone()

recording = False
audio_chunks = []


def record_loop():

    global recording, audio_chunks

    with microphone as source:

        recognizer.adjust_for_ambient_noise(source)

        while recording:
            try:
                audio = recognizer.listen(source, phrase_time_limit=5)
                audio_chunks.append(audio)
            except:
                pass


def start_recording():

    global recording, audio_chunks

    recording = True
    audio_chunks = []

    thread = threading.Thread(target=record_loop)
    thread.start()

    print("Recording started...")


def stop_recording():

    global recording

    recording = False

    print("Recording stopped")

    text = ""

    for audio in audio_chunks:
        try:
            part = recognizer.recognize_google(audio)
            text += part + " "
        except:
            pass

    return text.strip()