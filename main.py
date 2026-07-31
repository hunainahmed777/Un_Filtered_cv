"""
Unfiltered CV - backend
Day 1-2: PDF upload + text extraction
Day 3-4: Gemini-powered roast engine
"""

import os
import re
import io
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import pdfplumber

from roast_engine import generate_roast

load_dotenv()

app = FastAPI(
    title="Unfiltered CV API",
    description="The brutally honest resume roast engine.",
    version="0.2.0",
)

# CORS - allow the frontend to call this during dev.
# allow_origins=["*"] is fine for local testing (including opening index.html
# directly as a file, which sends no real origin). Lock this down to your
# actual deployed frontend URL before going live.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def serve_frontend():
    return FileResponse("index.html")

MAX_FILE_SIZE_MB = 5


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Pulls raw text out of a PDF resume.
    Resumes are often multi-column / oddly formatted, so we join
    page text with double newlines to preserve some structure,
    and collapse excess whitespace afterwards.
    """
    text_chunks = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        if len(pdf.pages) == 0:
            raise ValueError("PDF has no pages")
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            text_chunks.append(page_text)

    full_text = "\n\n".join(text_chunks)
    full_text = re.sub(r"\n{3,}", "\n\n", full_text)
    full_text = "\n".join(line.rstrip() for line in full_text.split("\n"))
    return full_text.strip()


@app.post("/upload")
async def upload_resume(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    file_bytes = await file.read()
    size_mb = len(file_bytes) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise HTTPException(
            status_code=400,
            detail=f"File too large ({size_mb:.1f}MB). Max is {MAX_FILE_SIZE_MB}MB.",
        )

    try:
        text = extract_text_from_pdf(file_bytes)
    except Exception as e:
        raise HTTPException(
            status_code=422,
            detail=f"Couldn't read this PDF. It may be scanned/image-based. ({str(e)})",
        )

    if len(text) < 50:
        raise HTTPException(
            status_code=422,
            detail="Barely any text found. This might be a scanned/image PDF, which isn't supported yet.",
        )

    word_count = len(text.split())

    return {
        "filename": file.filename,
        "word_count": word_count,
        "text_preview": text[:300],
        "full_text": text,
    }


@app.post("/roast")
async def roast_resume(file: UploadFile = File(...)):
    """
    Full pipeline endpoint for Unfiltered CV: upload a PDF, extract the text,
    and get back a structured, scored roast straight from Gemini.
    """
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    file_bytes = await file.read()
    size_mb = len(file_bytes) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise HTTPException(
            status_code=400,
            detail=f"File too large ({size_mb:.1f}MB). Max is {MAX_FILE_SIZE_MB}MB.",
        )

    try:
        text = extract_text_from_pdf(file_bytes)
    except Exception as e:
        raise HTTPException(
            status_code=422,
            detail=f"Couldn't read this PDF. It may be scanned/image-based. ({str(e)})",
        )

    if len(text) < 50:
        raise HTTPException(
            status_code=422,
            detail="Barely any text found. This might be a scanned/image PDF, which isn't supported yet.",
        )

    try:
        roast_result = generate_roast(text)
    except Exception as e:
        raise HTTPException(
            status_code=502,
            detail=f"Roast generation failed: {type(e).__name__}: {str(e)}",
        )

    return {
        "filename": file.filename,
        "brand": "Unfiltered CV",
        "roast": roast_result,
    }


@app.get("/health")
def health():
    return {"status": "ok", "brand": "Unfiltered CV"}