"""Browser-facing endpoints, all under BASE_PATH so they work through a merchant reverse proxy."""
import asyncio
import json
import time
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, Request, WebSocket, WebSocketDisconnect
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import config
from ..db import SessionLocal, get_db
from ..models import Garment, Tenant, TenantDomain, TryOnSession
from ..providers import GarmentRef, get_provider
from ..schemas import BootstrapIn
from ..security import (ACTIVE_STATES, as_utc, effective_host, hash_secret, issue_session_token,
                        load_session_from_token, shopper_session)

PREFIX = config.BASE_PATH.rstrip("/")
router = APIRouter(prefix=PREFIX)


def _public_garment(g: Garment) -> dict:
    return {"id": g.id, "name": g.name, "category": g.category, "image_url": g.image_url,
            "colours": g.colours, "sizes": g.sizes, "variants": g.variants, "description": g.description}


def _garment_ref(g: Garment) -> GarmentRef:
    path = None
    if g.image_url.startswith("media/"):
        p = config.MEDIA_DIR / g.image_url[len("media/"):]
        path = str(p) if p.is_file() else None
    return GarmentRef(id=g.id, name=g.name, category=g.category, image_path=path, metadata=g.ai_metadata)


def _allowed_garment(db: Session, s: TryOnSession, gid: str) -> Garment:
    g = db.get(Garment, gid)
    if (not g or g.tenant_id != s.tenant_id or not g.eligible
            or (s.permitted_garment_ids and gid not in s.permitted_garment_ids)):
        raise HTTPException(404, "garment not available")
    return g


@router.post("/api/bootstrap")
def bootstrap(body: BootstrapIn, request: Request, db: Session = Depends(get_db)):
    """Exchange the single-use bootstrap code for a short-lived session token (kept in memory)."""
    s = db.scalar(select(TryOnSession).where(TryOnSession.bootstrap_code_hash == hash_secret(body.code)))
    if not s or s.status != "created":
        raise HTTPException(401, "invalid or used code")
    s.bootstrap_code_hash = None  # single use, even if checks below fail
    db.commit()
    now = datetime.now(timezone.utc)
    if not s.bootstrap_expires_at or as_utc(s.bootstrap_expires_at) < now or as_utc(s.expires_at) <= now:
        s.status, s.ended_at, s.end_reason = "expired", now, "bootstrap_expired"
        db.commit()
        raise HTTPException(401, "code expired")
    tenant = db.get(Tenant, s.tenant_id)
    if tenant.status != "active":
        raise HTTPException(403, "merchant not active")
    host = effective_host(request)
    ok = db.scalar(select(TenantDomain).where(TenantDomain.tenant_id == s.tenant_id,
                                              TenantDomain.hostname == host, TenantDomain.verified.is_(True)))
    if not ok:
        s.status, s.ended_at, s.end_reason = "failed", now, f"unverified_host:{host}"
        db.commit()
        raise HTTPException(403, "this domain is not authorised for the merchant")
    s.status = "authorised"
    db.commit()
    token, ttl = issue_session_token(s)
    g = db.get(Garment, s.garment_id) if s.garment_id else None
    return {"session_token": token, "expires_in": ttl, "session_id": s.id, "merchant_name": tenant.name,
            "garment": _public_garment(g) if g else None, "variant": s.variant}


@router.get("/api/catalogue")
def catalogue(category: str | None = None, limit: int = Query(24, le=100), offset: int = 0,
              s: TryOnSession = Depends(shopper_session), db: Session = Depends(get_db)):
    q = select(Garment).where(Garment.tenant_id == s.tenant_id, Garment.eligible.is_(True))
    if s.permitted_garment_ids:
        q = q.where(Garment.id.in_(s.permitted_garment_ids))
    cats = sorted({g.category for g in db.scalars(q).all()})
    if category:
        q = q.where(Garment.category == category)
    total = db.scalar(select(func.count()).select_from(q.subquery()))
    rows = db.scalars(q.order_by(Garment.created_at).limit(limit).offset(offset)).all()
    return {"items": [_public_garment(g) for g in rows], "total": total, "categories": cats,
            "limit": limit, "offset": offset}


