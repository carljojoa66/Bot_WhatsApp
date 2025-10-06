from __future__ import annotations

import re
from pathlib import Path

INVALID_CHARS = r"[^A-Za-z0-9\-_. ]"


def sanitize_filename(name: str, fallback: str = "output") -> str:
    cleaned = re.sub(INVALID_CHARS, " ", name).strip()
    return cleaned or fallback


def build_proposal_directory(base_dir: Path, system: str, company: str) -> Path:
    folder_name = sanitize_filename(f"PROPUESTA {system} {company} PRELIM")
    return base_dir / folder_name
