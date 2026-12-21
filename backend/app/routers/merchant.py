"""Server-to-server merchant API (/v1). Every query is scoped to the authenticated tenant."""
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .. import config
from ..db import get_db
from ..models import Garment, MerchantCredential, Tenant, TryOnSession
from ..schemas import GarmentIn, GarmentPatch, SessionCreate, TokenRequest
from ..security import (ACTIVE_STATES, MerchantContext, as_utc, hash_secret, issue_merchant_token,
                        merchant_ctx, new_secret, verify_secret)

router = APIRouter(prefix="/v1")


def garment_out(g: Garment) -> dict:
    return {"id": g.id, "merchant_product_id": g.merchant_product_id, "name": g.name,
            "description": g.description, "category": g.category, "image_url": g.image_url,
            "colours": g.colours, "sizes": g.sizes, "variants": g.variants, "eligible": g.eligible,
            "ai_metadata": g.ai_metadata}


def session_out(s: TryOnSession) -> dict:
    return {"id": s.id, "status": s.status, "garment_id": s.garment_id, "variant": s.variant,
            "created_at": as_utc(s.created_at).isoformat(), "expires_at": as_utc(s.expires_at).isoformat(),
            "started_at": s.started_at and as_utc(s.started_at).isoformat(),
            "ended_at": s.ended_at and as_utc(s.ended_at).isoformat(), "end_reason": s.end_reason,
            "garment_changes": s.garment_changes, "frames_processed": s.frames_processed}


# ---- Merchant authentication -------------------------------------------------
@router.post("/auth/token")
def token(body: TokenRequest, db: Session = Depends(get_db)):
    cred = db.get(MerchantCredential, body.client_id)
    if not cred or cred.revoked or not verify_secret(body.client_secret, cred.secret_hash):
        raise HTTPException(401, "invalid credentials")
    tenant = db.get(Tenant, cred.tenant_id)
    if tenant.status != "active":
        raise HTTPException(403, "merchant not active")
    return {"access_token": issue_merchant_token(tenant.id, cred.client_id), "token_type": "Bearer",
            "expires_in": config.MERCHANT_TOKEN_TTL}


@router.post("/auth/credentials/rotate")
def rotate(ctx: MerchantContext = Depends(merchant_ctx), db: Session = Depends(get_db)):
    """Issue a new credential and revoke the one used for this request."""
    old = db.get(MerchantCredential, ctx.client_id)
    secret = new_secret()
    cred = MerchantCredential(tenant_id=ctx.tenant_id, secret_hash=hash_secret(secret))
    db.add(cred)
    old.revoked = True
    db.commit()
    return {"client_id": cred.client_id, "client_secret": secret, "revoked_client_id": old.client_id}


# ---- Garments ----------------------------------------------------------------
def _own_garment(db: Session, ctx: MerchantContext, gid: str) -> Garment:
    g = db.get(Garment, gid)
    if not g or g.tenant_id != ctx.tenant_id:
        raise HTTPException(404, "garment not found")
    return g


@router.post("/garments", status_code=201)
def create_garment(body: GarmentIn, ctx: MerchantContext = Depends(merchant_ctx), db: Session = Depends(get_db)):
    g = Garment(tenant_id=ctx.tenant_id, **body.model_dump())
    db.add(g)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "merchant_product_id already registered")
    return garment_out(g)


@router.get("/garments")
def list_garments(category: str | None = None, merchant_product_id: str | None = None,
                  eligible: bool | None = None, limit: int = Query(50, le=200), offset: int = 0,
                  ctx: MerchantContext = Depends(merchant_ctx), db: Session = Depends(get_db)):
    q = select(Garment).where(Garment.tenant_id == ctx.tenant_id)
    if category:
        q = q.where(Garment.category == category)
    if merchant_product_id:
        q = q.where(Garment.merchant_product_id == merchant_product_id)
    if eligible is not None:
        q = q.where(Garment.eligible == eligible)
    total = db.scalar(select(func.count()).select_from(q.subquery()))
    rows = db.scalars(q.order_by(Garment.created_at).limit(limit).offset(offset)).all()
    return {"items": [garment_out(g) for g in rows], "total": total, "limit": limit, "offset": offset}


@router.get("/garments/{gid}")
def get_garment(gid: str, ctx: MerchantContext = Depends(merchant_ctx), db: Session = Depends(get_db)):
    return garment_out(_own_garment(db, ctx, gid))


