"""Central configuration, read from environment variables."""
import os
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # backend/
DATA_DIR = Path(os.getenv("RIVISOR_DATA_DIR", ROOT / "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)
MEDIA_DIR = DATA_DIR / "media"
MEDIA_DIR.mkdir(parents=True, exist_ok=True)


def _base_path(raw: str) -> str:
    p = "/" + raw.strip("/")
    return "/" if p == "/" else p + "/"


def _jwt_secret() -> str:
    """Use env secret; otherwise persist a random dev secret so restarts keep tokens valid."""
    if os.getenv("RIVISOR_JWT_SECRET"):
        return os.environ["RIVISOR_JWT_SECRET"]
    f = DATA_DIR / "dev_jwt_secret"
    if not f.exists():
        f.write_text(secrets.token_urlsafe(48))
    return f.read_text().strip()


BASE_PATH = _base_path(os.getenv("RIVISOR_BASE_PATH", "/try-on/"))
DATABASE_URL = os.getenv("RIVISOR_DATABASE_URL", f"sqlite:///{(DATA_DIR / 'rivisor.db').as_posix()}")
JWT_SECRET = _jwt_secret()
JWT_ISSUER = "rivisor"
MERCHANT_TOKEN_TTL = int(os.getenv("RIVISOR_MERCHANT_TOKEN_TTL", "900"))  # 15 min
SESSION_TTL = int(os.getenv("RIVISOR_SESSION_TTL", "300"))  # 5 min (PRD 12.4)
BOOTSTRAP_CODE_TTL = int(os.getenv("RIVISOR_BOOTSTRAP_CODE_TTL", "120"))
AI_PROVIDER = os.getenv("RIVISOR_AI_PROVIDER", "mock")
# Proxies whose X-Forwarded-Host we trust (comma-separated IPs).
TRUSTED_PROXIES = {ip.strip() for ip in os.getenv("RIVISOR_TRUSTED_PROXIES", "127.0.0.1,::1").split(",") if ip.strip()}
FRONTEND_DIST = Path(os.getenv("RIVISOR_FRONTEND_DIST", ROOT.parent / "frontend" / "dist"))
