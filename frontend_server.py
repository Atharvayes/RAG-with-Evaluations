
import logging
import uuid

from flask import Flask, render_template, request, jsonify

from src.rag_pipeline import RAGPipeline


# =========================================
# APPLICATION CONFIGURATION
# =========================================

app = Flask(
    __name__,
    template_folder="frontend/templates",
    static_folder="frontend/static"
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MAX_HISTORY_MESSAGES = 12


# =========================================
# INITIALIZE RAG PIPELINE
# =========================================

logger.info("Initializing Middle-earth RAG pipeline...")

rag_pipeline = RAGPipeline()

logger.info("Middle-earth RAG pipeline initialized.")


# =========================================
# CONVERSATION STORAGE
# =========================================

conversations = {}


def get_conversation(conversation_id):

    if conversation_id not in conversations:

        conversations[conversation_id] = []

    return conversations[conversation_id]


# =========================================
# FRONTEND ROUTE
# =========================================

@app.route("/")
def index():

    return render_template("index.html")


# =========================================
# HEALTH CHECK
# =========================================

@app.route("/api/health", methods=["GET"])
def health():

    return jsonify({
        "status": "online",
        "application": "Middle-earth AI",
        "rag_pipeline": "initialized"
    })


# =========================================
# CHAT API
# =========================================

@app.route("/api/chat", methods=["POST"])
def chat():

    try:

        data = request.get_json(silent=True) or {}

        message = data.get("message", "").strip()
        conversation_id = data.get("conversation_id")

        # Validate message

        if not message:

            return jsonify({
                "error": "Message cannot be empty."
            }), 400

        if len(message) > 10000:

            return jsonify({
                "error": "Message is too long."
            }), 400

        # Create conversation ID if missing

        if not conversation_id:

            conversation_id = str(uuid.uuid4())

        # Retrieve conversation history

        history = get_conversation(conversation_id)

        # Use previous messages as conversational context

        conversation_history = history[-MAX_HISTORY_MESSAGES:]

        # Store current user message

        history.append({
            "role": "user",
            "content": message
        })

        logger.info(
            "Processing query for conversation %s",
            conversation_id
        )

        # =================================
        # CALL EXISTING RAG PIPELINE
        # =================================

        result = rag_pipeline.ask(
            query=message,
            conversation_history=conversation_history
        )

        answer = result.get("answer", "")

        citations = result.get("citations", [])

        if not answer:
            raise ValueError("RAG pipeline returned an empty answer.")

        # Store assistant response

        history.append({
            "role": "assistant",
            "content": answer
        })

        logger.info("RAG response generated successfully.")

        # =================================
        # API RESPONSE
        # =================================

        return jsonify({

            "conversation_id": conversation_id,

            "answer": answer,

            "citations": citations,

            "metadata": {

                "model": result.get("model"),

                "context_tokens": result.get("context_tokens"),

                "usage": result.get("usage"),

                "retrieved_chunks": len(
                    result.get("retrieved_chunks", [])
                )

            }

        }), 200

    except Exception:

        logger.exception("Error processing chat request.")

        return jsonify({

            "error": "The archives encountered an error while processing your question."

        }), 500





# =========================================
# APPLICATION ENTRY POINT
# =========================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )


