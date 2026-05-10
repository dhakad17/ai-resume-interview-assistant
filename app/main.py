from fastapi import FastAPI, UploadFile, File
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
import numpy as np
import faiss
import ollama
import shutil
import os

app = FastAPI()
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")

# Global variables
chunks = []
index = None

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


# -----------------------------------
# Upload Resume
# -----------------------------------

@app.post("/upload-resume/")
async def upload_resume(file: UploadFile = File(...)):

    global chunks
    global index

    # Save uploaded PDF
    os.makedirs("pdfs", exist_ok=True)
    pdf_path = f"pdfs/{file.filename}"

    with open(pdf_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Load PDF
    loader = PyPDFLoader(pdf_path)

    documents = loader.load()

    # Combine text
    text = ""

    for doc in documents:
        text += doc.page_content

    # Chunking
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )

    chunks = splitter.split_text(text)

    # Generate embeddings
    embeddings = model.encode(chunks)

    embedding_matrix = np.array(embeddings).astype("float32")

    # Create FAISS index
    dimension = embedding_matrix.shape[1]

    index = faiss.IndexFlatL2(dimension)

    index.add(embedding_matrix)

    return {
        "message": "Resume uploaded successfully",
        "total_chunks": len(chunks)
    }


# -----------------------------------
# Ask Questions
# -----------------------------------

@app.get("/ask/")
async def ask_question(query: str):

    global chunks
    global index

    if index is None:
        return {"error": "Please upload a resume first"}

    # Query embedding
    query_embedding = model.encode([query])

    query_vector = np.array(query_embedding).astype("float32")

    # Retrieval
    k = 4

    distances, indices = index.search(query_vector, k)

    retrieved_chunks = []

    for i in indices[0]:
        retrieved_chunks.append(chunks[i])

    context = "\n".join(retrieved_chunks)

    # Prompt
    prompt = f"""
    Answer the question using ONLY the resume context below.

    Resume Context:
    {context}

    Question:
    {query}
    """

    # Ask local LLM
    response = ollama.chat(
        model=OLLAMA_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return {
        "question": query,
        "answer": response["message"]["content"],
        "retrieved_chunks": retrieved_chunks
    }

from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
# -----------------------------------
# Request Model
# -----------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class JDRequest(BaseModel):
    job_description: str


# -----------------------------------
# Generate Interview Questions
# -----------------------------------

@app.post("/generate-interview-questions/")
async def generate_questions(request: JDRequest):

    global chunks
    global index

    if index is None:
        return {"error": "Please upload resume first"}

    # -----------------------------------
    # STEP 1: Convert JD into embedding
    # -----------------------------------

    query_embedding = model.encode([request.job_description])

    query_vector = np.array(query_embedding).astype("float32")

    # -----------------------------------
    # STEP 2: Retrieve relevant resume chunks
    # -----------------------------------

    k = 5

    distances, indices = index.search(query_vector, k)

    retrieved_chunks = []

    for i in indices[0]:
        retrieved_chunks.append(chunks[i])

    context = "\n".join(retrieved_chunks)

    # -----------------------------------
    # STEP 3: Prompt Engineering
    # -----------------------------------

    prompt = f"""
    You are an experienced technical interviewer.

    Below is the candidate resume context and job description.

    Resume Context:
    {context}

    Job Description:
    {request.job_description}

    Generate:
    1. Technical interview questions
    2. Project-based questions
    3. System design questions if applicable
    4. Behavioral questions

    Questions should be personalized to the candidate profile.
    """

    # -----------------------------------
    # STEP 4: Ask LLM
    # -----------------------------------

    response = ollama.chat(
        model=OLLAMA_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    # -----------------------------------
    # STEP 5: Return response
    # -----------------------------------
    print("LLM Response:", response["message"]["content"])
    return {
        "retrieved_resume_chunks": retrieved_chunks,
        "generated_questions": response["message"]["content"]
    }
