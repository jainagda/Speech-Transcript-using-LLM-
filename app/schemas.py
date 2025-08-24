from pydantic import BaseModel, EmailStr
from typing import Optional

class ProcessRequest(BaseModel):
    patient_name: str
    doctor_name: str
    transcript: str
    email_to: Optional[EmailStr] = None

class ProcessResponse(BaseModel):
    id: int
    status: str