import os
from uuid import uuid4

from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv

from services.chat_engine import ChatEngine


def create_app():
    load_dotenv()

    app = Flask(__name__)
    CORS(app, resources={r"/api/*": {"origins": os.getenv("FRONTEND_ORIGIN", "*")}})

    chat_engine = ChatEngine()
    conversations = {}

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "Max AI Chatbot"})

    @app.post("/api/chat")
    def chat():
        payload = request.get_json(silent=True) or {}
        message = str(payload.get("message", "")).strip()
        session_id = str(payload.get("sessionId", "")).strip() or str(uuid4())

        if not message:
            return jsonify({"error": "Message is required."}), 400

        history = conversations.setdefault(session_id, [])
        result = chat_engine.reply(message=message, history=history)

        history.append({"role": "user", "content": message})
        history.append({"role": "assistant", "content": result["answer"]})
        conversations[session_id] = history[-20:]

        return jsonify(
            {
                "answer": result["answer"],
                "sessionId": session_id,
                "sources": result["sources"],
            }
        )

    @app.delete("/api/chat/<session_id>")
    def clear_chat(session_id):
        conversations.pop(session_id, None)
        return jsonify({"status": "cleared", "sessionId": session_id})

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=True)
