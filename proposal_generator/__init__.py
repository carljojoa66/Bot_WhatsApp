"""High-level package for generating proposal documents from Excel templates."""

from .config import AppConfig, load_config
from .models import ClientInput, GenerationResult
from .runner import run_generation

__all__ = [
    "AppConfig",
    "load_config",
    "ClientInput",
    "GenerationResult",
    "run_generation",
]
