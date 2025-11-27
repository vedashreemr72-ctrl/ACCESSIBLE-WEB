from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import pdfplumber
from gtts import gTTS
import os
from deep_translator import GoogleTranslator

app = Flask(__name__)
CORS(app)

extracted_text = ""

# PDF Upload
@app.route("/upload-pdf", methods=["POST"])
def upload_pdf():
    global extracted_text
    if "pdf" not in request.files:
        return jsonify({"error": "No PDF uploaded"}), 400
    file = request.files["pdf"]
    try:
        with pdfplumber.open(file) as pdf:
            text = ""
            for page in pdf.pages:
                text += page.extract_text() or ""
        if not text.strip():
            return jsonify({"error": "No readable text found in PDF"}), 400
        extracted_text = text
        return jsonify({"text": extracted_text}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# 🔊 Text → Audio
@app.route("/text-to-audio", methods=["POST"])
def text_to_audio():
    global extracted_text
    data = request.get_json()
    text = data.get("text","").strip() or extracted_text
    lang = data.get("lang","en").strip()

    if not text:
        return jsonify({"error": "No text available"}), 400

    try:
        tts = gTTS(text=text, lang=lang)
        tts.save("output.mp3")
        return jsonify({"success": True}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Play Audio
@app.route("/audio")
def get_audio():
    if not os.path.exists("output.mp3"):
        return "Audio not generated yet", 404
    return send_file("output.mp3", mimetype="audio/mpeg")


# 🌍 Translate Text
@app.route("/translate", methods=["POST"])
def translate():
    global extracted_text
    data = request.get_json()
    text = data.get("text","").strip() or extracted_text
    target_lang = data.get("target_lang","").strip()

    if not text:
        return jsonify({"error": "Extract/Paste text first"}), 400
    if not target_lang:
        return jsonify({"error": "Select a language"}), 400

    try:
        result = GoogleTranslator(source="auto", target=target_lang).translate(text)
        return jsonify({"translated": result}), 200
    except Exception as e:
        return jsonify({"error": "Translation failed"}), 500


if __name__ == "__main__":
    app.run(debug=True)
