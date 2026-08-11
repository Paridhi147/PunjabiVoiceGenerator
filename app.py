from flask import Flask, render_template, request
import azure.cognitiveservices.speech as speechsdk
import os
import uuid

app = Flask(__name__)

AUDIO_FOLDER = "static/audio"
os.makedirs(AUDIO_FOLDER, exist_ok=True)


# Available Punjabi voices
VOICES = {
    "vaani": "pa-IN-VaaniNeural",
    "ojas": "pa-IN-OjasNeural"
}


def generate_punjabi_voice(text, voice_name, filepath):

    speech_key = os.environ.get("SPEECH_KEY")
    speech_region = os.environ.get("SPEECH_REGION")

    if not speech_key or not speech_region:
        raise Exception("Azure Speech credentials are not configured.")

    speech_config = speechsdk.SpeechConfig(
        subscription=speech_key,
        region=speech_region
    )

    # Set the selected Punjabi voice
    speech_config.speech_synthesis_voice_name = voice_name

    audio_config = speechsdk.audio.AudioOutputConfig(
        filename=filepath
    )

    synthesizer = speechsdk.SpeechSynthesizer(
        speech_config=speech_config,
        audio_config=audio_config
    )

    result = synthesizer.speak_text_async(text).get()

    if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:

        print("Punjabi voice generated successfully.")
        print("Voice:", voice_name)

        return True

    elif result.reason == speechsdk.ResultReason.Canceled:

        cancellation = result.cancellation_details

        print("Speech synthesis canceled.")
        print("Reason:", cancellation.reason)
        print("Error:", cancellation.error_details)

        raise Exception(
            "Azure Speech synthesis failed: "
            + str(cancellation.error_details)
        )

    else:

        raise Exception("Unknown Azure Speech synthesis error.")


@app.route("/", methods=["GET", "POST"])
def index():

    audio_file = None
    error = None

    # Default voice
    selected_voice = "vaani"

    if request.method == "POST":

        text = request.form.get("text", "").strip()

        # Get selected voice
        selected_voice = request.form.get("voice", "vaani")

        # Make sure only valid voices can be selected
        if selected_voice not in VOICES:
            selected_voice = "vaani"

        if not text:

            error = "Please enter some Punjabi text."

            return render_template(
                "index.html",
                audio_file=None,
                error=error,
                selected_voice=selected_voice
            )

        filename = f"{uuid.uuid4()}.mp3"

        filepath = os.path.join(
            AUDIO_FOLDER,
            filename
        )

        try:

            print("Generating Punjabi voice...")
            print("Text:", text)
            print("Selected voice:", VOICES[selected_voice])

            generate_punjabi_voice(
                text,
                VOICES[selected_voice],
                filepath
            )

            audio_file = filename

        except Exception as e:

            print("TTS ERROR:", str(e))

            if os.path.exists(filepath):
                os.remove(filepath)

            error = (
                "Unable to generate voice. "
                "Please try again."
            )

    return render_template(
        "index.html",
        audio_file=audio_file,
        error=error,
        selected_voice=selected_voice
    )


@app.route("/test")
def test():

    return "Flask is working!"


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )

