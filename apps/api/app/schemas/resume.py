from datetime import datetime

from pydantic import BaseModel


class ResumeUploadResponse(BaseModel):
    resume_id: str
    status: str


class ResumeStatusResponse(BaseModel):
    resume_id: str
    status: str
    uploaded_at: datetime
