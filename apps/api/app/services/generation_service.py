from datetime import datetime, timezone
from pathlib import Path
from re import sub

from sqlalchemy.orm import Session

from app.models import GenerationJob, Portfolio, PortfolioSection, Resume, ResumeData
from app.services.portfolio_generator import build_portfolio_sections
from app.services.resume_parser import parse_resume


def slugify(value: str) -> str:
    value = sub(r"[^a-zA-Z0-9]+", "-", value.lower()).strip("-")
    return value or "portfolio"


def unique_slug(db: Session, base: str) -> str:
    slug = base
    count = 1
    while db.query(Portfolio).filter(Portfolio.slug == slug).first():
        count += 1
        slug = f"{base}-{count}"
    return slug


def process_generation_job(job_id: str, db_factory) -> None:
    db: Session = db_factory()
    try:
        job = db.get(GenerationJob, job_id)
        if not job:
            return
        job.status = "running"
        job.started_at = datetime.now(timezone.utc)
        db.commit()

        resume = db.get(Resume, job.resume_id)
        if not resume:
            raise ValueError("Resume not found")

        resume.status = "processing"
        db.commit()

        raw_text, structured = parse_resume(resume.file_path, resume.original_filename)
        if not raw_text.strip():
            raise ValueError("Could not extract text from resume")

        resume_data = db.query(ResumeData).filter(ResumeData.resume_id == resume.id).first()
        if not resume_data:
            resume_data = ResumeData(resume_id=resume.id, raw_text=raw_text, structured_json=structured)
            db.add(resume_data)
        else:
            resume_data.raw_text = raw_text
            resume_data.structured_json = structured

        candidate_name = structured.get("name") or Path(resume.original_filename).stem
        slug = unique_slug(db, slugify(candidate_name))
        portfolio = Portfolio(
            user_id=job.user_id,
            resume_id=resume.id,
            title=f"{candidate_name} Portfolio",
            slug=slug,
            theme="default",
            status="draft",
        )
        db.add(portfolio)
        db.flush()

        sections = build_portfolio_sections(structured)
        for section in sections:
            db.add(
                PortfolioSection(
                    portfolio_id=portfolio.id,
                    section_type=section["section_type"],
                    content_json=section["content_json"],
                    sort_order=section["sort_order"],
                )
            )

        resume.status = "processed"
        job.status = "completed"
        job.portfolio_id = portfolio.id
        job.ended_at = datetime.now(timezone.utc)
        db.commit()
    except Exception as exc:
        db.rollback()
        job = db.get(GenerationJob, job_id)
        if job:
            job.status = "failed"
            job.error_message = str(exc)
            job.ended_at = datetime.now(timezone.utc)
        resume = db.query(Resume).filter(Resume.id == job.resume_id).first() if job else None
        if resume:
            resume.status = "failed"
        db.commit()
    finally:
        db.close()
