from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.exc import SQLAlchemyError

Base = declarative_base()

class Finding(Base):
    __tablename__ = "findings"
    id = Column(Integer, primary_key=True, autoincrement=True)
    vin = Column(String(32), nullable=False)
    severity = Column(String(1), nullable=False)
    description = Column(Text, nullable=False)
    station = Column(String(128), nullable=True)
    evidence_url = Column(String(512), nullable=True)

    ai_summary = Column(Text, nullable=True)
    ai_category = Column(String(64), nullable=True)
    ai_subcategory = Column(String(64), nullable=True)
    ai_severity = Column(String(1), nullable=True)
    ai_actions_json = Column(Text, nullable=True)
    ai_guardrails = Column(Text, nullable=True)

def make_session(db_url: str):
    engine = create_engine(
        db_url,
        connect_args={"check_same_thread": False} if db_url.startswith("sqlite") else {}
    )
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, autoflush=False, autocommit=False)

def save_finding(SessionLocal, payload: dict) -> int:
    session = SessionLocal()
    try:
        f = Finding(
            vin=payload["vin"],
            severity=payload["severity"],
            description=payload["description"],
            station=payload.get("station"),
            evidence_url=payload.get("evidence_url"),
        )
        session.add(f)
        session.commit()
        session.refresh(f)
        return f.id
    except SQLAlchemyError as e:
        session.rollback()
        raise e
    finally:
        session.close()

def update_ai(SessionLocal, finding_id: int, ai: dict):
    session = SessionLocal()
    try:
        f = session.query(Finding).filter(Finding.id == finding_id).first()
        if not f:
            return
        f.ai_summary = ai.get("normalized_summary")
        f.ai_category = ai.get("category")
        f.ai_subcategory = ai.get("subcategory")
        f.ai_severity = ai.get("severity_suggested")
        f.ai_actions_json = ai.get("recommended_actions_json")
        f.ai_guardrails = ai.get("guardrails_notes")
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        raise
    finally:
        session.close()

def get_finding(SessionLocal, finding_id: int):
    session = SessionLocal()
    try:
        return session.query(Finding).filter(Finding.id == finding_id).first()
    finally:
        session.close()