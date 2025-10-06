from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

DEFAULT_TEMPLATE_FILENAME = "PLANTILLA MEMORIAS V6.xlsm"
DEFAULT_PROPOSALS_DIRNAME = "propuestas preliminares"
COUNTER_ENV_VAR = "COUNTER_WORKBOOK_PATH"


@dataclass(frozen=True)
class AppConfig:
    """Runtime configuration for the proposal generator."""

    template_path: Path
    proposals_root: Path
    counter_workbook: Optional[Path] = None
    excel_visible: bool = False
    close_workbook_on_finish: bool = False

    @property
    def template_exists(self) -> bool:
        return self.template_path.exists()

    @property
    def proposals_root_exists(self) -> bool:
        return self.proposals_root.exists()


def load_config(base_dir: Optional[Path] = None) -> AppConfig:
    """Load configuration using defaults and environment variables."""

    base = Path(base_dir or Path.cwd())
    template_path = (base / DEFAULT_TEMPLATE_FILENAME).resolve()
    proposals_root = (base / DEFAULT_PROPOSALS_DIRNAME).resolve()

    counter_raw = os.getenv(COUNTER_ENV_VAR)
    counter_workbook = Path(counter_raw).expanduser().resolve() if counter_raw else None

    return AppConfig(
        template_path=template_path,
        proposals_root=proposals_root,
        counter_workbook=counter_workbook,
    )
