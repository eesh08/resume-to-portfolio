# Roadmap

## Sprint 1 (implemented baseline)

- [x] Monorepo setup (`apps/web`, `apps/api`, `infra`)
- [x] Auth: register/login (JWT)
- [x] Resume upload endpoint (PDF/DOCX validation)
- [x] Resume parsing pipeline (raw text + structured JSON)
- [x] Generation job + status polling
- [x] Portfolio creation (default theme)
- [x] Section editor (JSON-based)
- [x] Publish/unpublish flow
- [x] Public portfolio route `/p/{slug}`

## Sprint 2

- [ ] Better AI enrichment with LLM provider
- [ ] Regenerate single sections
- [ ] Better editor UX (non-JSON rich editing)
- [ ] Celery/Redis worker split (separate process)
- [ ] Resume extraction quality improvements

## Sprint 3

- [ ] Multiple portfolio themes
- [ ] Analytics dashboard
- [ ] SEO + social preview metadata
- [ ] Deployment hardening + observability
