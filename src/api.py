"""
api.py
FastAPI service exposing the attribute-extraction pipeline.

Run locally:
    uvicorn src.api:app --reload --port 8000

Endpoints:
    POST /extract   { "text": "<product description>" } -> structured JSON attributes
    GET  /health     liveness check
"""
import os
import sys

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

sys.path.insert(0, os.path.dirname(__file__))
from pipeline import predict

app = FastAPI(
    title="Product Attribute Extraction API",
    description="Extracts structured fashion attributes (Silhouette, Fabric, "
                 "Neckline, Sleeve, Length, Embellishment, Color, Category) "
                 "from unstructured product descriptions.",
    version="1.0.0",
)


class ExtractRequest(BaseModel):
    text: str = Field(..., min_length=3, description="Raw product description text")


class ExtractResponse(BaseModel):
    input: str
    attributes: dict
    sources: dict


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/extract", response_model=ExtractResponse)
def extract(req: ExtractRequest):
    text = req.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="text must not be empty")
    result = predict(text)
    return {"input": text, "attributes": result["attributes"], "sources": result["sources"]}