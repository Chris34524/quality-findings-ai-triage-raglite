import os
import logging
from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv

from .schemas import FindingIn, FindingOut, SimilarFinding, AITriageOut
from .store_sql import make_session, save_finding, update_ai, get_finding
from .store_vec import VectorStore
from .llm_client import LLMClient
from .rag import run_rag_triage

load_dotenv()

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("triage")

app = FastAPI(title="Quality Findings AI Triage (RAG-lite)")

DB_URL = os.getenv("DB_URL", "sqlite:///./findings.db")
CHROMA_DIR = os.getenv("CHROMA_DIR", "./chroma_store")
EMBED_MODEL = os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
TOP_K = int(os.getenv("TOP_K", "3"))

SessionLocal = make_session(DB_URL)
vec = VectorStore(CHROMA_DIR, EMBED_MODEL)
llm = LLMClient()

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.get("/api/findings/similar")
def similar(text: str, top_k: int = TOP_K):
    sims = vec.similar(text, top_k=top_k)
    out = []
    for _id, score, meta, doc in sims:
        out.append({
            "id": int(_id),
            "score": round(score, 4),
            "vin": meta.get("vin", ""),
            "severity": meta.get("severity", ""),
            "station": meta.get("station"),
            "description": doc,
        })
    return {"results": out}

@app.post("/api/findings", response_model=FindingOut)
def create_finding(payload: FindingIn):
    # 1) persist
    try:
        finding_id = save_finding(SessionLocal, payload.model_dump())
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"db_error: {str(e)}")

    # 2) index vector
    text = payload.description.strip()
    vec.upsert_finding(
        finding_id=finding_id,
        text=text,
        metadata={
            "vin": payload.vin,
            "severity": payload.severity,
            "station": payload.station,
        }
    )

    # 3) retrieve similar for RAG-lite
    sims_raw = vec.similar(text, top_k=TOP_K + 1)
    sims = []
    for _id, score, meta, doc in sims_raw:
        if int(_id) == finding_id:
            continue
        sims.append({
            "id": int(_id),
            "score": float(score),
            "vin": meta.get("vin", ""),
            "severity": meta.get("severity", ""),
            "station": meta.get("station"),
            "description": doc,
        })
        if len(sims) >= TOP_K:
            break

    # 4) LLM triage with retrieved context
    ai = run_rag_triage(llm=llm, finding=payload.model_dump(), similar_cases=sims)

    # 5) update db with AI
    try:
        update_ai(SessionLocal, finding_id, ai)
    except Exception as e:
        log.warning("ai_update_failed: %s", e)

    db_f = get_finding(SessionLocal, finding_id)
    if not db_f:
        raise HTTPException(status_code=404, detail="not_found_after_create")

    return FindingOut(
        id=db_f.id,
        vin=db_f.vin,
        severity=db_f.severity,
        description=db_f.description,
        station=db_f.station,
        evidence_url=db_f.evidence_url,
        ai=AITriageOut(
            normalized_summary=ai["normalized_summary"],
            category=ai["category"],
            subcategory=ai["subcategory"],
            severity_suggested=ai["severity_suggested"],
            recommended_actions=ai["recommended_actions"],
            guardrails_notes=ai["guardrails_notes"],
        ),
        similar=[SimilarFinding(**s) for s in sims],
        raw_ai=ai,
    )