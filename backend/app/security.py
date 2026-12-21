"""Token issuing/validation. Two audiences: merchant API and shopper try-on session."""
import hashlib
import hmac
import secrets
import time
import uuid
from datetime import datetime, timezone

import jwt
from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from . import config
from .db import get_db
from .models import Tenant, TryOnSession

AUD_MERCHANT = "rivisor-merchant-api"
AUD_SESSION = "rivisor-tryon-session"


def hash_secret(value: str) -> str:
    # Secrets/codes are high-entropy random values, so a plain SHA-256 is sufficient.
    return hashlib.sha256(value.encode()).hexdigest()


def verify_secret(value: str, digest: str) -> bool:
    return hmac.compare_digest(hash_secret(value), digest)


def new_secret(nbytes: int = 32) -> str:
    return secrets.token_urlsafe(nbytes)


def _issue(aud: str, sub: str, ttl: int, **claims) -> str:
    t = int(time.time())
    payload = {"iss": config.JWT_ISSUER, "aud": aud, "sub": sub, "iat": t, "exp": t + ttl,
               "jti": uuid.uuid4().hex, **claims}
    return jwt.encode(payload, config.JWT_SECRET, algorithm="HS256")


def _decode(token: str, aud: str) -> dict:
    try:
        return jwt.decode(token, config.JWT_SECRET, algorithms=["HS256"], audience=aud,
                          issuer=config.JWT_ISSUER, options={"require": ["exp", "sub", "aud"]})
    except jwt.PyJWTError:
        raise HTTPException(401, "invalid or expired token")


def issue_merchant_token(tenant_id: str, client_id: str) -> str:
    return _issue(AUD_MERCHANT, tenant_id, config.MERCHANT_TOKEN_TTL, cid=client_id)


def issue_session_token(s: TryOnSession) -> tuple[str, int]:
    ttl = max(1, int((as_utc(s.expires_at) - datetime.now(timezone.utc)).total_seconds()))
    return _issue(AUD_SESSION, s.id, ttl, tid=s.tenant_id, scope="tryon"), ttl


def as_utc(d: datetime) -> datetime:
    # SQLite returns naive datetimes; treat them as UTC.
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def _bearer(request: Request) -> str:
    h = request.headers.get("authorization", "")
    if not h.lower().startswith("bearer "):
        raise HTTPException(401, "missing bearer token")
    return h[7:].strip()


class MerchantContext:
    def __init__(self, tenant: Tenant, client_id: str):
        self.tenant = tenant
        self.tenant_id = tenant.id
        self.client_id = client_id


def merchant_ctx(request: Request, db: Session = Depends(get_db)) -> MerchantContext:
    from .models import MerchantCredential
    claims = _decode(_bearer(request), AUD_MERCHANT)
    cred = db.get(MerchantCredential, claims.get("cid"))
    if not cred or cred.revoked or cred.tenant_id != claims["sub"]:
        raise HTTPException(401, "credential revoked")
    tenant = db.get(Tenant, claims["sub"])
    if not tenant or tenant.status != "active":
        raise HTTPException(403, "merchant not active")
    return MerchantContext(tenant, cred.client_id)


ACTIVE_STATES = {"authorised", "connecting", "active", "processing"}


def load_session_from_token(token: str, db: Session) -> TryOnSession:
    """Validate a shopper session token against live session state (gives revocation)."""
    claims = _decode(token, AUD_SESSION)
    s = db.get(TryOnSession, claims["sub"])
    if not s or s.tenant_id != claims.get("tid"):
        raise HTTPException(401, "unknown session")
    if as_utc(s.expires_at) <= datetime.now(timezone.utc):
        if s.status in ACTIVE_STATES or s.status == "created":
            s.status, s.ended_at, s.end_reason = "expired", datetime.now(timezone.utc), "ttl"
            db.commit()
        raise HTTPException(401, "session expired")
    if s.status not in ACTIVE_STATES:
        raise HTTPException(401, f"session {s.status}")
    tenant = db.get(Tenant, s.tenant_id)
    if not tenant or tenant.status != "active":
        raise HTTPException(403, "merchant not active")
    return s


def shopper_session(request: Request, db: Session = Depends(get_db)) -> TryOnSession:
    return load_session_from_token(_bearer(request), db)


def effective_host(request: Request) -> str:
    """Host the shopper's browser sees. X-Forwarded-Host is trusted only from configured proxies."""
    host = request.headers.get("host", "")
    fwd = request.headers.get("x-forwarded-host")
    client_ip = request.client.host if request.client else ""
    if fwd and client_ip in config.TRUSTED_PROXIES:
        host = fwd.split(",")[0].strip()
    return host.lower()
