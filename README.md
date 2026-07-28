# AI Research & Knowledge Assistant

A full-stack AI-powered research and knowledge management application for uploading, processing, searching, analyzing, comparing, classifying, and conversationally querying PDF documents.

The system combines **Retrieval-Augmented Generation (RAG)**, semantic vector search, conversation memory, document analysis, and a custom **TensorFlow document classifier** in a modular FastAPI + React architecture.

---

## Overview

Research papers, technical documents, whitepapers, and other long-form PDFs often contain valuable information that is difficult to search and analyze efficiently.

The **AI Research & Knowledge Assistant** provides a centralized interface where users can:

- Upload and process PDF documents
- Automatically extract and chunk document content
- Generate semantic embeddings
- Store and retrieve document chunks using a vector database
- Ask questions across one or multiple documents
- Receive grounded answers with document and page citations
- Maintain conversational context across follow-up questions
- Generate multiple types of document summaries
- Compare multiple documents
- Automatically classify documents using TensorFlow
- View analytics about the knowledge base and query activity

The application is designed with modularity, traceability, error handling, logging, and extensibility in mind.

---

# Features

## Document Management

Users can upload PDF documents through the web interface or REST API.

For each document, the system tracks:

- Unique document ID
- File name
- Upload timestamp
- Number of pages
- Number of generated chunks
- Processing status
- Predicted document category

The processing lifecycle follows:

```text
PENDING → PROCESSING → COMPLETED
                     ↘ FAILED
```

Documents can also be listed and reprocessed when necessary.

---

## PDF Processing Pipeline

Uploaded PDFs pass through an automated processing pipeline:

```text
PDF Upload
    │
    ▼
Text Extraction
    │
    ▼
Text Cleaning
    │
    ▼
Page-aware Chunking
    │
    ├──────────────► TensorFlow Classification
    │
    ▼
Embedding Generation
    │
    ▼
ChromaDB Vector Index
```

Page metadata is retained so retrieved information can be traced back to its source.

---

## Semantic Search

The application generates embeddings using:

```text
sentence-transformers/all-MiniLM-L6-v2
```

Document chunks and their embeddings are stored in **ChromaDB**.

Semantic search allows users to retrieve chunks based on meaning rather than exact keyword matches.

For multi-document queries, balanced retrieval is used so that one document does not automatically occupy every retrieval position.

---

## Retrieval-Augmented Generation (RAG)

The Research Chat implements a complete RAG pipeline:

```text
User Question
      │
      ▼
Conversation History
      │
      ▼
Contextual Query Rewriting
      │
      ▼
Query Embedding
      │
      ▼
ChromaDB Retrieval
      │
      ▼
Relevant Document Chunks
      │
      ▼
Prompt Construction
      │
      ▼
Groq LLM
      │
      ▼
Grounded Answer
      │
      ▼
Source Citations
```

Answers are generated using retrieved document context instead of relying only on the language model's internal knowledge.

Responses contain source information such as:

- Document ID
- Document filename
- Page number

When sufficient evidence is unavailable, the assistant is instructed to indicate that the answer cannot be determined from the provided documents.

---

## Multi-Document Question Answering

Users can select multiple PDFs before asking a question.

The retrieval system searches across the selected documents and performs balanced semantic retrieval.

Example:

```text
Document A ─┐
            │
Document B ─┼─► Balanced Retrieval ─► RAG ─► Answer
            │
Document C ─┘
```

This enables cross-document research and analysis.

---

## Conversation Memory

The assistant maintains session-based conversation history.

Example:

```text
User:
What is Self-knowledge?

Assistant:
Self-knowledge refers to...

User:
What are its limitations?
```

The system can understand that **"its"** refers to the concept discussed in the previous turn.

Conversation messages are persisted using SQLite.

### Contextual Query Rewriting

Conversation memory alone is insufficient for semantic retrieval because a query such as:

```text
What are its limitations?
```

contains little retrieval context.

