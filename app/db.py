from sqlmodel import SQLModel, Field, Session, create_engine
from typing import Optional
from datetime import datetime

engine = create_engine("sqlite:///./summaries.db")

class Summary(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    patient_name: str
    doctor_name: str
    email_to: str | None = None
    transcript: str
    simplified_text: str
    summary_text: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

def init_db():
    SQLModel.metadata.create_all(engine)

def get_session():
    return Session(engine)