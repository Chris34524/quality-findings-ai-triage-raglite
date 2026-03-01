from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class FindingIn(BaseModel):
    vin: str = Field(..., min_length=11, max_length=25)
    description: str = Field(..., min_length=5, max_length=2000)
    severity: str = Field(..., pattern="^[ABC]$")  # A/B/C
    station: Optional[str] = None
    evidence_url: Optional[str] = None
    reporter: Optional[str] = None

class SimilarFinding(BaseModel):
    id: int
    vin: str
    severity: str
    description: str
    station: Optional[str] = None
    score: float

class AITriageOut(BaseModel):
    normalized_summary: str
    category: str
    subcategory: str
    severity_suggested: str
    recommended_actions: List[str]
    guardrails_notes: str

class FindingOut(BaseModel):
    id: int
    vin: str
    severity: str
    description: str
    station: Optional[str] = None
    evidence_url: Optional[str] = None
    ai: Optional[AITriageOut] = None
    similar: List[SimilarFinding] = []
    raw_ai: Optional[Dict[str, Any]] = None