@router.patch("/garments/{gid}")
def patch_garment(gid: str, body: GarmentPatch, ctx: MerchantContext = Depends(merchant_ctx),
                  db: Session = Depends(get_db)):
    g = _own_garment(db, ctx, gid)
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(g, k, v)
    db.commit()
    return garment_out(g)


@router.delete("/garments/{gid}", status_code=204)
def delete_garment(gid: str, ctx: MerchantContext = Depends(merchant_ctx), db: Session = Depends(get_db)):
    db.delete(_own_garment(db, ctx, gid))
    db.commit()
    return Response(status_code=204)


# ---- Try-on sessions -----------------------------------------------------------
def _own_session(db: Session, ctx: MerchantContext, sid: str) -> TryOnSession:
    s = db.get(TryOnSession, sid)
    if not s or s.tenant_id != ctx.tenant_id:
        raise HTTPException(404, "session not found")
    return s


@router.post("/tryon/sessions", status_code=201)
def create_session(body: SessionCreate, ctx: MerchantContext = Depends(merchant_ctx), db: Session = Depends(get_db)):
    garment = None
    if body.garment_id:
        garment = db.get(Garment, body.garment_id)
    elif body.merchant_product_id:
        garment = db.scalar(select(Garment).where(Garment.tenant_id == ctx.tenant_id,
                                                  Garment.merchant_product_id == body.merchant_product_id))
    if (body.garment_id or body.merchant_product_id) and (not garment or garment.tenant_id != ctx.tenant_id):
        raise HTTPException(404, "garment not found for this merchant")
    if garment and not garment.eligible:
        raise HTTPException(422, "garment is not eligible for try-on")
    if body.permitted_garment_ids:
        n = db.scalar(select(func.count()).where(Garment.tenant_id == ctx.tenant_id,
                                                 Garment.id.in_(body.permitted_garment_ids)))
        if n != len(set(body.permitted_garment_ids)):
            raise HTTPException(404, "permitted_garment_ids contains unknown garments")

    code = new_secret(24)
    t = datetime.now(timezone.utc)
    s = TryOnSession(tenant_id=ctx.tenant_id, client_id=ctx.client_id, status="created",
                     garment_id=garment.id if garment else None, variant=body.variant,
                     permitted_garment_ids=body.permitted_garment_ids,
                     bootstrap_code_hash=hash_secret(code),
                     bootstrap_expires_at=t + timedelta(seconds=config.BOOTSTRAP_CODE_TTL),
                     expires_at=t + timedelta(seconds=config.SESSION_TTL))
    db.add(s)
    db.commit()
    return {**session_out(s), "bootstrap_code": code,
            "bootstrap_expires_in": config.BOOTSTRAP_CODE_TTL,
            # Path on the merchant's own domain (custom-path proxy) or tenant subdomain.
            "tryon_path": f"{config.BASE_PATH}?code={code}"}


@router.get("/tryon/sessions/{sid}")
def get_session(sid: str, ctx: MerchantContext = Depends(merchant_ctx), db: Session = Depends(get_db)):
    return session_out(_own_session(db, ctx, sid))


@router.delete("/tryon/sessions/{sid}")
def terminate_session(sid: str, ctx: MerchantContext = Depends(merchant_ctx), db: Session = Depends(get_db)):
    s = _own_session(db, ctx, sid)
    if s.status in ACTIVE_STATES or s.status == "created":
        s.status, s.ended_at, s.end_reason = "terminated", datetime.now(timezone.utc), "merchant"
        s.bootstrap_code_hash = None
        db.commit()
    return session_out(s)


# ---- Usage ---------------------------------------------------------------------
@router.get("/usage")
def usage(ctx: MerchantContext = Depends(merchant_ctx), db: Session = Depends(get_db)):
    rows = db.scalars(select(TryOnSession).where(TryOnSession.tenant_id == ctx.tenant_id)).all()
    seconds = 0.0
    for s in rows:
        if s.started_at:
            end = as_utc(s.ended_at) if s.ended_at else min(datetime.now(timezone.utc), as_utc(s.expires_at))
            seconds += max(0.0, (end - as_utc(s.started_at)).total_seconds())
    by_status: dict[str, int] = {}
    for s in rows:
        by_status[s.status] = by_status.get(s.status, 0) + 1
    return {"tenant_id": ctx.tenant_id, "sessions_total": len(rows),
            "sessions_started": sum(1 for s in rows if s.started_at),
            "sessions_by_status": by_status, "session_seconds": round(seconds, 1),
            "garment_changes": sum(s.garment_changes for s in rows),
            "frames_processed": sum(s.frames_processed for s in rows)}
