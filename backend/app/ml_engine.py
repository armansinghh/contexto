import chromadb
from chromadb.utils import embedding_functions
import os

# db files location
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../contexto_db"))

# create a persistent client to store the database
chroma_client = chromadb.PersistentClient(path=DB_PATH)

# loading model
embedding_model = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

# create/fetch our collection
collection = chroma_client.get_or_create_collection(
    name="contexto_collection",
    embedding_function=embedding_model
)

def add_document_to_db(filename: str, raw_text: str):

    from app.utils import chunk_text

    chunks = chunk_text(raw_text)

    documents = []
    ids = []
    metadatas = []

    for idx, chunk in enumerate(chunks):
        documents.append(chunk["text"])
        ids.append(f"{filename}_chunk_{idx}")
        metadatas.append({
            "source": filename,
            "chunk_index": idx,
            "start_sentence": chunk["start_sentence"],
            "end_sentence": chunk["end_sentence"],
            "start_char": chunk["start_char"],
            "end_char": chunk["end_char"],
        })

    collection.add(
        documents=documents,
        ids=ids,
        metadatas=metadatas
    )
    return len(chunks)

def query_semantic_search(user_query: str, max_results: int = 3):
    results = collection.query(
        query_texts=[user_query],
        n_results=max_results
    )
    formatted_results = []
    if results['documents']:
        for idx in range(len(results['documents'][0])):
            formatted_results.append({
                "document": results['documents'][0][idx],
                "metadata": results['metadatas'][0][idx]
            })
    return formatted_results