@router.post("/api/end")
def end(s: TryOnSession = Depends(shopper_session), db: Session = Depends(get_db)):
    s.status, s.ended_at, s.end_reason = "completed", datetime.now(timezone.utc), "shopper_closed"
    db.commit()
    return {"status": s.status}


@router.websocket("/ws")
async def media_ws(ws: WebSocket):
    """Phase-1 media channel: JPEG frames in, provider output frames out.
    First message must be {"type":"auth","token":...} so the token never appears in URLs/logs."""
    await ws.accept()
    provider = get_provider()
    db = SessionLocal()
    ps = None
    sid = None
    frames = 0
    try:
        try:
            first = json.loads(await asyncio.wait_for(ws.receive_text(), timeout=10))
            s = load_session_from_token(first.get("token", ""), db)
        except (HTTPException, asyncio.TimeoutError, ValueError, KeyError) as e:
            await ws.send_json({"type": "error", "error": getattr(e, "detail", "auth failed")})
            await ws.close(code=4401)
            return
        sid = s.id
        expires = as_utc(s.expires_at).timestamp()
        s.status = "connecting"
        db.commit()
        ps = await provider.start(s.id, s.tenant_id)
        if s.garment_id:
            await provider.set_garment(ps, _garment_ref(db.get(Garment, s.garment_id)))
        s.status = "active"
        s.started_at = s.started_at or datetime.now(timezone.utc)
        db.commit()
        await ws.send_json({"type": "ready", "provider": provider.name, "garment_id": s.garment_id,
                            "expires_at": expires})
        last_check, frames = time.time(), 0
        while True:
            if time.time() >= expires:
                s.status, s.ended_at, s.end_reason = "expired", datetime.now(timezone.utc), "ttl"
                db.commit()
                await ws.send_json({"type": "expired"})
                await ws.close(code=4408)
                return
            if time.time() - last_check > 2:  # pick up revocation / merchant suspension
                db.refresh(s)
                s.frames_processed += frames
                frames = 0
                db.commit()
                last_check = time.time()
                if s.status not in ACTIVE_STATES or db.get(Tenant, s.tenant_id).status != "active":
                    await ws.send_json({"type": "terminated", "reason": s.end_reason or s.status})
                    await ws.close(code=4403)
                    return
            msg = await ws.receive()
            if msg["type"] == "websocket.disconnect":
                raise WebSocketDisconnect()
            if msg.get("bytes"):
                if not ps.garment:
                    await ws.send_bytes(msg["bytes"])  # passthrough until a garment is chosen
                    continue
                res = await provider.process_frame(ps, msg["bytes"])
                frames += 1
                await ws.send_bytes(res.image)
            elif msg.get("text"):
                data = json.loads(msg["text"])
                if data.get("type") == "select":
                    try:
                        g = _allowed_garment(db, s, data.get("garment_id", ""))
                    except HTTPException as e:
                        await ws.send_json({"type": "error", "error": e.detail})
                        continue
                    await ws.send_json({"type": "garment", "garment_id": g.id, "state": "loading"})
                    t0 = time.perf_counter()
                    await provider.set_garment(ps, _garment_ref(g))
                    if s.garment_id != g.id:
                        s.garment_changes += 1 if s.garment_id else 0
                        s.garment_id = g.id
                    s.variant = data.get("variant")
                    db.commit()
                    await ws.send_json({"type": "garment", "garment_id": g.id, "state": "ready",
                                        "switch_ms": round((time.perf_counter() - t0) * 1000)})
    except WebSocketDisconnect:
        pass
    finally:
        if ps:
            await provider.stop(ps)
        if sid:
            s = db.get(TryOnSession, sid)
            db.refresh(s)
            s.frames_processed += frames
            if s.status in ACTIVE_STATES:
                s.status, s.ended_at, s.end_reason = "completed", datetime.now(timezone.utc), "disconnected"
            db.commit()
        db.close()