Therefore, the system rewrites contextual questions into standalone retrieval queries before searching the vector database.

```text
Conversation History
        +
Current Question
        │
        ▼
Query Rewriter
        │
        ▼
Standalone Retrieval Query
        │
        ▼
Semantic Search
```

This improves follow-up question retrieval quality.

---

# Document Summarization

The system supports LLM-powered document summarization.

Supported summary types include:

- Executive Summary
- Technical Summary
- Bullet Point Summary
- Key Takeaways

Long documents are processed in manageable sections to avoid exceeding LLM token limits.

---

# Document Comparison

Two or more documents can be compared using the analysis interface.

The comparison feature can identify:

- Similarities
- Differences
- Methodological differences
- Advantages and disadvantages
- Conclusions
- Implementation approaches

The generated comparison is grounded in content extracted from the selected documents.

---

# TensorFlow Document Classification

A custom TensorFlow text classification pipeline automatically assigns uploaded documents to predefined categories.

Example categories may include:

- Artificial Intelligence
- Machine Learning
- Natural Language Processing
- Computer Vision
- Robotics
- Cyber Security
- Cloud Computing

The ML pipeline includes:

```text
Dataset
   │
   ▼
Text Preprocessing
   │
   ▼
Feature Engineering
   │
   ▼
TensorFlow Model Training
   │
   ▼
Model Evaluation
   │
   ▼
Model Persistence
   │
   ▼
Prediction API
```

The trained model is persisted and loaded for inference without retraining on every application startup.

Classification returns:

```json
{
  "category": "Artificial Intelligence",
  "confidence": 0.82
}
```

The exact prediction depends on the trained dataset and model.

---

# Analytics

The application provides analytics for monitoring the knowledge base.

The dashboard displays:

- Total uploaded documents
- Total processed chunks
- Total embeddings
- Category distribution
- Total questions answered
- Most queried documents

Query activity is recorded using unique query identifiers so multi-document questions are counted correctly as individual questions.

---

# System Architecture

```text
                         ┌──────────────────────────┐
                         │      React Frontend      │
                         │                          │
                         │ Dashboard                │
                         │ Documents                │
                         │ Research Chat             │
                         │ Document Analysis         │
                         └────────────┬─────────────┘
                                      │
                                      │ REST API
                                      ▼
                         ┌──────────────────────────┐
                         │       FastAPI API        │
                         └────────────┬─────────────┘
                                      │
              ┌───────────────────────┼───────────────────────┐
              │                       │                       │
              ▼                       ▼                       ▼
     ┌────────────────┐     ┌─────────────────┐     ┌─────────────────┐
     │ PDF Processing │     │   RAG Engine    │     │ Analysis Engine │
     │                │     │                 │     │                 │
     │ Extraction     │     │ Query Rewrite   │     │ Summarization   │
     │ Cleaning       │     │ Retrieval       │     │ Comparison      │
     │ Chunking       │     │ Prompting       │     │ Classification  │
     └───────┬────────┘     └────────┬────────┘     └────────┬────────┘
             │                       │                       │
             ▼                       ▼                       ▼
     ┌────────────────┐     ┌─────────────────┐     ┌─────────────────┐
     │ Sentence       │     │    Groq LLM     │     │   TensorFlow    │
     │ Transformers   │     │                 │     │   Classifier    │
     └───────┬────────┘     └─────────────────┘     └─────────────────┘
             │
             ▼
     ┌────────────────┐
     │    ChromaDB    │
     │ Vector Storage │
     └────────────────┘

                    ┌──────────────────────┐
                    │        SQLite        │
                    │                      │
                    │ Document Metadata    │
                    │ Conversation Memory  │
                    │ Query Analytics      │
                    └──────────────────────┘
```

---

# Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React |
| Frontend Build Tool | Vite |
| Styling | Tailwind CSS |
| HTTP Client | Axios |
| Backend | FastAPI |
| Language | Python |
| ORM | SQLAlchemy |
| Database | SQLite |
| PDF Processing | PyMuPDF |
| Embeddings | Sentence Transformers |
| Embedding Model | `all-MiniLM-L6-v2` |
| Vector Database | ChromaDB |
| LLM | Groq |
| Machine Learning | TensorFlow / Keras |
| API Documentation | Swagger / OpenAPI |
| Logging | Python Logging |
| Version Control | Git / GitHub |

---

# Project Structure

```text
ai-research-assistant/
│
├── analytics/
│
├── config/
│
├── data/
│
├── database/
│   ├── database.py
│   └── models.py
│
├── document_processing/
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── hooks/
│   │   └── utils/
│   ├── package.json
│   └── vite.config.js
│
├── ml/
│   ├── predictor.py
│   └── ...
│
├── models/
│   ├── tf_classifier.keras
│   └── labels.json
│
├── rag/
│   ├── qa.py
│   ├── prompts.py
│   ├── query_rewriter.py
│   └── ...
│
├── routes/
│   ├── document_routes.py
│   ├── search_routes.py
│   ├── chat_routes.py
│   ├── analysis_routes.py
│   └── analytics_routes.py
│
├── schemas/
│
├── services/
│   ├── memory_service.py
│   └── analytics_service.py
│
├── tests/
│
├── utils/
│   └── logger.py
│
├── vector_store/
│   └── manager.py
│
├── .env.example
├── .gitignore
├── main.py
├── requirements.txt
└── README.md
```

---

# Installation & Setup

## Prerequisites

Install:

- Python 3.10+
- Node.js and npm
- Git

A Groq API key is required for LLM-powered functionality.

---

## 1. Clone the Repository

```bash
git clone https://github.com/iamsriman/ai-research-assistant.git
cd ai-research-assistant
```

---

## 2. Create Python Virtual Environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 3. Install Backend Dependencies

```bash
pip install -r requirements.txt
```

The first execution of the embedding pipeline may download the Sentence Transformers model.

---

## 4. Configure Environment Variables

Copy:

```text
.env.example
```

to:

```text
.env
```

Configure:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Never commit the real `.env` file or API credentials to Git.

---

## 5. Start the Backend

From the repository root:

```bash
uvicorn main:app --reload
```

Backend:

```text
http://127.0.0.1:8000
```

Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

Health endpoint:

```text
http://127.0.0.1:8000/health
```

---

## 6. Install Frontend Dependencies

Open another terminal:

```bash
cd frontend
npm install
```

Create the frontend environment configuration if required:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

---

## 7. Start the Frontend

```bash
npm run dev
```

The Vite development server normally runs at:

```text
http://localhost:5173
```

Keep both the FastAPI backend and React frontend running.

---

# API Documentation

Interactive API documentation is automatically available through Swagger:

```text
http://127.0.0.1:8000/docs
```

Major API groups include:

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Application health check |
| `POST` | `/documents/upload` | Upload and process PDF |
| `GET` | `/documents` | List uploaded documents |
| `POST` | `/chat/ask` | Ask RAG question |
| `GET` | `/chat/history/{session_id}` | Retrieve conversation history |
| `DELETE` | `/chat/history/{session_id}` | Clear conversation history |
| `POST` | `/analysis/summarize` | Generate document summary |
| `POST` | `/analysis/compare` | Compare documents |
| `POST` | `/analysis/classify` | Run TensorFlow classification |
| `GET` | `/analytics/overview` | Retrieve knowledge-base analytics |

Additional search/debug/reprocessing endpoints are documented through Swagger.

---

# Example RAG Request

```json
{
  "session_id": "research-session-1",
  "question": "What are the main findings of this paper?",
  "document_ids": [
    "document-uuid"
  ],
  "top_k": 8
}
```

Example response structure:

```json
{
  "session_id": "research-session-1",
  "question": "What are the main findings of this paper?",
  "answer": "The paper finds that...",
  "sources": [
    {
      "document_id": "document-uuid",
      "document": "research-paper.pdf",
      "page_number": 4
    }
  ]
}
```

