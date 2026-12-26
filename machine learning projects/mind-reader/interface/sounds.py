import io
import threading
import wave
import winsound

import numpy as np

RATE = 44100
VOLUME = 0.16


def make_tone(notes, seconds):
    time = np.arange(int(RATE * seconds)) / RATE
    sound = sum(np.sin(2 * np.pi * note * time) for note in notes) / len(notes)
    fade_in = np.minimum(time / 0.02, 1)
    fade_out = np.exp(-5 * time / seconds) * np.minimum((seconds - time) / 0.03, 1)
    samples = (sound * fade_in * fade_out * VOLUME * 32767).astype("<i2")
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes(samples.tobytes())
    return buffer.getvalue()


COUNT_SOUND = make_tone([330], 0.3)
GO_SOUND = make_tone([523, 659], 0.6)


def play_sound(sound):
    threading.Thread(target=winsound.PlaySound, args=(sound, winsound.SND_MEMORY), daemon=True).start()
