# RAG-with-Evaluations

A Retrieval-Augmented Generation (RAG) application designed with an emphasis on modular architecture, retrieval pipelines, LLM evaluation, and persistent conversational interactions.

The project explores the engineering aspects of building a structured and extensible RAG system, from query processing and context retrieval to response generation and automated evaluation.

## Architecture

```text
                    USER
                     |
                     v
                FLASK APP
                     |
                     v
              REQUEST HANDLER
                     |
                     v
                RAG PIPELINE
                     |
          +----------+----------+
          |                     |
          v                     v
     QUERY PROCESSING      CONVERSATION
                                HISTORY
          |
          v
    EMBEDDING GENERATION
          |
          v
      CHROMADB
          |
          v
    CONTEXT RETRIEVAL
          |
          v
     PROMPT AUGMENTATION
          |
          v
       LLM INFERENCE
          |
          v
    RESPONSE GENERATION
          |
          v
    RESPONSE FORMATTING
          |
          v
       FLASK RESPONSE
          |
          v
       USER INTERFACE


          EVALUATION PIPELINE
                  |
                  v
          GENERATED RESPONSE
                  |
                  v
              DEEPEVAL
                  |
                  v
          METRIC EVALUATION
                  |
                  v
          EVALUATION RESULTS
```

## Core Components

### 1. RAG Pipeline
- Modular pipeline implementation.
- Query processing and embedding generation.
- Semantic retrieval using ChromaDB.
- Context retrieval and prompt augmentation.
- LLM-based response generation.
- Source-aware response formatting.

### 2. Retrieval and Embeddings
- Sentence Transformers for embedding generation.
- ChromaDB for vector storage and similarity search.
- Token-aware text processing using tiktoken.
- Separation of ingestion, retrieval, and generation responsibilities.

### 3. LLM Evaluation Framework

Integrated DeepEval-based evaluation to assess the quality of generated responses and retrieved context.

| Metric | Evaluation objective |
|---|---|
| Answer Relevancy | Relevance of the generated response to the query. |
| Faithfulness | Factual consistency with retrieved context. |
| Contextual Relevancy | Relevance of retrieved context to the query. |
| GEval | Custom evaluation criteria such as correctness and citation relevancy. |

The evaluation framework is designed to support systematic quality assessment and future regression testing.

### 4. Backend Application
- Flask-based application backend.
- REST API endpoints for handling user queries.
- Separation of application logic and RAG implementation.
- Request validation and response handling.
- Logging and error handling.

### 5. Database Persistence
- Persistent storage architecture for application data.
- Conversation and interaction persistence.
- Separation of vector storage and application-level persistence.

### 6. Frontend
- HTML, CSS, and JavaScript.
- Interactive conversational interface.
- Asynchronous request handling.
- Loading states and response rendering.
- Structured answer and source presentation.

---

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | Flask |
| Embedding Models | Sentence Transformers |
| Vector Database | ChromaDB |
| LLM Evaluation | DeepEval |
| Tokenization | tiktoken |
| Numerical Computing | NumPy |
| Environment Management | python-dotenv |
| Testing | pytest |
| Frontend | HTML, CSS, JavaScript |

---

## Project Structure

```text
RAG-with-Evaluations/
│
├── evaluation/
│   ├── config.py
│   ├── metrics.py
│   └── ...
│
├── frontend/
│   ├── templates/
│   │   └── index.html
│   │
│   └── static/
│       ├── css/
│       │   └── style.css
│       │
│       └── js/
│
├── src/
│   ├── rag_pipeline.py
│   ├── ...
│
├── tests/
│
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

*Directory structure is illustrative and should be aligned with the actual repository.*

---

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Atharvayes/RAG-with-Evaluations.git

cd RAG-with-Evaluations
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv

source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_api_key
```

### 5. Run the application

```bash
python app.py
```

Access the application at:

```text
http://127.0.0.1:5000
```

---

## Running Tests

```bash
pytest
```

---

## Engineering Objectives

- Design a modular and maintainable RAG architecture.
- Implement semantic retrieval and context augmentation.
- Integrate LLM-based response generation.
- Establish systematic RAG evaluation using DeepEval.
- Introduce persistent application data management.
- Build a frontend and backend with clearly separated responsibilities.
- Develop a foundation for further production-oriented improvements.

---

## Future Improvements

- Hybrid retrieval with BM25 and vector search.
- Cross-encoder reranking.
- Advanced retrieval strategies.
- Self-RAG and adaptive retrieval.
- Improved conversational memory.
- Expanded evaluation datasets and regression testing.
- Application observability and performance monitoring.
- Docker-based deployment.

---

## Acknowledgements

- [DeepEval](https://github.com/confident-ai/deepeval)
- [ChromaDB](https://github.com/chroma-core/chroma)
- [Sentence Transformers](https://www.sbert.net/)
- [Groq](https://groq.com/)
- [Flask](https://flask.palletsprojects.com/)

---

**Focus:** Retrieval-Augmented Generation · LLM Evaluation · Semantic Search · Backend Engineering · AI Systems
