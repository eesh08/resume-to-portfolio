import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import settings
from app.db.session import get_db
from app.models import Resume, User
from app.schemas.resume import ResumeStatusResponse, ResumeUploadResponse


router = APIRouter(prefix="/resumes", tags=["resumes"])

ALLOWED_MIME_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/msword",
    "application/octet-stream",
}
ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx"}
MAX_SIZE_BYTES = 5 * 1024 * 1024


@router.post("/upload", response_model=ResumeUploadResponse, status_code=201)
def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    suffix = Path(file.filename or "resume").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Unsupported file type. Use PDF or DOCX.")
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(status_code=400, detail="Unsupported file type. Use PDF or DOCX.")

    upload_dir = Path(settings.upload_dir) / current_user.id
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_id = str(uuid.uuid4())
    destination = upload_dir / f"{file_id}{suffix}"

    content = file.file.read()
    size = len(content)
    if size > MAX_SIZE_BYTES:
        raise HTTPException(status_code=400, detail="File is too large. Max size is 5MB.")

    destination.write_bytes(content)

    resume = Resume(
        user_id=current_user.id,
        file_path=str(destination),
        original_filename=file.filename or "resume",
        mime_type=file.content_type,
        file_size_bytes=size,
        status="uploaded",
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)

    return ResumeUploadResponse(resume_id=resume.id, status=resume.status)


@router.get("/{resume_id}/status", response_model=ResumeStatusResponse)
def get_resume_status(
    resume_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resume = db.get(Resume, resume_id)
    if not resume or resume.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Resume not found")
    return ResumeStatusResponse(resume_id=resume.id, status=resume.status, uploaded_at=resume.uploaded_at)
