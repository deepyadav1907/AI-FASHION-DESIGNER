"""Flask application for the AI Fashion Designer TYBCA project."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

from agents import fashion_stylist_agent
from database import (
    add_message,
    create_conversation,
    delete_conversation,
    generate_conversation_title,
    get_all_conversations,
    get_complete_conversation,
    get_conversation,
    update_conversation_title,
)

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False
app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024


@app.get("/")
def home():
    return render_template("index.html")


@app.post("/api/chat")
def chat():
    try:
        data = request.get_json(silent=True) or {}
        user_prompt = str(data.get("message", "")).strip()

        if not user_prompt:
            return jsonify(success=False, message="Please enter a fashion request."), 400
        if len(user_prompt) > 2500:
            return jsonify(success=False, message="Please keep your request under 2500 characters."), 400

        conversation_id = None
        raw_id = str(data.get("conversation_id", "")).strip()
        if raw_id:
            try:
                candidate = int(raw_id)
                if candidate > 0 and get_conversation(candidate):
                    conversation_id = candidate
            except ValueError:
                pass

        if conversation_id is None:
            conversation_id = create_conversation(generate_conversation_title(user_prompt))
        if conversation_id is None:
            return jsonify(success=False, message="Could not create the chat."), 500

        if add_message(conversation_id, "user", user_prompt) is None:
            return jsonify(success=False, message="Could not save your message."), 500

        result = fashion_stylist_agent(user_prompt)
        recommendation = result["recommendation"]

        assistant_id = add_message(conversation_id, "assistant", recommendation)
        if assistant_id is None:
            return jsonify(success=False, message="Could not save the recommendation."), 500

        return jsonify(
            success=True,
            conversation_id=conversation_id,
            message_id=assistant_id,
            reply=recommendation,
            ai_provider=result.get("provider"),
        )
    except Exception:
        return jsonify(success=False, message="Something went wrong. Please try again."), 500


@app.get("/api/conversations")
def conversations():
    return jsonify(success=True, conversations=get_all_conversations())


@app.get("/api/conversations/<int:conversation_id>")
def conversation_details(conversation_id: int):
    conversation = get_complete_conversation(conversation_id)
    if not conversation:
        return jsonify(success=False, message="Conversation not found."), 404
    return jsonify(success=True, conversation=conversation)


@app.put("/api/conversations/<int:conversation_id>")
def rename_conversation(conversation_id: int):
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    if not title:
        return jsonify(success=False, message="Title cannot be empty."), 400
    if not get_conversation(conversation_id):
        return jsonify(success=False, message="Conversation not found."), 404
    if not update_conversation_title(conversation_id, title):
        return jsonify(success=False, message="Could not rename chat."), 500
    return jsonify(success=True, conversation=get_conversation(conversation_id))


@app.delete("/api/conversations/<int:conversation_id>")
def remove_conversation(conversation_id: int):
    if not get_conversation(conversation_id):
        return jsonify(success=False, message="Conversation not found."), 404
    if not delete_conversation(conversation_id):
        return jsonify(success=False, message="Could not delete chat."), 500
    return jsonify(success=True, message="Conversation deleted.")


@app.get("/api/health")
def health():
    return jsonify(
        status="running",
        project="AI Fashion Designer",
        database="SQLite",
        text_provider="Gemini",
    )


@app.errorhandler(404)
def not_found(_error):
    if request.path.startswith("/api/"):
        return jsonify(success=False, message="API endpoint not found."), 404
    return render_template("index.html"), 404


if __name__ == "__main__":
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "5000"))
    app.run(host=host, port=port, debug=False)
