from __future__ import annotations

import logging
from pathlib import Path

from .config import AppConfig
from .counter import CounterService
from .document_builder import DocumentBuilder
from .excel_gateway import ExcelWorkbook, ProposalWorkbook
from .excel_utils import excel_cell_text
from .models import ClientInput, GenerationResult
from .paths import build_proposal_directory, sanitize_filename
from .pdf_exporter import PdfExporter

LOGGER = logging.getLogger(__name__)


class ProposalGenerator:
    """Coordinates Excel interaction, document creation, and PDF export."""

    def __init__(
        self,
        config: AppConfig,
        *,
        counter_service: CounterService | None = None,
        document_builder: DocumentBuilder | None = None,
        pdf_exporter: PdfExporter | None = None,
    ) -> None:
        self.config = config
        self.counter_service = counter_service or CounterService(config.counter_workbook)
        self.document_builder = document_builder or DocumentBuilder()
        self.pdf_exporter = pdf_exporter or PdfExporter()

    def generate(self, client_input: ClientInput) -> GenerationResult:
        normalized = client_input.normalized()
        self.counter_service.increment()

        proposals_root = self.config.proposals_root
        proposals_root.mkdir(parents=True, exist_ok=True)
        LOGGER.info("Proposals root: %s", proposals_root)

        excel_copy_path: Path
        word_path: Path
        pdf_path: Path | None = None

        with ExcelWorkbook(
            self.config.template_path,
            visible=self.config.excel_visible,
        ) as workbook:
            proposal_book = ProposalWorkbook(workbook)
            proposal_book.update_from_client(normalized)
            proposal_book.select_stratum_option(normalized.stratum_option)

            system = str(proposal_book.ws_info.range("G16").value).strip()
            company = excel_cell_text(proposal_book.ws_info.range("H8"))
            proposal_dir = build_proposal_directory(proposals_root, system, company)

            dataset = proposal_book.extract_dataset(proposal_dir)
            word_path = self.document_builder.build(dataset)

            try:
                pdf_path = self.pdf_exporter.export(word_path)
            except Exception as exc:  # pragma: no cover - external tools
                LOGGER.warning("PDF export failed: %s", exc)
                pdf_path = None

            excel_filename = sanitize_filename(
                f"PLANTILLA MEMORIAS {dataset.general_data['empresa']} PRELIM.xlsm",
                fallback="PLANTILLA MEMORIAS PRELIM.xlsm",
            )
            excel_copy_path = workbook.save_copy(dataset.proposal_dir / excel_filename)

            if self.config.close_workbook_on_finish:
                workbook.close()

        return GenerationResult(
            excel_copy=excel_copy_path,
            word_document=word_path,
            pdf_document=pdf_path,
        )
