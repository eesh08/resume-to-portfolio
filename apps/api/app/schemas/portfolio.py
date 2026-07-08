from datetime import datetime

from pydantic import BaseModel


class GeneratePortfolioRequest(BaseModel):
    resume_id: str
    theme: str = "default"


class JobResponse(BaseModel):
    job_id: str
    status: str
    portfolio_id: str | None = None
    error_message: str | None = None


class PortfolioSectionOut(BaseModel):
    id: str
    section_type: str
    content_json: dict
    sort_order: int

    model_config = {"from_attributes": True}


class PortfolioOut(BaseModel):
    id: str
    title: str
    slug: str
    theme: str
    status: str
    updated_at: datetime
    sections: list[PortfolioSectionOut]

    model_config = {"from_attributes": True}


class PortfolioListResponse(BaseModel):
    items: list[PortfolioOut]


class UpdateSectionRequest(BaseModel):
    content_json: dict


class PublishResponse(BaseModel):
    portfolio_id: str
    status: str
    public_url: str
