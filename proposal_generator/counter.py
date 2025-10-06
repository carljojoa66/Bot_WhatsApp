from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

from .exceptions import DependencyError

try:  # pragma: no cover - runtime dependency
    import xlwings as xw
except ImportError:  # pragma: no cover
    xw = None

LOGGER = logging.getLogger(__name__)


class CounterService:
    """Updates the external counter workbook when available."""

    def __init__(self, workbook_path: Optional[Path]) -> None:
        self.workbook_path = workbook_path

    def increment(self) -> None:
        if not self.workbook_path:
            LOGGER.info("No counter workbook configured; skipping increment")
            return
        if str(self.workbook_path).startswith("http"):
            LOGGER.info(
                "Counter workbook is hosted remotely (%s); skipping increment in this environment",
                self.workbook_path,
            )
            return
        if not self.workbook_path.exists():
            LOGGER.warning("Counter workbook not found at %s", self.workbook_path)
            return
        if xw is None:
            raise DependencyError("xlwings is required to update the counter workbook")
        try:  # pragma: no cover - depends on Excel availability
            wb_counter = xw.Book(str(self.workbook_path))
            ws_counter = wb_counter.sheets["DOLAR"]
            ws_counter.range("B19").value = (ws_counter.range("B19").value or 0) + 1
            wb_counter.close(save=True)
            LOGGER.info("Counter workbook incremented")
        except Exception as exc:
            LOGGER.warning("No se pudo incrementar el contador: %s", exc)
