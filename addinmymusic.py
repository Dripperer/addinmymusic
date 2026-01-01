# ===============================
# AutoDrummer AI - Stylish Web App
# ===============================

import os
import sys
import subprocess

def install(pkg):
    subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])

for p in ["librosa", "numpy", "soundfile", "flask", "pydub"]:
    try:
        __import__(p)
    except:
        install(p)

import librosa
import numpy as np
import soundfile as sf
from flask import Flask, request, send_file
from pydub import AudioSegment

app = Flask(__name__)

UPLOAD = "uploads"
OUTPUT = "output"
os.makedirs(UPLOAD, exist_ok=True)
os.makedirs(OUTPUT, exist_ok=True)

def generate_drums(bpm, duration):
    sr = 44100
    beat = 60 / bpm
    t = np.linspace(0, beat, int(sr * beat))

    kick = np.sin(2*np.pi*55*t) * np.exp(-6*t)
    snare = np.random.randn(len(t)) * np.exp(-12*t)
    hihat = np.random.randn(len(t)) * np.exp(-25*t)

    track = np.zeros(int(sr * duration))

    for i in range(int(duration / beat)):
        p = int(i * beat * sr)
        if i % 4 == 0:
            track[p:p+len(kick)] += kick
        if i % 4 == 2:
            track[p:p+len(snare)] += snare
        track[p:p+len(hihat)] += hihat * 0.25

    return track, sr

@app.route("/")
def home():
    return """
<!DOCTYPE html>
<html>
<head>
<title>AutoDrummer AI</title>
<style>
body {
    margin: 0;
    font-family: 'Segoe UI', sans-serif;
    background: radial-gradient(circle at top, #1b1b2f, #0f0f1a);
    color: #ffffff;
}
.container {
    max-width: 500px;
    margin: 100px auto;
    background: rgba(255,255,255,0.05);
    backdrop-filter: blur(12px);
    padding: 40px;
    border-radius: 20px;
    box-shadow: 0 0 40px rgba(0,0,0,0.6);
}
h1 {
    text-align: center;
    font-size: 2.2em;
    margin-bottom: 10px;
}
p {
    text-align: center;
    opacity: 0.85;
}
input[type=file] {
    width: 100%;
    padding: 12px;
    margin-top: 20px;
    background: #111;
    border: 1px solid #333;
    border-radius: 10px;
    color: white;
}
button {
    width: 100%;
    margin-top: 25px;
    padding: 15px;
    border: none;
    border-radius: 12px;
    font-size: 1em;
    font-weight: bold;
    background: linear-gradient(135deg, #ff416c, #ff4b2b);
    color: white;
    cursor: pointer;
    transition: transform 0.2s, box-shadow 0.2s;
}
button:hover {
    transform: scale(1.03);
    box-shadow: 0 0 20px #ff4b2b;
}
footer {
    margin-top: 30px;
    text-align: center;
    font-size: 0.8em;
    opacity: 0.6;
}
</style>
</head>
<body>
<div class="container">
<h1>🥁 AutoDrummer AI</h1>
<p>Aggiungi automaticamente la batteria alla tua canzone</p>
<form action="/upload" method="post" enctype="multipart/form-data">
<input type="file" name="song" required>
<button type="submit">GENERA BATTERIA</button>
</form>
<footer>
Creato per musicisti, band e producer 🎸
</footer>
</div>
</body>
</html>
"""

@app.route("/upload", methods=["POST"])
def upload():
    file = request.files["song"]
    path = os.path.join(UPLOAD, file.filename)
    file.save(path)

    y, sr = librosa.load(path)
    tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
    duration = librosa.get_duration(y=y, sr=sr)

    drums, sr = generate_drums(tempo, duration)
    drum_path = os.path.join(OUTPUT, "drums.wav")
    sf.write(drum_path, drums, sr)

    song = AudioSegment.from_file(path)
    drum = AudioSegment.from_file(drum_path)
    final = song.overlay(drum)

    out_path = os.path.join(OUTPUT, "final.wav")
    final.export(out_path, format="wav")

    return send_file(out_path, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)
