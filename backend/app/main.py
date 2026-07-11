# backend/app/main.py
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from app.ml_engine import add_document_to_db, query_semantic_search

# initialize fastapi
app = FastAPI(title="Contexto API", version="1.0")

# configure cors
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

# will change ["*"] to my specific frontend url
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# define a schema for the search request body
class SearchRequest(BaseModel):
    query: str
    max_results: int = 3

@app.get("/")

def read_root():
    """Health check endpoint to ensure the server is up and running."""
    return {"status": "online", "message": "Contexto Backend is running smoothly!"}

@app.post("/upload")

async def upload_file(file: UploadFile = File(...)):

    # ensure we only accept text files for now
    if not file.filename.endswith(('.txt', '.md')):
        raise HTTPException(status_code=400, detail="Only .txt and .md files are supported.")
        
    try:
        # read the binary data from the file upload and decode it to a string
        contents = await file.read()
        text_content = contents.decode("utf-8")
        
        # trigger the ml pipeline
        num_chunks = add_document_to_db(file.filename, text_content)
        
        return {
            "message": "File processed successfully",
            "filename": file.filename,
            "chunks_created": num_chunks
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@app.post("/search")

def search_context(payload: SearchRequest):
    if not payload.query.strip():
        raise HTTPException(status_code=400, detail="Search query cannot be empty.")
        
    try:
        results = query_semantic_search(payload.query, max_results=payload.max_results)
        return {"query": payload.query, "results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search execution failed: {str(e)}")