---

# Example Conversation Memory

First request:

```json
{
  "session_id": "research-session-1",
  "question": "What is Self-knowledge?",
  "document_ids": ["document-uuid"],
  "top_k": 8
}
```

Follow-up:

```json
{
  "session_id": "research-session-1",
  "question": "What are its limitations?",
  "document_ids": ["document-uuid"],
  "top_k": 8
}
```

The query rewriting layer uses the conversation history to resolve the reference before semantic retrieval.

---

# Search Strategy

## Semantic Search

Semantic search is the primary retrieval mechanism.

It is appropriate when:

- The user's wording differs from the document
- Conceptual similarity is more important than exact words
- Natural-language research questions are being asked

Embeddings capture semantic relationships between the query and document chunks.

## Keyword Search

Keyword search is useful when searching for:

- Exact terminology
- Identifiers
- Names
- Specific technical phrases

## Hybrid Search

Hybrid retrieval combining keyword and semantic ranking is a potential enhancement. The current core RAG workflow primarily relies on semantic vector retrieval.

---

# Data Storage

The application separates structured metadata from vector data.

### SQLite

Stores:

- Document metadata
- Processing information
- Document categories
- Conversation messages
- Query analytics

### ChromaDB

Stores:

- Document chunks
- Vector embeddings
- Document IDs
- Page metadata
- Chunk metadata

This separation allows relational operations to remain in SQL while similarity retrieval is handled by the vector database.

---

# Logging & Error Handling

The backend implements structured application logging.

Logs are written to:

```text
logs/app.log
```

Important operations such as document processing and RAG question answering are logged.

The API also handles common failure scenarios including:

- Unsupported file types
- Missing documents
- Empty document text
- Failed PDF processing
- Vector indexing failures
- LLM API failures
- Invalid analysis requests
- Database failures

Documents that fail during processing can be marked with:

```text
FAILED
```

---

# Design Decisions

### FastAPI

FastAPI was selected because it provides:

- High-performance Python APIs
- Pydantic validation
- Dependency injection
- Automatic OpenAPI documentation
- Native support for asynchronous endpoints

### ChromaDB

ChromaDB provides lightweight persistent vector storage suitable for local development and semantic document retrieval.

### Sentence Transformers

`all-MiniLM-L6-v2` provides a useful balance between semantic quality, model size, and CPU inference speed.

Embeddings are normalized and cosine similarity is used for retrieval.

### Groq

Groq is used for low-latency LLM inference for RAG answers, summarization, comparison, and contextual query rewriting.

### TensorFlow

The assignment requires a custom TensorFlow classification pipeline rather than using an LLM as the document classifier.

The trained model is persisted and reused for prediction.

### SQLite

SQLite keeps local setup simple while still providing persistent relational storage through SQLAlchemy.

The database layer can later be migrated to PostgreSQL for larger deployments.

### Balanced Multi-Document Retrieval

Searching several documents globally can cause one document to dominate the top-k results.

The system therefore retrieves candidates from selected documents and ranks the combined results by semantic similarity.

### Contextual Query Rewriting

Conversation history is used to resolve ambiguous follow-up references before vector retrieval.

This improves retrieval for questions containing pronouns such as:

```text
it
its
they
their
this paper
that document
```

---

# Assumptions

The current implementation assumes:

- Uploaded documents are PDF files containing extractable text.
- Users provide a valid Groq API key.
- The application is primarily run locally for development/demo purposes.
- The embedding model can be downloaded on first use.
- The TensorFlow model has already been trained before production inference.
- Semantic search is sufficient for the primary RAG workflow.
- SQLite and local ChromaDB persistence are sufficient for the expected demonstration workload.

---

# Limitations

Current limitations include:

