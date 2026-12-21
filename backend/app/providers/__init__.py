"""Provider registry: select the adapter via RIVISOR_AI_PROVIDER."""
from functools import lru_cache

from .. import config
from .base import FrameResult, GarmentRef, ProviderSession, TryOnProvider
from .mock import MockProvider

PROVIDERS: dict[str, type[TryOnProvider]] = {"mock": MockProvider}


@lru_cache
def get_provider() -> TryOnProvider:
    try:
        return PROVIDERS[config.AI_PROVIDER]()
    except KeyError:
        raise RuntimeError(f"Unknown AI provider '{config.AI_PROVIDER}'. Known: {list(PROVIDERS)}")


__all__ = ["get_provider", "TryOnProvider", "GarmentRef", "ProviderSession", "FrameResult"]
