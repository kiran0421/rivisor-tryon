# RIVISOR — Phased Plan (approved 2026-12-21)

## Decisions (PRD §23)
| Area | Decision |
|---|---|
| Stack | Python FastAPI backend + React/Vite (TypeScript) frontend |
| Database | SQLite via SQLAlchemy now; Postgres (+ Redis) in Phase 4 |
| Token strategy / bootstrap | HS256 JWTs: merchant 15 min, session 5 min; single-use 2-min bootstrap code, token in memory only |
| Media (Phase 1) | WebSocket JPEG frames to server-side provider adapter; WebRTC in Phase 3 |
| Storage | Local disk (`backend/data/media`) for now; object storage in Phase 4 |
| AI provider, cloud, pricing, retention | Deferred to Phases 3–4 (needs PoC / commercial input) |

## Phase 1 — MVP (local, runnable)
- **Merchant auth**: client credentials (client_id + secret, hashed) -> short-lived merchant access token. Seeded admin + 2 demo tenants.
- **Tenants**: tenant table, status (pending/active/suspended), only active tenants get tokens/sessions.
- **Garments API**: `/v1/garments` CRUD, tenant-scoped, merchant product ID mapping, category, variants, eligibility.
- **Sessions**: `POST/GET/DELETE /v1/tryon/sessions`; session token (5 min, audience `tryon-session`, bound to tenant+session, revocable); one-time bootstrap code exchanged by the browser (token kept in memory only).
- **Try-on page**: 3 panels (camera | AI output | catalogue), served under configurable `BASE_PATH` (default `/try-on/`), works behind a reverse proxy; Mode A (preselected garment) and Mode B (browse).
- **AI provider adapter**: `TryOnProvider` interface + `MockProvider` (overlays garment image on the frame); provider chosen by config.
- **Demo merchant page**: a tiny "merchant site" that creates a session server-side and opens the try-on page, plus a sample nginx config for the custom-path proxy.

## Phase 2 — Portals & onboarding
Merchant registration + admin approval flow, merchant portal (garments, image upload, credentials rotation), admin portal (merchants, plans), audit log.

## Phase 3 — Real AI + media
Pick AI provider after PoC (incl. Indian ethnic wear), WebRTC media (e.g. LiveKit/mediasoup), media credentials, latency metrics.

## Phase 4 — Billing, domains, production
Plans/quotas/metering/invoices, subdomain fallback with domain verification + TLS, Postgres/Redis, object storage, cloud deploy (AWS/Azure), CI/CD, retention policies.
