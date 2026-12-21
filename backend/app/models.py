import uuid
from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base


def now() -> datetime:
    return datetime.now(timezone.utc)


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:20]}"


class Tenant(Base):
    __tablename__ = "tenants"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: new_id("ten"))
    name: Mapped[str] = mapped_column(String)
    # pending | active | suspended | deactivated | rejected
    status: Mapped[str] = mapped_column(String, default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class TenantDomain(Base):
    """Hostnames allowed to serve this tenant's try-on page (custom path or subdomain)."""
    __tablename__ = "tenant_domains"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id"), index=True)
    hostname: Mapped[str] = mapped_column(String)  # host[:port], lower-case
    verified: Mapped[bool] = mapped_column(Boolean, default=False)


class MerchantCredential(Base):
    __tablename__ = "merchant_credentials"
    client_id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: new_id("cli"))
    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id"), index=True)
    secret_hash: Mapped[str] = mapped_column(String)
    revoked: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class Garment(Base):
    __tablename__ = "garments"
    __table_args__ = (UniqueConstraint("tenant_id", "merchant_product_id"),)
    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: new_id("gar"))
    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id"), index=True)
    merchant_product_id: Mapped[str] = mapped_column(String)
    name: Mapped[str] = mapped_column(String)
    description: Mapped[str] = mapped_column(Text, default="")
    category: Mapped[str] = mapped_column(String)
    image_url: Mapped[str] = mapped_column(String, default="")  # served path under BASE_PATH/media/
    colours: Mapped[list] = mapped_column(JSON, default=list)
    sizes: Mapped[list] = mapped_column(JSON, default=list)
    variants: Mapped[list] = mapped_column(JSON, default=list)
    eligible: Mapped[bool] = mapped_column(Boolean, default=True)
    ai_metadata: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, onupdate=now)


class TryOnSession(Base):
    __tablename__ = "tryon_sessions"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: new_id("ses"))
    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id"), index=True)
    client_id: Mapped[str] = mapped_column(String)
    # created | authorised | connecting | active | processing | completed | expired | failed | terminated
    status: Mapped[str] = mapped_column(String, default="created")
    garment_id: Mapped[str | None] = mapped_column(String, nullable=True)
    variant: Mapped[str | None] = mapped_column(String, nullable=True)
    permitted_garment_ids: Mapped[list | None] = mapped_column(JSON, nullable=True)  # None = all eligible
    bootstrap_code_hash: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    bootstrap_expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    end_reason: Mapped[str | None] = mapped_column(String, nullable=True)
    garment_changes: Mapped[int] = mapped_column(Integer, default=0)
    frames_processed: Mapped[int] = mapped_column(Integer, default=0)
