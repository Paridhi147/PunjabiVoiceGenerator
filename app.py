from flask import Flask, render_template, request, send_file
from gtts import gTTS
import os
import uuid

app = Flask(__name__)

AUDIO_FOLDER = "static/audio"
os.makedirs(AUDIO_FOLDER, exist_ok=True)

@app.route("/", methods=["GET", "POST"])
def index():
    audio_file = None

    if request.method == "POST":
        text = request.form["text"]

        filename = f"{uuid.uuid4()}.mp3"
        filepath = os.path.join(AUDIO_FOLDER, filename)

        tts = gTTS(text=text, lang="pa")
        tts.save(filepath)

        audio_file = filename

    return render_template("index.html", audio_file=audio_file)
@app.route("/test")
def test():
    return "Flask is working!"
if __name__ == "__main__":
    app.run(debug=True)