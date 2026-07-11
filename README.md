# Contexto

Contexto is a semantic search platform engineered to parse, index, and query text files using contextual, high dimensional machine learning vectors instead of traditional string matching keywords. 

Built as a lightweight monorepo architecture, it pairs a fast **Next.js** frontend dashboard with a high performance **Python FastAPI** microservice running an open source machine learning pipeline completely offline and locally.

---

## key implementations

Rather than relying on generic third party API wrappers, Contexto implements custom data manipulation pipelines designed to address classic information retrieval limits:

* **Heuristic Sentence Boundary Chunking:** Avoids naive token-based character slicing that crops sentences mid-word. The ingestion engine processes raw text using retrospective pointer scanning, cutting documents strictly at sentence terminations (`.`, `!`, `?`) to preserve semantic integrity.
* **Two Tiered Micro Reranking Engine:** Solves the context vs precision trade off. ChromaDB handles the initial macro retrieval of paragraph blocks. The Python microservice then atomizes the retrieved block into sentences on the fly, calculates individual cosine similarities using `NumPy`, and isolates the singular sentence containing the answer for UI-based highlighting.
* **Local Embedding Architecture:** Hosts the open source `all-MiniLM-L6-v2` model locally on device. Eliminates network latency, cuts out external API dependencies, and guarantees total data privacy for user files.

---

## tech stack

### overview
* **Frontend:** Next.js, Tailwind CSS, TypeScript
* **Backend:** Python 3.11+, FastAPI, Uvicorn ASGI Server
* **Vector Database:** ChromaDB (Embedded local persistence)
* **ML Engine:** Sentence-Transformers (`all-MiniLM-L6-v2`)

---

## repo structure

```text
contexto/
├── backend/               # Python FastAPI & ML Microservice
│   ├── app/
│   │   ├── main.py        # API routing & CORS config
│   │   ├── ml_engine.py   # vector DB indexing & reranking logic
│   │   └── utils.py       # parsing algorithms
│   └── requirements.txt   # backend dep.
│
└── frontend/              # Next.js Web App UI

```

---

## local dev setup

### 1. Backend

Navigate to the backend directory, initialize a virtual environment, and boot up the API server:

```bash
cd backend
python -m venv venv

# Activate on Windows:
venv\Scripts\activate
# Activate on macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload

```

*The local API interactive documentation will boot up automatically at `http://127.0.0.1:8000/docs`.*

### 2. Frontend

In a separate terminal shell, navigate to the frontend directory and run the development environment:

```bash
cd frontend
npm install
npm run dev

```

*Open `http://localhost:3000` to view the UI dashboard.*

---