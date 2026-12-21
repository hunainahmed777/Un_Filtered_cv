# Unfiltered CV

A resume feedback prototype that turns PDF resumes into direct, humorous AI-generated critiques. It combines a FastAPI backend, PDF text extraction and a browser interface.

## What it does

- Accepts PDF resumes up to 5 MB and extracts text with pdfplumber.
- Sends extracted text to a Groq-hosted language model for structured feedback.
- Displays feedback and scores through the browser interface.
- Exposes upload, analysis and health endpoints.

## Run locally

```bash
git clone https://github.com/hunainahmed777/Un_Filtered_cv.git
cd Un_Filtered_cv
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a local `.env` file containing `GROQ_API_KEY=your_key_here`. Keep the real key out of Git.

```bash
uvicorn main:app --reload
```

Open http://127.0.0.1:8000 for the interface or http://127.0.0.1:8000/docs for API documentation. On Windows, activate the virtual environment with `.venv\Scripts\Activate.ps1`.

## Project structure

| File | Purpose |
| --- | --- |
| `main.py` | FastAPI routes, upload validation and PDF extraction |
| `roast_engine.py` | Groq integration and feedback prompt |
| `index.html` | Browser interface |
| `requirements.txt` | Python dependencies |

## Limitations and privacy

This is a development prototype, not an ATS or a validated hiring assessment. Scanned PDFs may require OCR, which is not included. Resume text is sent to an external AI provider; use test documents or documents you have permission to process. Restrict CORS and introduce appropriate access controls before deploying publicly.
