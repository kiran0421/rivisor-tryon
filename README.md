# RIVISOR Virtual Try-On — Phase 1 MVP

FastAPI + SQLite backend, React/Vite try-on page, mock AI provider over WebSocket. See `PRD.md` and `PLAN.md`.

## Run locally (PowerShell)

```powershell
cd backend; python -m venv .venv; .venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python seed.py                     # resets DB: demo tenants, garments, dev credentials
cd ..\frontend; npm install; npm run build
cd ..\backend; .venv\Scripts\python -m uvicorn app.main:app --port 8000 --proxy-headers
# second terminal: demo merchant site
cd backend; .venv\Scripts\python -m uvicorn --app-dir ..\demo_merchant app:app --port 8001
```

Open http://localhost:8001 → **Try On** (Mode A, preselected garment) or **Browse catalogue** (Mode B).
Allow camera access. Sessions last 5 minutes.

## How it fits together

| Piece | Where |
|---|---|
| Merchant API (server-to-server) | `POST /v1/auth/token`, `/v1/auth/credentials/rotate`, `/v1/garments` CRUD, `/v1/tryon/sessions` (create/get/delete), `/v1/usage` |
| Shopper endpoints (under base path) | `{BASE}api/bootstrap`, `{BASE}api/catalogue`, `{BASE}api/end`, `{BASE}ws` |
| AI adapter | `backend/app/providers/` — `TryOnProvider` interface, `MockProvider`; pick with `RIVISOR_AI_PROVIDER` |
| Try-on UI | `frontend/src/App.tsx` (camera / try-on output / catalogue) |
| Proxy template | `deploy/nginx.conf` (custom-path integration on the merchant domain) |

**Auth flow:** merchant backend exchanges client credentials for a 15-min merchant JWT → creates a session →
gets a single-use bootstrap code (2 min) → redirects shopper to `{BASE}?code=…` → page swaps the code for a
5-min session JWT kept in memory only (code removed from URL) → opens the WebSocket and authenticates in the
first message. Session tokens are checked against live session state, so `DELETE /v1/tryon/sessions/{id}`
revokes immediately. Bootstrap succeeds only on hostnames verified for that tenant (`tenant_domains`);
`X-Forwarded-Host` is trusted only from `RIVISOR_TRUSTED_PROXIES`.

## Config (env vars)

`RIVISOR_BASE_PATH` (default `/try-on/`), `RIVISOR_SESSION_TTL` (300), `RIVISOR_MERCHANT_TOKEN_TTL` (900),
`RIVISOR_BOOTSTRAP_CODE_TTL` (120), `RIVISOR_AI_PROVIDER` (`mock`), `RIVISOR_JWT_SECRET` (dev: random, stored
in `backend/data`), `RIVISOR_DATABASE_URL` (SQLite by default), `RIVISOR_TRUSTED_PROXIES`.
The frontend build uses relative URLs, so the same build works under any base path.

Dev credentials are fixed test values in `backend/seed.py` (Demo Fashion and Other Store are active; Pending Co is pending).
