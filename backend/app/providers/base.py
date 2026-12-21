"""Provider-independent AI try-on contract (PRD 12.2)."""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class GarmentRef:
    id: str
    name: str
    category: str
    image_path: str | None  # local file path of the garment image, if any
    metadata: dict = field(default_factory=dict)


@dataclass
class ProviderSession:
    """Opaque per-session state owned by a provider."""
    session_id: str
    tenant_id: str
    garment: GarmentRef | None = None
    state: dict = field(default_factory=dict)


@dataclass
class FrameResult:
    image: bytes          # encoded output frame (JPEG)
    mime: str = "image/jpeg"
    latency_ms: float = 0.0


class TryOnProvider(ABC):
    name: str = "base"

    @abstractmethod
    async def start(self, session_id: str, tenant_id: str) -> ProviderSession: ...

    @abstractmethod
    async def set_garment(self, ps: ProviderSession, garment: GarmentRef) -> None: ...

    @abstractmethod
    async def process_frame(self, ps: ProviderSession, frame_jpeg: bytes) -> FrameResult: ...

    @abstractmethod
    async def stop(self, ps: ProviderSession) -> None: ...

    async def health(self) -> dict:
        return {"provider": self.name, "status": "ok"}