- Scanned PDFs without an OCR text layer may not be processed accurately.
- The TensorFlow classifier is limited by the size and quality of its training dataset.
- Classification confidence should not be interpreted as guaranteed correctness.
- Semantic retrieval may occasionally retrieve conceptually similar but irrelevant chunks.
- LLM responses depend on the quality of retrieved context.
- Very large documents require controlled summarization to stay within model/token limits.
- SQLite is not ideal for high-concurrency production deployments.
- ChromaDB is currently configured for local persistence.
- Authentication and multi-user access control are not part of the current core implementation.
- Hybrid BM25 + vector retrieval and reranking are not currently part of the core retrieval pipeline.
- Streaming LLM responses are not implemented.
- OCR and multimodal document understanding are not implemented.

---

# Future Improvements

Potential improvements include:

- PostgreSQL migration
- Authentication and authorization
- Multi-user workspaces
- OCR support for scanned PDFs
- Word, TXT, HTML and other document formats
- Hybrid BM25 + semantic retrieval
- Cross-encoder reranking
- Streaming LLM responses
- Improved TensorFlow training dataset
- Advanced RAG evaluation
- Redis caching
- Background processing queues
- Dockerization
- CI/CD pipeline
- Cloud deployment
- Automated unit and integration testing
- Advanced observability and monitoring
- Multi-modal document understanding for images and tables

---

# Security

Sensitive credentials are stored using environment variables.

The repository includes:

```text
.env.example
```

but the real:

```text
.env
```

is excluded using `.gitignore`.

API keys must never be committed to source control.

---

# Screenshots

Add final application screenshots to:

```text
docs/screenshots/
```

Recommended screenshots:

```text
docs/screenshots/
├── dashboard.png
├── documents.png
├── research-chat.png
├── sources.png
├── summarization.png
├── comparison.png
└── classification.png
```

Then they can be displayed here:

```markdown
![Dashboard](docs/screenshots/dashboard.png)

![Research Chat](docs/screenshots/research-chat.png)

![Document Analysis](docs/screenshots/summarization.png)
```

---

# Testing the Application

A complete manual validation should verify:

- PDF upload succeeds
- Page-aware text extraction works
- Chunks are indexed in ChromaDB
- Semantic search retrieves relevant chunks
- Single-document RAG produces grounded answers
- Multi-document retrieval selects relevant context
- Source filenames and page numbers are returned
- Follow-up questions use conversation context
- Summarization works
- Document comparison works
- TensorFlow classification works
- Analytics update after new questions
- Frontend communicates correctly with FastAPI
- Swagger exposes all REST endpoints

---

# Assignment Requirements Coverage

| Requirement | Implementation |
|---|---|
| Document Upload | ✅ |
| PDF Text Extraction | ✅ |
| Chunking | ✅ |
| Metadata Tracking | ✅ |
| Embeddings | ✅ |
| Vector Database | ✅ ChromaDB |
| Semantic Search | ✅ |
| Multi-document RAG | ✅ |
| Source Citations | ✅ |
| Document Comparison | ✅ |
| Document Summarization | ✅ |
| TensorFlow Classification | ✅ |
| Model Persistence | ✅ |
| Prediction API | ✅ |
| Automatic Classification | ✅ |
| Conversation Memory | ✅ |
| Follow-up Context Resolution | ✅ |
| Analytics | ✅ |
| Logging | ✅ |
| Error Handling | ✅ |
| Environment Configuration | ✅ |
| Swagger Documentation | ✅ |
| React Frontend | ✅ |

---

# Repository Deliverables

The repository contains the core deliverables required for the project:

- Complete source code
- FastAPI backend
- React frontend
- RAG implementation
- TensorFlow classification pipeline
- Trained TensorFlow model
- Vector search implementation
- Conversation memory
- Analytics
- Environment configuration example
- Swagger/OpenAPI documentation
- README documentation

Sample documents and application screenshots should also be included in the final submission repository.

---

# Author

**P. Mohan Laxmi Srimannarayana**

AI / Machine Learning & Generative AI Developer

GitHub: `iamsriman`

---

# License

This project was developed as a technical assignment and educational demonstration.

Unless a separate license file is added, all rights remain with the project author.