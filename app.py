import os
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from dotenv import load_dotenv

from src.loader import load_pdf
from src.chunker import chunk_text
from src.embeddings import store_embeddings, reset_collection, get_collection
from src.rag_pipeline import run_rag_pipeline

load_dotenv()

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "data"
ALLOWED_EXTENSIONS = {"pdf"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16MB max

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Only PDF files are allowed"}), 400

    filepath = os.path.join(app.config["UPLOAD_FOLDER"], "uploaded.pdf")
    file.save(filepath)

    try:
        reset_collection()
        text = load_pdf(filepath)
        if not text.strip():
            return jsonify({"error": "PDF appears to be empty or unreadable"}), 400
        chunks = chunk_text(text)
        store_embeddings(chunks)
        return jsonify({
            "message": f"Document indexed successfully",
            "filename": file.filename,
            "chunks": len(chunks)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    if not data or "message" not in data:
        return jsonify({"error": "No message provided"}), 400

    query = data["message"].strip()
    if not query:
        return jsonify({"error": "Message cannot be empty"}), 400

    try:
        collection = get_collection()
        if collection.count() == 0:
            return jsonify({
                "answer": "Please upload a PDF document first before asking questions.",
                "intent": "no_document"
            })

        answer = run_rag_pipeline(query)
        return jsonify({"answer": answer, "intent": "processed"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/reset", methods=["POST"])
def reset():
    try:
        reset_collection()
        upload_path = os.path.join(app.config["UPLOAD_FOLDER"], "uploaded.pdf")
        if os.path.exists(upload_path):
            os.remove(upload_path)
        return jsonify({"message": "Session reset successfully"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/status", methods=["GET"])
def status():
    try:
        collection = get_collection()
        count = collection.count()
        return jsonify({"indexed": count > 0, "chunks": count})
    except Exception:
        return jsonify({"indexed": False, "chunks": 0})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
