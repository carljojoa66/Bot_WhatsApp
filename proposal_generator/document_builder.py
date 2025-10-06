from __future__ import annotations

import logging
from pathlib import Path
from typing import List, Sequence, Tuple

from .exceptions import DependencyError
from .models import WorkbookDataset

try:  # pragma: no cover - optional dependency
    from docx import Document
except ImportError:  # pragma: no cover
    Document = None

LOGGER = logging.getLogger(__name__)


class DocumentBuilder:
    """Builds the Word document containing the proposal information."""

    TABLE_STYLE = "Light List Accent 1"

    def build(self, dataset: WorkbookDataset) -> Path:
        if Document is None:
            raise DependencyError(
                "python-docx no está instalado. Ejecuta `pip install python-docx` para generar la propuesta."
            )

        document = Document()
        document.add_heading(f"Propuesta {dataset.system}", level=1)
        general = dataset.general_data

        document.add_paragraph(f"Fecha: {general['fecha']}")
        document.add_paragraph(f"Cliente: {general['cliente']}")
        document.add_paragraph(f"Cargo: {general['cargo']}")
        document.add_paragraph(f"Empresa: {general['empresa']}")
        document.add_paragraph(f"Consecutivo: {general['consecutivo']}")

        document.add_heading("Datos del sistema", level=2)
        system_info = document.add_paragraph()
        system_info.add_run("Sistema: ").bold = True
        system_info.add_run(dataset.system)
        document.add_paragraph(f"Sujeto: {general['sujeto']}")
        document.add_paragraph(f"Consumo: {general['consumo']}")
        document.add_paragraph(
            f"Dimensiones: {general['largo']} x {general['ancho']}"
        )
        document.add_paragraph(
            f"Potencia por panel: {general['potencia_panel']} | Número de paneles: {general['numero_paneles']}"
        )
        document.add_paragraph(f"Potencia total: {general['potencia_total']}")
        document.add_paragraph(f"Área requerida: {general['area']}")

        document.add_heading("Indicadores", level=2)
        document.add_paragraph(f"Ahorro mensual: {general['ahorro_mensual']}")
        document.add_paragraph(f"Generación mensual: {general['generacion']}")
        document.add_paragraph(f"Beneficios: {general['beneficios']}")
        document.add_paragraph(f"Emisiones evitadas: {general['emisiones']}")
        document.add_paragraph(f"Árboles equivalentes: {general['arboles']}")

        if dataset.system_details:
            self._add_table(document, "Detalle del sistema", dataset.system_details)

        document.add_heading("Condiciones comerciales", level=2)
        document.add_paragraph(f"Forma de pago: {general['forma_pago']}")
        document.add_paragraph(f"Garantía: {general['garantia']}")
        document.add_paragraph(f"Inversión: {general['inversion']}")
        document.add_paragraph(f"Validez: {general['validez']}")
        document.add_paragraph(f"Tiempo de entrega: {general['tiempo']}")

        if dataset.cargas_detail:
            self._add_table(document, "Detalle de cargas", dataset.cargas_detail)
        if dataset.bancolombia_detail:
            self._add_table(document, "Leasing Bancolombia", dataset.bancolombia_detail)

        dataset.proposal_dir.mkdir(parents=True, exist_ok=True)
        document.save(dataset.document_path)
        LOGGER.info("Documento guardado en %s", dataset.document_path)
        return dataset.document_path

    def _add_table(
        self,
        document,  # type: ignore[no-untyped-def]
        title: str,
        rows: Sequence[Sequence[str]],
    ) -> None:
        document.add_heading(title, level=3)
        table = document.add_table(rows=len(rows), cols=len(rows[0]))
        try:
            table.style = self.TABLE_STYLE
        except KeyError:
            LOGGER.debug("Estilo %s no disponible; usando predeterminado", self.TABLE_STYLE)
        for row_idx, row in enumerate(rows):
            for col_idx, cell in enumerate(row):
                table.cell(row_idx, col_idx).text = cell if cell is not None else ""
