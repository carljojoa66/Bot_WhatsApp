from __future__ import annotations

import logging
import shutil
import subprocess
from pathlib import Path
from typing import Callable, List, Optional

from .exceptions import DependencyError

try:  # pragma: no cover - optional dependency
    from docx2pdf import convert as docx2pdf_convert
except ImportError:  # pragma: no cover
    docx2pdf_convert = None

LOGGER = logging.getLogger(__name__)


class PdfExporter:
    """Try multiple strategies to produce a PDF version of a DOCX file."""

    def __init__(self) -> None:
        self._strategies: List[Callable[[Path], Optional[Path]]] = [
            self._export_with_libreoffice,
            self._export_with_docx2pdf,
        ]

    def export(self, docx_path: Path) -> Optional[Path]:
        docx = Path(docx_path)
        if not docx.exists():
            raise FileNotFoundError(f"DOCX file not found: {docx}")
        for strategy in self._strategies:
            try:
                output = strategy(docx)
                if output:
                    LOGGER.info("Documento convertido a PDF en %s", output)
                    return output
            except DependencyError as err:
                LOGGER.debug("Exporter dependency missing: %s", err)
            except Exception as exc:  # pragma: no cover - depends on external tools
                LOGGER.warning("PDF export failed via %s: %s", strategy.__name__, exc)
        LOGGER.info("No PDF exporter succeeded; se devolverá el DOCX original")
        return None

    def _export_with_libreoffice(self, docx_path: Path) -> Optional[Path]:
        soffice_path = shutil.which("soffice")
        if not soffice_path:
            return None
        pdf_path = docx_path.with_suffix(".pdf")
        LOGGER.info("Intentando convertir a PDF con LibreOffice")
        completed = subprocess.run(
            [
                soffice_path,
                "--headless",
                "--convert-to",
                "pdf",
                "--outdir",
                str(pdf_path.parent),
                str(docx_path),
            ],
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        if completed.returncode == 0 and pdf_path.exists():
            return pdf_path
        stderr = completed.stderr.decode(errors="ignore")
        LOGGER.warning("LibreOffice no pudo convertir el documento: %s", stderr)
        return None

    def _export_with_docx2pdf(self, docx_path: Path) -> Optional[Path]:
        if docx2pdf_convert is None:
            raise DependencyError("docx2pdf no está disponible")
        pdf_path = docx_path.with_suffix(".pdf")
        LOGGER.info("Intentando convertir a PDF con docx2pdf")
        docx2pdf_convert(str(docx_path), str(pdf_path))
        return pdf_path if pdf_path.exists() else None
