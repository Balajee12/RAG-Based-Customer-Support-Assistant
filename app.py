import os
import logging
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from dotenv import load_dotenv
from werkzeug.utils import secure_filename

from src.loader import load_pdf
from src.chunker import chunk_text
from src.embeddings import store_embeddings, reset_collection, get_collection
from src.rag_pipeline import run_rag_pipeline

load_dotenv()

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("app.log"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)

# ── App Config ────────────────────────────────────────────────────────────────
app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})

app.config.update(
    UPLOAD_FOLDER="data",
    MAX_CONTENT_LENGTH=16 * 1024 * 1024,
    SECRET_KEY=os.getenv("SECRET_KEY", os.urandom(32)),
    ENV=os.getenv("FLASK_ENV", "production"),
    DEBUG=os.getenv("FLASK_ENV") == "development",
)

ALLOWED_EXTENSIONS = {"pdf"}
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


# ── Security Headers ──────────────────────────────────────────────────────────
@app.after_request
def set_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


# ── Error Handlers ────────────────────────────────────────────────────────────
@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Resource not found"}), 404


@app.errorhandler(413)
def too_large(e):
    return jsonify({"error": "File too large. Maximum size is 16MB"}), 413


@app.errorhandler(500)
def server_error(e):
    logger.error(f"Internal server error: {e}")
    return jsonify({"error": "Internal server error"}), 500


# ── Helpers ───────────────────────────────────────────────────────────────────
def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# ── Routes ────────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]

    if not file.filename:
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Only PDF files are allowed"}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], "uploaded.pdf")
    file.save(filepath)
    logger.info(f"File uploaded: {filename}")

    try:
        reset_collection()
        text = load_pdf(filepath)
        if not text.strip():
            return jsonify({"error": "PDF appears to be empty or unreadable"}), 400
        chunks = chunk_text(text)
        store_embeddings(chunks)
        logger.info(f"Indexed {len(chunks)} chunks from {filename}")
        return jsonify({
            "message": "Document indexed successfully",
            "filename": filename,
            "chunks": len(chunks),
        })
    except Exception as e:
        logger.error(f"Upload error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True)
    if not data or "message" not in data:
        return jsonify({"error": "No message provided"}), 400

    query = data["message"].strip()
    if not query:
        return jsonify({"error": "Message cannot be empty"}), 400

    if len(query) > 2000:
        return jsonify({"error": "Message too long. Max 2000 characters"}), 400

    try:
        collection = get_collection()
        if collection.count() == 0:
            return jsonify({
                "answer": "Please upload a PDF document first before asking questions.",
                "intent": "no_document",
            })

        logger.info(f"Query: {query[:80]}...")
        answer = run_rag_pipeline(query)
        return jsonify({"answer": answer, "intent": "processed"})
    except Exception as e:
        logger.error(f"Chat error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/reset", methods=["POST"])
def reset():
    try:
        reset_collection()
        upload_path = os.path.join(app.config["UPLOAD_FOLDER"], "uploaded.pdf")
        if os.path.exists(upload_path):
            os.remove(upload_path)
        logger.info("Session reset")
        return jsonify({"message": "Session reset successfully"})
    except Exception as e:
        logger.error(f"Reset error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/status", methods=["GET"])
def status():
    try:
        collection = get_collection()
        count = collection.count()
        return jsonify({"indexed": count > 0, "chunks": count})
    except Exception:
        return jsonify({"indexed": False, "chunks": 0})


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "env": app.config["ENV"]}), 200


if __name__ == "__main__":
    env = os.getenv("FLASK_ENV", "production")
    if env == "development":
        app.run(debug=True, port=5000)
    else:
        from waitress import serve
        logger.info("Starting production server on http://0.0.0.0:5000")
        serve(app, host="0.0.0.0", port=5000, threads=4)
