# AI Resume to Portfolio Builder

Convert resumes into beautiful, deploy-ready portfolio websites using AI.

## Vision

Most resumes are static and hard to stand out with.  
This project turns a resume (PDF/DOCX) into a clean, modern, shareable portfolio site in minutes.

## Core Flow

1. User signs up / logs in
2. User uploads resume
3. AI parses and structures profile data
4. AI generates portfolio content (About, Skills, Projects, Experience)
5. User edits content if needed
6. User publishes portfolio to a public URL

## Tech Stack

### Frontend
- Next.js (TypeScript)
- Tailwind CSS
- shadcn/ui

### Backend
- FastAPI (Python)
- Celery + Redis (background jobs)

### Data + Storage
- PostgreSQL (primary database)
- Redis (queue/cache)
- S3-compatible storage (resume files)

### AI/NLP
- pdfplumber / python-docx (text extraction)
- spaCy (basic NLP)
- LLM provider adapter (OpenAI/Anthropic/local)

## Monorepo Structure

```bash
apps/
  web/        # Next.js frontend
  api/        # FastAPI backend
packages/
  shared/     # shared schemas/types
infra/
  docker-compose.yml
  migrations/
docs/
  architecture.md
  database-schema.md
  api-contract.md
  sprint-plan.md