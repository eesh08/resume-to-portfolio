from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import SessionLocal, get_db
from app.models import GenerationJob, Portfolio, PortfolioSection, Resume, User
from app.schemas.portfolio import (
    GeneratePortfolioRequest,
    JobResponse,
    PortfolioListResponse,
    PortfolioOut,
    PublishResponse,
    UpdateSectionRequest,
)
from app.services.generation_service import process_generation_job


router = APIRouter(tags=["portfolios"])


@router.post("/portfolios/generate", response_model=JobResponse, status_code=status.HTTP_202_ACCEPTED)
def generate_portfolio(
    payload: GeneratePortfolioRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resume = db.get(Resume, payload.resume_id)
    if not resume or resume.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Resume not found")

    job = GenerationJob(user_id=current_user.id, resume_id=resume.id, status="queued")
    db.add(job)
    db.commit()
    db.refresh(job)

    background_tasks.add_task(process_generation_job, job.id, SessionLocal)

    return JobResponse(job_id=job.id, status=job.status)


@router.get("/jobs/{job_id}", response_model=JobResponse)
def get_job(job_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    job = db.get(GenerationJob, job_id)
    if not job or job.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobResponse(job_id=job.id, status=job.status, portfolio_id=job.portfolio_id, error_message=job.error_message)


@router.get("/portfolios/me", response_model=PortfolioListResponse)
def list_portfolios(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    portfolios = db.query(Portfolio).filter(Portfolio.user_id == current_user.id).order_by(Portfolio.updated_at.desc()).all()
    return PortfolioListResponse(items=[PortfolioOut.model_validate(portfolio) for portfolio in portfolios])


@router.get("/portfolios/{portfolio_id}", response_model=PortfolioOut)
def get_portfolio(portfolio_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    portfolio = db.get(Portfolio, portfolio_id)
    if not portfolio or portfolio.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    return PortfolioOut.model_validate(portfolio)


@router.patch("/portfolios/{portfolio_id}/sections/{section_id}")
def update_section(
    portfolio_id: str,
    section_id: str,
    payload: UpdateSectionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    portfolio = db.get(Portfolio, portfolio_id)
    if not portfolio or portfolio.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Portfolio not found")

    section = db.get(PortfolioSection, section_id)
    if not section or section.portfolio_id != portfolio.id:
        raise HTTPException(status_code=404, detail="Section not found")
    section.content_json = payload.content_json
    db.commit()
    return {"section_id": section.id, "updated": True}


@router.post("/portfolios/{portfolio_id}/publish", response_model=PublishResponse)
def publish_portfolio(
    portfolio_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    portfolio = db.get(Portfolio, portfolio_id)
    if not portfolio or portfolio.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    portfolio.status = "published"
    db.commit()
    return PublishResponse(portfolio_id=portfolio.id, status=portfolio.status, public_url=f"/p/{portfolio.slug}")


@router.post("/portfolios/{portfolio_id}/unpublish", response_model=PublishResponse)
def unpublish_portfolio(
    portfolio_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    portfolio = db.get(Portfolio, portfolio_id)
    if not portfolio or portfolio.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    portfolio.status = "draft"
    db.commit()
    return PublishResponse(portfolio_id=portfolio.id, status=portfolio.status, public_url=f"/p/{portfolio.slug}")


@router.get("/p/{slug}")
def get_public_portfolio(slug: str, db: Session = Depends(get_db)):
    portfolio = db.query(Portfolio).filter(Portfolio.slug == slug, Portfolio.status == "published").first()
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    sections = sorted(portfolio.sections, key=lambda section: section.sort_order)
    return {
        "slug": portfolio.slug,
        "title": portfolio.title,
        "theme": portfolio.theme,
        "sections": [
            {"id": section.id, "section_type": section.section_type, "content_json": section.content_json}
            for section in sections
        ],
    }
