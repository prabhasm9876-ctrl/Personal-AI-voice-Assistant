import sounddevice as sd

print(sd.query_devices())
rec = sd.rec()
sd.play(rec)