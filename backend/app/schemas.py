"""Pydantic request/response models for the API."""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, description="Malagasy theme, feeling or text")
    top_k: int = Field(8, ge=1, le=50)


class IntentRequest(BaseModel):
    text: str = Field(..., min_length=1)


class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=4000)
    voice: str = "id"
    rate: int = Field(150, ge=80, le=400)     # words per minute (espeak -s)
    pitch: int = Field(50, ge=0, le=99)       # espeak -p
    amplitude: int = Field(100, ge=0, le=200)
    gap: int = Field(0, ge=0, le=50)


class GenerateRequest(BaseModel):
    message: str = Field(..., min_length=1, description="The pastor's request, in Malagasy")
    intent: Optional[str] = Field(
        None, description="Force an intent (toriteny | fanazavana | fampaherezana); auto-detected if omitted"
    )
    top_k: int = Field(4, ge=1, le=10, description="Number of supporting verses")


class Verse(BaseModel):
    id: int
    slug: str
    book: str
    testament: str
    chapter: int
    verse: int
    ref: str
    text: str
    score: Optional[float] = None
