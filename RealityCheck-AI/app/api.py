from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pathlib import Path
import tempfile

from app.engine import analyze_claim
from app.pdf_extractor import extract_pdf_text
from app.claim_extractor import extract_claims


app = FastAPI(
    title="RealityCheck AI",
    description="Evidence-based claim analysis API",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


class ClaimRequest(BaseModel):
    claim: str
    evidence: str
class DocumentTextRequest(BaseModel):
    text: str


@app.get("/")
def home():

    return {
        "message": "RealityCheck AI API is running!"
    }


@app.post("/analyze")
def analyze(request: ClaimRequest):
    result = analyze_claim(
        request.claim,
        request.evidence
    )

    return result


@app.post("/extract-pdf")
async def extract_pdf(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No file was provided."
        )

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    file_bytes = await file.read()

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="The uploaded PDF is empty."
        )

    temporary_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".pdf"
        ) as temp_file:
            temp_file.write(file_bytes)
            temporary_path = temp_file.name

        text = extract_pdf_text(temporary_path)

        if not text.strip():
            raise HTTPException(
                status_code=400,
                detail="No readable text was found in the PDF."
            )

        return {
            "filename": file.filename,
            "characters": len(text),
            "text": text
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"PDF extraction failed: {error}"
        ) from error

    finally:
        if temporary_path:
            path = Path(temporary_path)

            try:
                path.unlink(missing_ok=True)
            except OSError:
                pass
@app.post("/extract-claims")
async def extract_claims_from_text(
    request: DocumentTextRequest
):
    document_text = request.text

    if not document_text.strip():
        raise HTTPException(
            status_code=400,
            detail="No document text was provided."
        )

    try:
        claims = extract_claims(document_text)

        return {
            "claims": claims,
            "count": len(claims)
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Claim extraction failed: {error}"
        ) from error
@app.post("/analyze-document")
async def analyze_document(
    request: DocumentTextRequest
):
    document_text = request.text

    if not document_text.strip():
        raise HTTPException(
            status_code=400,
            detail="No document text was provided."
        )

    try:
        claims = extract_claims(document_text)

        if not claims:
            return {
                "claims": [],
                "count": 0,
                "message": "No testable claims were found."
            }

        results = []

        for claim in claims:
            try:
                analysis = analyze_claim(
                    claim,
                    document_text
                )

                results.append({
                    "claim": claim,
                    "status": analysis["validation"]["status"],
                    "support": analysis[
                        "evidence_analysis"
                    ]["claim_support"],
                    "validation": analysis["validation"],
                    "evidence_analysis": analysis[
                        "evidence_analysis"
                    ]
                })

            except Exception as error:
                results.append({
                    "claim": claim,
                    "status": "uncertain",
                    "support": "not_enough_evidence",
                    "error": str(error)
                })

        return {
            "claims": results,
            "count": len(results)
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Document analysis failed: {error}"
        ) from error