# AI Resume Interview Assistant

AI Resume Interview Assistant is a full-stack project that lets a user upload a PDF resume, retrieve relevant resume content with embeddings, and generate personalized interview questions from a job description using a local Ollama model.

## Features

- Upload a PDF resume from the web UI
- Split the resume into semantic chunks
- Create embeddings with `all-MiniLM-L6-v2`
- Store vectors in an in-memory FAISS index
- Ask resume-based questions through the API
- Generate personalized interview questions from a job description
- Run the full stack locally with FastAPI, React, and Ollama

## Tech Stack

- Backend: FastAPI, LangChain Community, Sentence Transformers, FAISS, Ollama
- Frontend: React, Vite, Tailwind CSS
- Model: `mistral` via Ollama by default

## Project Structure

```text
AI Resume Interview Assistant/
├── app/
│   └── main.py
├── frontend/
│   ├── package.json
│   └── src/
│       ├── App.jsx
│       └── main.jsx
├── pdfs/
├── embeddings/
├── vectorstore/
├── requirements.txt
└── README.md
```

## Prerequisites

Install these before running the project:

- Python 3.10+
- Node.js 18+ and npm
- Ollama
- Git

Then pull the local LLM:

```bash
ollama pull mistral
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/ai-resume-interview-assistant.git
cd ai-resume-interview-assistant
```

### 2. Set up the backend

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Windows PowerShell:

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Set up the frontend

```bash
cd frontend
npm install
cd ..
```

## Environment Variables

The project works without extra configuration on the default local ports. Optional variables:

Backend shell:

```bash
export OLLAMA_MODEL=mistral
```

Frontend `.env` file in `frontend/`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

## Run the Project

Start Ollama first if it is not already running:

```bash
ollama serve
```

Start the backend from the project root:

```bash
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Start the frontend in a second terminal:

```bash
cd frontend
npm run dev
```

Open:

- Frontend: `http://localhost:5173`
- Backend: `http://127.0.0.1:8000`
- API docs: `http://127.0.0.1:8000/docs`

## How to Use

1. Open the frontend in your browser.
2. Upload a PDF resume.
3. Paste a job description.
4. Click `Generate Interview Questions`.
5. Review the generated questions in the output panel.

## API Endpoints

### `POST /upload-resume/`

Uploads a PDF resume, extracts text, chunks it, and builds the in-memory FAISS index.

### `GET /ask/?query=...`

Answers a question using only the uploaded resume context.

### `POST /generate-interview-questions/`

Request body:

```json
{
  "job_description": "Paste the job description here"
}
```

Returns generated interview questions plus the retrieved resume chunks used for context.

## Notes

- Resume data is stored locally in the `pdfs/` directory.
- FAISS data is kept in memory while the backend is running.
- This project currently supports one uploaded resume per backend session.
- The frontend now reads the backend URL from `VITE_API_BASE_URL` when provided.

## Troubleshooting

If question generation fails:

- Make sure Ollama is installed
- Make sure `ollama serve` is running
- Make sure the `mistral` model is available by running `ollama list`

If resume upload fails:

- Use a text-based PDF instead of a scanned image PDF
- Check that the backend is running on port `8000`

If the frontend cannot reach the backend:

- Verify `VITE_API_BASE_URL`
- Confirm CORS is enabled on the backend
- Check that the frontend is calling the correct host and port

## GitHub Upload Checklist

Before pushing to GitHub:

1. Make sure `venv/` is not tracked.
2. Make sure `frontend/node_modules/` is not tracked.
3. Do not commit personal resumes inside `pdfs/`.
4. Update the clone URL in this README to your real GitHub repository.

Useful commands:

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/<your-username>/ai-resume-interview-assistant.git
git push -u origin main
```

## License

Add a license file if you want to make the repository public for reuse.
