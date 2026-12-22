# DocuMind AI

**An AI-powered document intelligence system that allows users to upload documents, ask questions, and receive answers based on their document contents.**

## About the Project

DocuMind AI is a Python-based application that uses Retrieval-Augmented Generation (RAG) to make information retrieval from documents easier.

Users can upload documents, and the system extracts, processes, and stores their content. When a question is submitted, relevant information is retrieved and passed to an AI model to generate a contextual answer.

## Features

- Upload PDF, DOCX, XLSX, TXT, and Markdown files.
- Extract text from uploaded documents.
- Split documents into smaller text chunks.
- Generate text embeddings.
- Store and retrieve embeddings using ChromaDB.
- Ask questions about uploaded documents.
- Generate AI-powered answers using Groq.
- View uploaded documents and their sources.
- Delete uploaded documents.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| FastAPI | Backend API |
| Streamlit | Frontend interface |
| Groq AI | Answer generation |
| ChromaDB | Vector database |
| Sentence Transformers | Text embeddings |
| PyPDF | PDF extraction |
| python-docx | Word document extraction |
| openpyxl | Excel document extraction |
| uv | Dependency management |

## How It Works

1. Users upload documents.
2. The system extracts text from the files.
3. Extracted text is divided into smaller chunks.
4. Sentence Transformers converts chunks into embeddings.
5. ChromaDB stores the chunks and embeddings.
6. Users submit questions.
7. The system retrieves relevant document content.
8. Groq AI generates answers using the retrieved information.

## Project Structure

```text
documind-ai/
├── app/
│   ├── api/
│   ├── core/
│   ├── services/
│   └── main.py
├── frontend/
│   └── streamlit_app.py
├── tests/
├── uploads/
├── vector_db/
├── .streamlit/
├── .env.example
├── .gitignore
├── pyproject.toml
├── uv.lock
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd documind-ai
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file using `.env.example` as a reference.

Add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key
APP_NAME=DocuMind AI
DEBUG=True
```

Never upload your actual API key to GitHub.

### 4. Start the FastAPI backend

```bash
uv run uvicorn app.main:app --reload
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Start the Streamlit frontend

Open another terminal and run:

```bash
uv run streamlit run frontend/streamlit_app.py
```

Frontend:

```text
http://localhost:8501
```

## Running Tests

Run the test suite using:

```bash
uv run pytest -v
```

## Current Development Status

- Backend API implemented.
- Document processing implemented.
- Text chunking implemented.
- Embedding generation implemented.
- ChromaDB integration implemented.
- Groq AI integration implemented.
- Streamlit frontend integrated.
- Automated tests passing.

## Future Improvements

- Improve document preview.
- Support additional document formats.
- Add user authentication.
- Improve document management.
- Deploy the application online.

## Author

**Jerry Opoku Nyantakyi**

Built as part of my AI Engineering learning journey.

Learning by building, one step at a time.